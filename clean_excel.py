"""
clean_excel.py — Clean and standardize a messy CSV/Excel file.

Takes a messy spreadsheet and returns a tidy one: trims stray whitespace,
standardizes header names to snake_case, drops fully empty rows and columns,
optionally removes duplicate rows and coerces number-like text (e.g. "1,200",
"$450") into real numbers. Prints a summary of everything it changed.

Usage:
    python clean_excel.py <input> [-o cleaned.xlsx] [options]

Examples:
    python clean_excel.py messy.csv
    python clean_excel.py messy.xlsx -o clean.xlsx --dedupe --coerce-numbers
    python clean_excel.py data.csv --keep-headers --no-trim

Author: Synth88Labs
License: MIT
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd


def _elementwise(df: pd.DataFrame, func) -> pd.DataFrame:
    """Apply *func* to every cell — works across pandas versions (no applymap)."""
    return df.apply(lambda col: col.map(func))


def read_data(path: Path, sheet: str | None) -> pd.DataFrame:
    """Read a CSV or Excel file into a DataFrame, keeping values as-is."""
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path, dtype=str, keep_default_na=False, skip_blank_lines=False)
    sheet_arg = sheet if sheet is not None else 0
    return pd.read_excel(path, sheet_name=sheet_arg, dtype=str, na_filter=False)


def snake_header(name: str) -> str:
    """Convert a header like ' Order ID ' to 'order_id'."""
    name = str(name).strip().lower()
    name = re.sub(r"[^\w\s]", " ", name)   # punctuation -> space
    name = re.sub(r"\s+", "_", name.strip())
    return name or "column"


def trim_cell(value: object) -> object:
    """Strip and collapse internal whitespace on string values."""
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip()
    return value


_NUMBERISH = re.compile(r"^[-+]?[\$£€]?\s*[\d,]*\.?\d+\s*%?$")


def coerce_number(value: object) -> object:
    """Turn number-like text ('1,200', '$450', '3.5%') into a float/int."""
    if not isinstance(value, str):
        return value
    s = value.strip()
    if s == "" or not _NUMBERISH.match(s):
        return value
    cleaned = re.sub(r"[,\$£€%\s]", "", s)
    try:
        num = float(cleaned)
        return int(num) if num.is_integer() else num
    except ValueError:
        return value


class CleanReport:
    """Collects what the cleaner changed, for a summary printout."""

    def __init__(self) -> None:
        self.rows_before = 0
        self.rows_after = 0
        self.cols_before = 0
        self.cols_after = 0
        self.empty_rows_dropped = 0
        self.empty_cols_dropped = 0
        self.duplicates_removed = 0
        self.headers_renamed = 0
        self.cells_trimmed = 0
        self.numbers_coerced = 0

    def render(self) -> str:
        lines = [
            "Cleaning report",
            "---------------",
            f"Rows:    {self.rows_before} -> {self.rows_after}",
            f"Columns: {self.cols_before} -> {self.cols_after}",
            f"Empty rows dropped:    {self.empty_rows_dropped}",
            f"Empty columns dropped: {self.empty_cols_dropped}",
            f"Duplicate rows removed:{self.duplicates_removed:>3}",
            f"Headers standardized:  {self.headers_renamed}",
            f"Cells trimmed:         {self.cells_trimmed}",
            f"Numbers coerced:       {self.numbers_coerced}",
        ]
        return "\n".join(lines)


def clean(
    df: pd.DataFrame,
    *,
    trim: bool = True,
    clean_headers: bool = True,
    drop_empty: bool = True,
    dedupe: bool = False,
    coerce_numbers: bool = False,
) -> tuple[pd.DataFrame, CleanReport]:
    """Return a cleaned copy of *df* plus a report of what changed."""
    rep = CleanReport()
    rep.rows_before, rep.cols_before = df.shape
    df = df.copy()

    # 1. Trim whitespace on all string cells
    if trim:
        before = df.copy()
        df = _elementwise(df, trim_cell)
        rep.cells_trimmed = int((before != df).to_numpy().sum())

    # 2. Standardize headers to snake_case
    if clean_headers:
        new_cols = [snake_header(c) for c in df.columns]
        rep.headers_renamed = sum(1 for a, b in zip(df.columns, new_cols) if str(a) != b)
        df.columns = _dedupe_columns(new_cols)

    # 3. Drop fully empty rows and columns (treat "" as empty)
    if drop_empty:
        blanks = df.replace("", pd.NA)
        empty_row_mask = blanks.isna().all(axis=1)
        rep.empty_rows_dropped = int(empty_row_mask.sum())
        df = df[~empty_row_mask]
        empty_col_mask = blanks.isna().all(axis=0)
        rep.empty_cols_dropped = int(empty_col_mask.sum())
        df = df.loc[:, ~empty_col_mask]

    # 4. Remove duplicate rows
    if dedupe:
        before = len(df)
        df = df.drop_duplicates()
        rep.duplicates_removed = before - len(df)

    # 5. Coerce number-like text into real numbers
    if coerce_numbers:
        before = df.copy()
        df = _elementwise(df, coerce_number)
        rep.numbers_coerced = int((before.astype(str) != df.astype(str)).to_numpy().sum())

    df = df.reset_index(drop=True)
    rep.rows_after, rep.cols_after = df.shape
    return df, rep


def _dedupe_columns(cols: list[str]) -> list[str]:
    """Ensure column names are unique after standardization."""
    seen: dict[str, int] = {}
    out: list[str] = []
    for c in cols:
        if c in seen:
            seen[c] += 1
            out.append(f"{c}_{seen[c]}")
        else:
            seen[c] = 0
            out.append(c)
    return out


def write_output(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".csv":
        df.to_csv(out_path, index=False)
    else:
        df.to_excel(out_path, index=False, sheet_name="Cleaned")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Clean and standardize a messy CSV/Excel file.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("input", type=Path, help="Input .csv or .xlsx file.")
    p.add_argument("-o", "--output", type=Path, default=Path("cleaned.xlsx"),
                   help="Output path (.xlsx or .csv). Default: cleaned.xlsx")
    p.add_argument("--dedupe", action="store_true", help="Remove duplicate rows.")
    p.add_argument("--coerce-numbers", action="store_true",
                   help="Convert number-like text ('1,200', '$450') to real numbers.")
    p.add_argument("--keep-headers", action="store_true",
                   help="Do not standardize header names to snake_case.")
    p.add_argument("--no-trim", action="store_true", help="Do not trim whitespace.")
    p.add_argument("--keep-empty", action="store_true",
                   help="Do not drop fully empty rows/columns.")
    p.add_argument("--sheet", default=None, help="For Excel input: sheet name (default: first).")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.input.is_file():
        print(f"Error: '{args.input}' is not a file.", file=sys.stderr)
        return 1

    try:
        df = read_data(args.input, args.sheet)
    except Exception as exc:  # noqa: BLE001
        print(f"Error reading '{args.input}': {exc}", file=sys.stderr)
        return 1

    cleaned, report = clean(
        df,
        trim=not args.no_trim,
        clean_headers=not args.keep_headers,
        drop_empty=not args.keep_empty,
        dedupe=args.dedupe,
        coerce_numbers=args.coerce_numbers,
    )

    write_output(cleaned, args.output)
    print(report.render())
    print(f"\nSaved: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
