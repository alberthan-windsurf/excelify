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


def int_to_alpha(idx: int) -> str:
    """Converts a 0-based column index to an Excel-style column letter string.

    Uses bijective base-26 numeration: 0->A, 1->B, ..., 25->Z, 26->AA, ..., 701->ZZ, 702->AAA, ...

    Args:
        idx: 0-based column index.

    Returns:
        The Excel-style column letter string (e.g. "A", "Z", "AA", "ZZ", "AAA").
    """
    result = []
    n = idx + 1  # Convert to 1-based for bijective base-26
    while n > 0:
        n -= 1
        rem = n % 26
        result.append(chr(ord("A") + rem))
        n = n // 26
    return "".join(reversed(result))


def alpha_to_int(s: str) -> int:
    """Converts an Excel-style column letter string back to a 0-based column index.

    This is the inverse of int_to_alpha, using bijective base-26 numeration:
    A->0, B->1, ..., Z->25, AA->26, ..., ZZ->701, AAA->702, ...

    Args:
        s: The Excel-style column letter string (e.g. "A", "Z", "AA").

    Returns:
        The corresponding 0-based column index.
    """
    res = 0
    for char in s:
        res = res * 26 + (ord(char) - ord("A") + 1)
    return res - 1
