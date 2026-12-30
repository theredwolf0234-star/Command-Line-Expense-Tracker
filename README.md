# Command-Line Expense Tracker

A beginner-friendly Python terminal application for recording daily expenses, persisting them to a CSV file, and generating monthly spending summaries.

Built using only the Python standard library (`csv`, `datetime`, `argparse`, `pathlib`, `unittest`) to practice core Python fundamentals:
- Functions and modular program structure
- Lists and dictionaries (`list[dict]`, category aggregation)
- Input validation with clear error messages
- Reading and writing CSV files so expenses persist across program restarts

## Features

- **Add expenses** with `date` (`YYYY-MM-DD`), `category`, `amount`, and an optional `note`.
- **Input validation** that rejects empty, non-numeric, zero, or negative amounts, invalid dates, and empty categories with clear messages.
- **Persistent CSV storage** (`expenses.csv` by default, or any path via `--file`).
- **Monthly summary** for a chosen `YYYY-MM` month showing:
  - Transaction count and **total spent**
  - **Total per category** (sorted highest to lowest)
  - **Largest expense** with its date, category, and note
- **Two ways to use**: an interactive terminal menu or direct CLI subcommands (`add`, `list`, `summary`).

## Project Structure

```text
Command-Line-Expense-Tracker/
├── expense_tracker.py          # Main CLI and interactive program
├── sample_expenses.csv         # Sample dataset for testing summaries
├── tests/
│   └── test_expense_tracker.py # Unit tests using unittest
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+ (tested on Python 3.14.7)
- No third-party packages required

## Usage

### 1. Interactive Terminal Mode

Run the program with no arguments to open the interactive menu:

```bash
python expense_tracker.py
```

Example interactive session:

```text
Command-Line Expense Tracker (data file: expenses.csv)

Choose an option:
  1. Add an expense
  2. View expenses
  3. Monthly summary
  4. Exit
Enter choice (1-4): 1
Date (YYYY-MM-DD) [2026-12-29]: 2026-12-29
Category (e.g., Food, Transport): Food
Amount:
Error: Amount cannot be empty. Please enter a positive number.
Amount: -5
Error: Amount cannot be negative. Please enter a positive number.
Amount: 16.40
Note (optional): Dinner
Saved expense: 2026-12-29 | Food | $16.40 | Dinner
```

### 2. Direct CLI Commands

#### Add an expense

```bash
python expense_tracker.py add --date 2026-12-29 --category Food --amount 16.40 --note "Dinner"
```

Example output:

```text
Added expense: 2026-12-29 | Food | $16.40 | Dinner
```

Attempting to add an empty or negative amount fails with an error message and exit code `1`:

```bash
python expense_tracker.py add --date 2026-12-29 --category Food --amount -10
```

```text
Error: Amount cannot be negative. Please enter a positive number.
```

#### List recorded expenses

You can try the included `sample_expenses.csv` file right away:

```bash
python expense_tracker.py list --file sample_expenses.csv
```

Example output:

```text
Date        Category       Amount  Note
---------------------------------------------
2026-11-24  Food           $14.50  Lunch bowl
2026-11-28  Transport      $32.00  Monthly transit top-up
2026-12-02  Food            $8.75  Morning coffee and bagel
2026-12-05  Utilities      $64.20  Internet bill
2026-12-09  Transport      $18.40  Train ticket
2026-12-14  Groceries      $52.80  Weekly produce and snacks
2026-12-20  Food           $27.90  Dinner with friends
2026-12-26  Entertainment  $15.00  Movie ticket
```

You can also filter the list to a single month:

```bash
python expense_tracker.py list --file sample_expenses.csv --month 2026-12
```

#### Print a monthly summary

```bash
python expense_tracker.py summary --file sample_expenses.csv --month 2026-12
```

Example output:

```text
Expense Summary for 2026-12
================================
Transactions : 6
Total Spent  : $187.05

Total by Category:
  Utilities      $64.20
  Groceries      $52.80
  Food           $36.65
  Transport      $18.40
  Entertainment  $15.00

Largest Expense:
  $64.20 on 2026-12-05 [Utilities] (Internet bill)
```

## Running Tests

Run the automated test suite with Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -v
```

Expected output:

```text
Ran 8 tests in ...s

OK
```
