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

from excelify._col_conversion import alpha_to_int, int_to_alpha


def test_single_letter_columns():
    """A=0, B=1, ..., Z=25"""
    assert int_to_alpha(0) == "A"
    assert int_to_alpha(1) == "B"
    assert int_to_alpha(25) == "Z"


def test_two_letter_columns():
    """AA=26, AB=27, ..., AZ=51, BA=52, ..., ZZ=701"""
    assert int_to_alpha(26) == "AA"
    assert int_to_alpha(27) == "AB"
    assert int_to_alpha(51) == "AZ"
    assert int_to_alpha(52) == "BA"
    assert int_to_alpha(701) == "ZZ"


def test_three_letter_columns():
    """AAA=702"""
    assert int_to_alpha(702) == "AAA"


def test_za_through_zz():
    """Regression test: indices 676-701 must produce ZA-ZZ, not invalid chars."""
    assert int_to_alpha(676) == "ZA"
    assert int_to_alpha(700) == "ZY"
    assert int_to_alpha(701) == "ZZ"
    for i in range(676, 702):
        col = int_to_alpha(i)
        assert col[0] == "Z", f"int_to_alpha({i}) = {col}, expected Z* column"
        assert all(
            c.isalpha() and c.isupper() for c in col
        ), f"int_to_alpha({i}) = {col} contains invalid characters"


def test_all_columns_produce_valid_letters():
    """Every column name should consist only of uppercase ASCII letters."""
    for i in range(1000):
        col = int_to_alpha(i)
        assert all(
            c.isalpha() and c.isupper() for c in col
        ), f"int_to_alpha({i}) = {col!r} contains invalid characters"


def test_round_trip():
    """alpha_to_int(int_to_alpha(i)) == i for all i in a large range."""
    for i in range(1000):
        assert alpha_to_int(int_to_alpha(i)) == i, f"Round-trip failed for {i}"


def test_alpha_to_int_known_values():
    assert alpha_to_int("A") == 0
    assert alpha_to_int("Z") == 25
    assert alpha_to_int("AA") == 26
    assert alpha_to_int("AZ") == 51
    assert alpha_to_int("BA") == 52
    assert alpha_to_int("ZZ") == 701
    assert alpha_to_int("AAA") == 702
