"""Command-Line Expense Tracker.

A beginner-friendly terminal program that records daily expenses, stores them
in a CSV file, and prints monthly spending summaries.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from datetime import date, datetime
from pathlib import Path

DEFAULT_DATA_FILE = Path("expenses.csv")
FIELDNAMES = ["date", "category", "amount", "note"]


def validate_date(date_text: str) -> str:
    """Validate and normalize a date string in YYYY-MM-DD format."""
    cleaned = date_text.strip()
    if not cleaned:
        raise ValueError("Date cannot be empty. Use YYYY-MM-DD format (e.g., 2026-12-29).")
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            f"Invalid date '{cleaned}'. Use YYYY-MM-DD format (e.g., 2026-12-29)."
        ) from exc
    return parsed.strftime("%Y-%m-%d")


def validate_month(month_text: str) -> str:
    """Validate and normalize a month string in YYYY-MM format."""
    cleaned = month_text.strip()
    if not cleaned:
        raise ValueError("Month cannot be empty. Use YYYY-MM format (e.g., 2026-12).")
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m")
    except ValueError as exc:
        raise ValueError(
            f"Invalid month '{cleaned}'. Use YYYY-MM format (e.g., 2026-12)."
        ) from exc
    return parsed.strftime("%Y-%m")


def validate_category(category_text: str) -> str:
    """Validate that a category name is non-empty."""
    cleaned = category_text.strip()
    if not cleaned:
        raise ValueError("Category cannot be empty.")
    return cleaned


def validate_amount(amount_text: str | float | int) -> float:
    """Validate that an expense amount is a finite positive number."""
    cleaned = str(amount_text).strip()
    if not cleaned:
        raise ValueError("Amount cannot be empty. Please enter a positive number.")
    try:
        value = float(cleaned)
    except ValueError as exc:
        raise ValueError(
            f"Invalid amount '{cleaned}'. Please enter a valid number."
        ) from exc

    if not math.isfinite(value):
        raise ValueError("Amount must be a finite number.")
    if value < 0:
        raise ValueError("Amount cannot be negative. Please enter a positive number.")
    if value == 0:
        raise ValueError("Amount must be greater than zero.")
    return round(value, 2)


def validate_note(note_text: str | None) -> str:
    """Normalize an optional expense note."""
    if note_text is None:
        return ""
    return note_text.strip()


def load_expenses(file_path: Path) -> list[dict]:
    """Load all expenses from a CSV file into a list of dictionaries."""
    if not file_path.exists():
        return []

    expenses: list[dict] = []
    with file_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if not row or not any(str(v or "").strip() for v in row.values()):
                continue
            expenses.append(
                {
                    "date": validate_date(row.get("date", "")),
                    "category": validate_category(row.get("category", "")),
                    "amount": validate_amount(row.get("amount", "")),
                    "note": validate_note(row.get("note", "")),
                }
            )
    return expenses


def save_expenses(file_path: Path, expenses: list[dict]) -> None:
    """Save a list of expense dictionaries to a CSV file."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        for expense in expenses:
            writer.writerow(
                {
                    "date": expense["date"],
                    "category": expense["category"],
                    "amount": f"{float(expense['amount']):.2f}",
                    "note": expense.get("note", ""),
                }
            )


def add_expense(
    file_path: Path,
    date_text: str,
    category_text: str,
    amount_text: str | float | int,
    note_text: str = "",
) -> dict:
    """Validate an expense, append it to storage, and return the saved record."""
    expense = {
        "date": validate_date(date_text),
        "category": validate_category(category_text),
        "amount": validate_amount(amount_text),
        "note": validate_note(note_text),
    }
    expenses = load_expenses(file_path)
    expenses.append(expense)
    save_expenses(file_path, expenses)
    return expense


def filter_expenses_by_month(expenses: list[dict], month_text: str) -> list[dict]:
    """Return expenses whose date belongs to the given YYYY-MM month."""
    month = validate_month(month_text)
    prefix = f"{month}-"
    return [exp for exp in expenses if exp["date"].startswith(prefix)]


def summarize_month(expenses: list[dict], month_text: str) -> dict:
    """Calculate total spent, category totals, and largest expense for a month."""
    month = validate_month(month_text)
    monthly = filter_expenses_by_month(expenses, month)

    if not monthly:
        return {
            "month": month,
            "count": 0,
            "total_spent": 0.0,
            "by_category": {},
            "largest_expense": None,
        }

    category_totals: dict[str, float] = {}
    for exp in monthly:
        category = exp["category"]
        category_totals[category] = round(
            category_totals.get(category, 0.0) + exp["amount"], 2
        )

    sorted_categories = dict(
        sorted(category_totals.items(), key=lambda item: (-item[1], item[0].lower()))
    )
    total_spent = round(sum(exp["amount"] for exp in monthly), 2)
    largest_expense = max(monthly, key=lambda exp: exp["amount"])

    return {
        "month": month,
        "count": len(monthly),
        "total_spent": total_spent,
        "by_category": sorted_categories,
        "largest_expense": largest_expense,
    }


def format_expenses_table(expenses: list[dict]) -> str:
    """Format a list of expenses as an aligned text table."""
    if not expenses:
        return "No expenses recorded yet."

    date_w = max(len("Date"), *(len(exp["date"]) for exp in expenses))
    cat_w = max(len("Category"), *(len(exp["category"]) for exp in expenses))
    amt_strs = [f"${exp['amount']:.2f}" for exp in expenses]
    amt_w = max(len("Amount"), *(len(s) for s in amt_strs))

    header = f"{'Date':<{date_w}}  {'Category':<{cat_w}}  {'Amount':>{amt_w}}  Note"
    divider = "-" * max(len(header), 45)
    lines = [header, divider]

    for exp, amt_str in zip(expenses, amt_strs):
        note = exp.get("note") or "-"
        lines.append(
            f"{exp['date']:<{date_w}}  {exp['category']:<{cat_w}}  {amt_str:>{amt_w}}  {note}"
        )
    return "\n".join(lines)


