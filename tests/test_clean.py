"""Tests for clean_excel. Run with:  python -m pytest"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clean_excel import clean, coerce_number, snake_header  # noqa: E402


def test_snake_header():
    assert snake_header(" Order ID ") == "order_id"
    assert snake_header("Customer Name") == "customer_name"
    assert snake_header("Amount ($)") == "amount"
    assert snake_header("   ") == "column"


def test_coerce_number():
    assert coerce_number("1,200") == 1200
    assert coerce_number("$450") == 450
    assert coerce_number("3.5") == 3.5
    assert coerce_number("hello") == "hello"
    assert coerce_number("") == ""


def test_trim_and_headers():
    df = pd.DataFrame({" Name ": ["  acme   corp ", "beta"], "Region ": ["west", "east"]})
    cleaned, rep = clean(df)
    assert list(cleaned.columns) == ["name", "region"]
    assert cleaned.loc[0, "name"] == "acme corp"
    assert rep.cells_trimmed >= 1
    assert rep.headers_renamed == 2


def test_drop_empty_rows_and_cols():
    df = pd.DataFrame(
        {"a": ["1", "", "3"], "b": ["x", "", "z"], "empty": ["", "", ""]}
    )
    cleaned, rep = clean(df)
    # middle row is fully empty -> dropped; 'empty' column dropped
    assert rep.empty_rows_dropped == 1
    assert rep.empty_cols_dropped == 1
    assert len(cleaned) == 2
    assert "empty" not in cleaned.columns


def test_dedupe():
    df = pd.DataFrame({"a": ["1", "1", "2"], "b": ["x", "x", "y"]})
    cleaned, rep = clean(df, dedupe=True)
    assert rep.duplicates_removed == 1
    assert len(cleaned) == 2


def test_coerce_numbers_flag():
    df = pd.DataFrame({"amount": ["1,200", "$450", "n/a"]})
    cleaned, rep = clean(df, coerce_numbers=True)
    assert cleaned.loc[0, "amount"] == 1200
    assert cleaned.loc[1, "amount"] == 450
    assert cleaned.loc[2, "amount"] == "n/a"
    assert rep.numbers_coerced == 2


def test_duplicate_headers_made_unique():
    df = pd.DataFrame([["1", "2"]], columns=["Name", "name"])
    cleaned, _ = clean(df)
    assert list(cleaned.columns) == ["name", "name_1"]
