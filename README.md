# Excel Data Cleaner

[![CI](https://github.com/Synth88Labs/excel-tool-cleaner/actions/workflows/ci.yml/badge.svg)](https://github.com/Synth88Labs/excel-tool-cleaner/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Clean and standardize a **messy CSV or Excel file** in one command. Trims stray
whitespace, standardizes header names, drops empty rows and columns, optionally
removes duplicates and converts number-like text into real numbers — then prints a
report of everything it changed.

Built for the everyday chore of *"this export is a mess — make it usable."*

> 📖 **New here?** Read the full step-by-step guide:
> [How to Clean Messy Excel Data With Python](https://excelguru.io/tutorials/clean-messy-excel-data-with-python/) on ExcelGuru.io.

## Features

- ✂️ **Trims whitespace** and collapses double spaces in every text cell
- 🏷️ **Standardizes headers** to clean `snake_case` (e.g. `" Order ID "` → `order_id`)
- 🧹 **Drops fully empty rows and columns**
- 🔁 **Removes duplicate rows** (`--dedupe`)
- 🔢 **Coerces number-like text** — `"1,200"`, `"$450"`, `"3.5%"` → real numbers (`--coerce-numbers`)
- 📋 **Prints a cleaning report** of exactly what changed
- 🧩 Reads **`.csv`, `.xlsx`, `.xls`**, writes `.xlsx` or `.csv`

## Installation

```bash
git clone https://github.com/Synth88Labs/excel-tool-cleaner.git
cd excel-tool-cleaner
pip install -r requirements.txt
```

Requires Python 3.9+.

## Usage

```bash
python clean_excel.py <input> [-o cleaned.xlsx] [options]
```

### Quick start (try it on the included messy sample)

```bash
python clean_excel.py sample_data/messy.csv -o cleaned.xlsx --dedupe --coerce-numbers
```

### Options

| Option | Description |
|---|---|
| `-o`, `--output` | Output path (`.xlsx` or `.csv`). Default: `cleaned.xlsx` |
| `--dedupe` | Remove duplicate rows |
| `--coerce-numbers` | Convert number-like text (`1,200`, `$450`) into real numbers |
| `--keep-headers` | Don't standardize header names |
| `--no-trim` | Don't trim whitespace |
| `--keep-empty` | Don't drop empty rows/columns |
| `--sheet NAME` | For Excel input, read a specific sheet (default: first) |

### What it does

**Before** (`messy.csv`):

```
 Order ID , Customer Name , Amount , Region
001,  acme corp  ,"1,200",west
002,BETA   llc,900,East
002,BETA   llc,900,East
003, gamma inc ,,North
,,,
```

**After** (`--dedupe --coerce-numbers`): clean `order_id, customer_name, amount, region`
headers, trimmed values, the duplicate and blank rows gone, and `1,200` stored as the
number `1200`.

## Pairs perfectly with the other Excel tools

A common workflow is **merge → clean → report**:

```bash
python merge_excel.py ./exports -o combined.csv        # excel-tool-merger
python clean_excel.py combined.csv -o clean.csv --dedupe --coerce-numbers
python make_report.py clean.csv -o report.xlsx --chart amount   # excel-tool-reportgen
```

→ [Excel/CSV Merger](https://github.com/Synth88Labs/excel-tool-merger) ·
[Excel Report Generator](https://github.com/Synth88Labs/excel-tool-reportgen)

## Running the tests

```bash
pip install pytest
python -m pytest
```

## 📚 Learn More — Free Excel Tutorials

Level up your Excel and automation skills with free, practical guides at
**[ExcelGuru.io](https://excelguru.io/category/tutorials/)** — formulas, automation,
VBA, and more.

👉 **[Browse all free Excel tutorials on ExcelGuru.io »](https://excelguru.io/category/tutorials/)**

## License

MIT — see [LICENSE](LICENSE).