def format_monthly_summary(summary: dict) -> str:
    """Format a monthly summary dictionary for terminal output."""
    month = summary["month"]
    if summary["count"] == 0:
        return f"No expenses found for {month}."

    lines = [
        f"Expense Summary for {month}",
        "=" * 32,
        f"Transactions : {summary['count']}",
        f"Total Spent  : ${summary['total_spent']:.2f}",
        "",
        "Total by Category:",
    ]

    cat_w = max(len(cat) for cat in summary["by_category"])
    for category, total in summary["by_category"].items():
        lines.append(f"  {category:<{cat_w}}  ${total:.2f}")

    largest = summary["largest_expense"]
    note_suffix = f" ({largest['note']})" if largest.get("note") else ""
    lines.extend(
        [
            "",
            "Largest Expense:",
            f"  ${largest['amount']:.2f} on {largest['date']} [{largest['category']}]{note_suffix}",
        ]
    )
    return "\n".join(lines)


def prompt_until_valid(
    prompt_text: str, validator, default: str | None = None
):
    """Prompt the user repeatedly until the input passes the given validator."""
    while True:
        raw = input(prompt_text)
        if not raw.strip() and default is not None:
            raw = default
        try:
            return validator(raw)
        except ValueError as err:
            print(f"Error: {err}")


def handle_interactive_add(file_path: Path) -> None:
    """Collect expense fields interactively and save the new expense."""
    today_str = date.today().isoformat()
    expense_date = prompt_until_valid(
        f"Date (YYYY-MM-DD) [{today_str}]: ",
        validate_date,
        default=today_str,
    )
    category = prompt_until_valid("Category (e.g., Food, Transport): ", validate_category)
    amount = prompt_until_valid("Amount: ", validate_amount)
    note = validate_note(input("Note (optional): "))

    saved = add_expense(file_path, expense_date, category, amount, note)
    print(
        f"Saved expense: {saved['date']} | {saved['category']} | "
        f"${saved['amount']:.2f}" + (f" | {saved['note']}" if saved["note"] else "")
    )


def run_interactive(file_path: Path) -> int:
    """Run the interactive menu-driven terminal loop."""
    print(f"Command-Line Expense Tracker (data file: {file_path})")
    while True:
        print("\nChoose an option:")
        print("  1. Add an expense")
        print("  2. View expenses")
        print("  3. Monthly summary")
        print("  4. Exit")

        try:
            choice = input("Enter choice (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if choice == "1":
            try:
                handle_interactive_add(file_path)
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled.")
        elif choice == "2":
            expenses = load_expenses(file_path)
            print()
            print(format_expenses_table(expenses))
        elif choice == "3":
            try:
                current_month = date.today().strftime("%Y-%m")
                month = prompt_until_valid(
                    f"Month (YYYY-MM) [{current_month}]: ",
                    validate_month,
                    default=current_month,
                )
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled.")
                continue
            expenses = load_expenses(file_path)
            summary = summarize_month(expenses, month)
            print()
            print(format_monthly_summary(summary))
        elif choice == "4":
            print("Goodbye!")
            return 0
        else:
            print("Error: Please enter a number from 1 to 4.")


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    common_file_parser = argparse.ArgumentParser(add_help=False)
    common_file_parser.add_argument(
        "--file",
        type=Path,
        default=argparse.SUPPRESS,
        help=f"Path to the CSV data file (default: {DEFAULT_DATA_FILE})",
    )

    parser = argparse.ArgumentParser(
        description="Record daily expenses, save them to CSV, and view monthly summaries.",
        parents=[common_file_parser],
    )
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser(
        "add",
        help="Add a new expense",
        parents=[common_file_parser],
    )
    add_parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="Expense date in YYYY-MM-DD format (default: today)",
    )
    add_parser.add_argument(
        "--category",
        required=True,
        help="Expense category (e.g., Food, Transport, Utilities)",
    )
    add_parser.add_argument(
        "--amount",
        required=True,
        help="Expense amount (must be positive)",
    )
    add_parser.add_argument(
        "--note",
        default="",
        help="Optional description or note",
    )

    list_parser = subparsers.add_parser(
        "list",
        help="List recorded expenses",
        parents=[common_file_parser],
    )
    list_parser.add_argument(
        "--month",
        help="Optional month filter in YYYY-MM format",
    )

    summary_parser = subparsers.add_parser(
        "summary",
        help="Print a monthly spending summary",
        parents=[common_file_parser],
    )
    summary_parser.add_argument(
        "--month",
        required=True,
        help="Month to summarize in YYYY-MM format",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for CLI and interactive modes."""
    parser = build_parser()
    args = parser.parse_args(argv)
    file_path = getattr(args, "file", DEFAULT_DATA_FILE)

    if args.command is None:
        return run_interactive(file_path)

    try:
        if args.command == "add":
            saved = add_expense(
                file_path=file_path,
                date_text=args.date,
                category_text=args.category,
                amount_text=args.amount,
                note_text=args.note,
            )
            print(
                f"Added expense: {saved['date']} | {saved['category']} | "
                f"${saved['amount']:.2f}" + (f" | {saved['note']}" if saved["note"] else "")
            )
        elif args.command == "list":
            expenses = load_expenses(file_path)
            if args.month:
                expenses = filter_expenses_by_month(expenses, args.month)
            print(format_expenses_table(expenses))
        elif args.command == "summary":
            expenses = load_expenses(file_path)
            summary = summarize_month(expenses, args.month)
            print(format_monthly_summary(summary))
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
