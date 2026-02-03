# Copyright 2025 Albert Han
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import pickle
import subprocess
import sys
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import excelify as el

DATA_FILE = ".excelify-data/data.pickle"


class Position(BaseModel):
    row: int
    col: int


class ReloadRequest(BaseModel):
    scriptPath: str


class GetSheetRequest(BaseModel):
    scriptPath: str


class UpdateCellRequest(BaseModel):
    scriptPath: str
    pos: list[int]
    value: float


class LoadFileRequest(BaseModel):
    path: str


class SaveFileRequest(BaseModel):
    scriptPath: str
    filename: str


class SaveFileResponse(BaseModel):
    success: bool = True


class ExcelifyViewerAPI:
    def __init__(self, working_dir: Path, file_path: Path) -> None:
        self.file_path = file_path
        self.working_dir = working_dir
        self.scripts_to_data: dict[Path, el.DisplayData] = {}

    def _run_script(self, script_path: Path) -> el.DisplayData:
        data_path = self.working_dir / DATA_FILE
        subprocess.run([sys.executable, script_path], cwd=str(self.working_dir))

        with data_path.open("rb") as f:
            display_data: el.DisplayData = pickle.load(f)
        return display_data

    def _display_data_to_table(self, display_data: el.DisplayData) -> dict[str, Any]:
        return el.to_json(
            display_data.dfs,
            include_header=True,
            sheet_styler=display_data.sheet_styler,
        )

    def reload(self, script_path: Path) -> dict[str, Any]:
        display_data = self._run_script(script_path)
        self.scripts_to_data[script_path] = display_data
        return self._display_data_to_table(display_data)

    def get_sheet(self, script_path: Path) -> dict[str, Any]:
        if script_path in self.scripts_to_data:
            display_data = self.scripts_to_data[script_path]
        else:
            display_data = self._run_script(script_path)
            self.scripts_to_data[script_path] = display_data
        return self._display_data_to_table(display_data)

    def update_cell(
        self, script_path: Path, row_idx: int, col_idx: int, value: float
    ) -> dict[str, Any]:
        if script_path not in self.scripts_to_data:
            raise ValueError(
                f"Following script doesn't have data already stored: {script_path}"
            )
        display_data = self.scripts_to_data[script_path]

        for df, start_pos in display_data.dfs:
            rel_pos = df._get_cell_index_from_display_pos((row_idx, col_idx), start_pos)
            if rel_pos is not None:
                (rel_row_idx, rel_col_idx) = rel_pos
                df[df.columns[rel_col_idx]][rel_row_idx] = value

        return self._display_data_to_table(display_data)

    def load_file(self, script_path: Path) -> dict[str, Any]:
        resolved_path = (self.working_dir / script_path).resolve()
        display_data = self._run_script(resolved_path)
        self.scripts_to_data[resolved_path] = display_data
        return self._display_data_to_table(display_data)

    def save_file(self, script_path: Path, file_path: Path) -> bool:
        if script_path not in self.scripts_to_data:
            raise ValueError(
                f"Following script doesn't have data already stored: {script_path}"
            )
        display_data = self.scripts_to_data[script_path]
        resolved_file_path = (self.working_dir / file_path).resolve()
        el.to_excel(
            display_data.dfs,
            resolved_file_path,
            index_path=(resolved_file_path.parent / "index.json"),
            sheet_styler=display_data.sheet_styler,
        )
        return True


def create_app(
    file_path: str | None = None, cwd: str | None = None
) -> FastAPI:
    import os

    if file_path is None:
        file_path = os.environ.get("EXCELIFY_FILE_PATH", "")
    if cwd is None:
        cwd = os.environ.get("EXCELIFY_CWD", str(Path.cwd()))
    app = FastAPI(title="Excelify Viewer API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    working_dir = Path(cwd)
    api = ExcelifyViewerAPI(working_dir, Path(file_path))

    static_dir = Path(__file__).parent.parent / "api_dist"
    if static_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(static_dir / "assets")), name="assets")

    @app.get("/")
    def serve_root():
        resolved_path = str(Path(file_path).resolve())[1:]
        return RedirectResponse(url=f"/sheet/{resolved_path}")

    @app.get("/sheet/{sheet_name:path}")
    def serve_sheet(sheet_name: str):
        index_path = static_dir / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"error": "Frontend not found"}

    @app.put("/api/reload")
    def reload_endpoint(request: ReloadRequest) -> dict[str, Any]:
        script_path = Path(f"/{request.scriptPath}").resolve()
        return api.reload(script_path)

    @app.get("/api/sheet")
    def get_sheet_endpoint(scriptPath: str) -> dict[str, Any]:
        script_path = Path(f"/{scriptPath}").resolve()
        return api.get_sheet(script_path)

    @app.put("/api/update")
    def update_cell_endpoint(request: UpdateCellRequest) -> dict[str, Any]:
        script_path = Path(f"/{request.scriptPath}").resolve()
        row_idx, col_idx = request.pos[0], request.pos[1]
        return api.update_cell(script_path, row_idx, col_idx, request.value)

    @app.post("/api/load")
    def load_file_endpoint(request: LoadFileRequest) -> dict[str, Any]:
        return api.load_file(Path(request.path))

    @app.post("/api/save")
    def save_file_endpoint(request: SaveFileRequest) -> dict[str, Any]:
        script_path = Path(request.scriptPath).resolve()
        return {"success": api.save_file(script_path, Path(request.filename))}

    return app
