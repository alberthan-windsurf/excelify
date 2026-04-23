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

import excelify as el

categories = [
    "Rent",
    "Groceries",
    "Utilities",
    "Transport",
    "Entertainment",
    "Dining Out",
    "Subscriptions",
    "Savings",
]

budget_df = el.ExcelFrame.empty(
    columns=["category", "budgeted", "actual", "difference", "over_budget"],
    height=len(categories),
)

budget_df = budget_df.with_columns(
    category=el.lit(categories),
    budgeted=el.lit([1500.0, 400.0, 150.0, 200.0, 100.0, 150.0, 50.0, 500.0]),
    actual=el.lit([1500.0, 450.0, 130.0, 180.0, 120.0, 200.0, 55.0, 500.0]),
    difference=el.col("budgeted") - el.col("actual"),
    over_budget=el.if_(
        el.col("actual") >= el.col("budgeted"),
        el.lit(1.0),
        el.lit(0.0),
    ),
)

for i in range(budget_df.height):
    budget_df["budgeted"][i].is_editable = True
    budget_df["actual"][i].is_editable = True

summary_df = el.ExcelFrame.empty(
    columns=["total_budgeted", "total_actual", "net_remaining", "categories_over"],
    height=1,
)

summary_df = summary_df.with_columns(
    total_budgeted=el.sum("budgeted", from_=budget_df),
    total_actual=el.sum("actual", from_=budget_df),
    net_remaining=el.col("total_budgeted") - el.col("total_actual"),
    categories_over=el.sum("over_budget", from_=budget_df),
)

(
    budget_df.style.fmt_currency(
        columns=["budgeted", "actual", "difference"], accounting=True
    ).fmt_integer(columns=["over_budget"])
)

(
    summary_df.style.fmt_currency(
        columns=["total_budgeted", "total_actual", "net_remaining"], accounting=True
    )
    .fmt_integer(columns=["categories_over"])
    .display_horizontally()
)

sheet_styler = el.SheetStyler().cols_width(
    {"A": 130, "B": 110, "C": 110, "D": 110, "E": 110}
)

el.display([(budget_df, (0, 0)), (summary_df, (10, 0))], sheet_styler=sheet_styler)
