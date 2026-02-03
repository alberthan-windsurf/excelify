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

from pathlib import Path

import click
import uvicorn


@click.command()
@click.option("--file-path", required=True, help="file path")
@click.option("--host", default="127.0.0.1", help="host to bind to")
@click.option("--port", default=5000, help="port to bind to")
def main(file_path: str, host: str, port: int):
    import os

    cwd = Path.cwd()
    os.environ["EXCELIFY_FILE_PATH"] = file_path
    os.environ["EXCELIFY_CWD"] = str(cwd)
    uvicorn.run(
        "apps.excelify_viewer.api.main:create_app",
        factory=True,
        host=host,
        port=port,
        reload=True,
        app_dir=str(cwd),
    )


if __name__ == "__main__":
    main()
