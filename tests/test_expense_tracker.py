"""Unit tests for the Command-Line Expense Tracker."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import expense_tracker


class ExpenseValidationTests(unittest.TestCase):
    def test_rejects_empty_and_negative_amounts(self) -> None:
        invalid_amounts = ["", "   ", "-5", "-0.01", "0", "0.00", "abc", "nan", "inf"]
        for raw in invalid_amounts:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    expense_tracker.validate_amount(raw)

    def test_accepts_positive_amounts_and_rounds_to_cents(self) -> None:
        self.assertEqual(expense_tracker.validate_amount("12.5"), 12.5)
        self.assertEqual(expense_tracker.validate_amount(" 19.999 "), 20.0)
        self.assertEqual(expense_tracker.validate_amount(7), 7.0)

    def test_rejects_invalid_dates_and_categories(self) -> None:
        with self.assertRaises(ValueError):
            expense_tracker.validate_date("")
        with self.assertRaises(ValueError):
            expense_tracker.validate_date("2026-02-30")
        with self.assertRaises(ValueError):
            expense_tracker.validate_date("12/29/2026")
        with self.assertRaises(ValueError):
            expense_tracker.validate_category("   ")


class PersistenceAndSummaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "expenses.csv"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_and_reload_persists_to_csv(self) -> None:
        expense_tracker.add_expense(
            self.data_file, "2026-12-10", "Food", "12.50", "Lunch, soup"
        )
        expense_tracker.add_expense(
            self.data_file, "2026-12-12", "Transport", "4.25", "Bus fare"
        )

        loaded = expense_tracker.load_expenses(self.data_file)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["note"], "Lunch, soup")
        self.assertEqual(loaded[1]["amount"], 4.25)

    def test_monthly_summary_totals_and_largest_expense(self) -> None:
        expense_tracker.add_expense(
            self.data_file, "2026-11-30", "Food", "20.00", "November dinner"
        )
        expense_tracker.add_expense(
            self.data_file, "2026-12-01", "Food", "10.50", "Breakfast"
        )
        expense_tracker.add_expense(
            self.data_file, "2026-12-05", "Utilities", "65.00", "Electric bill"
        )
        expense_tracker.add_expense(
            self.data_file, "2026-12-08", "Food", "14.50", "Lunch"
        )

        expenses = expense_tracker.load_expenses(self.data_file)
        summary = expense_tracker.summarize_month(expenses, "2026-12")

        self.assertEqual(summary["month"], "2026-12")
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["total_spent"], 90.0)
        self.assertEqual(summary["by_category"], {"Utilities": 65.0, "Food": 25.0})
        self.assertEqual(
            summary["largest_expense"],
            {
                "date": "2026-12-05",
                "category": "Utilities",
                "amount": 65.0,
                "note": "Electric bill",
            },
        )

    def test_monthly_summary_for_empty_month(self) -> None:
        summary = expense_tracker.summarize_month([], "2026-12")
        self.assertEqual(summary["count"], 0)
        self.assertEqual(summary["total_spent"], 0.0)
        self.assertIsNone(summary["largest_expense"])
        self.assertEqual(
            expense_tracker.format_monthly_summary(summary),
            "No expenses found for 2026-12.",
        )


class CLITests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "cli_expenses.csv"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_cli_add_rejects_negative_amount_with_clear_error(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = expense_tracker.main(
                [
                    "--file",
                    str(self.data_file),
                    "add",
                    "--date",
                    "2026-12-20",
                    "--category",
                    "Food",
                    "--amount",
                    "-10",
                ]
            )
        self.assertEqual(code, 1)
        self.assertIn("negative", stderr.getvalue().lower())
        self.assertFalse(self.data_file.exists())

    def test_cli_add_and_summary_round_trip(self) -> None:
        stdout_add = io.StringIO()
        with redirect_stdout(stdout_add):
            code_add = expense_tracker.main(
                [
                    "add",
                    "--file",
                    str(self.data_file),
                    "--date",
                    "2026-12-21",
                    "--category",
                    "Groceries",
                    "--amount",
                    "42.75",
                    "--note",
                    "Market",
                ]
            )
        self.assertEqual(code_add, 0)
        self.assertIn("$42.75", stdout_add.getvalue())

        stdout_summary = io.StringIO()
        with redirect_stdout(stdout_summary):
            code_summary = expense_tracker.main(
                [
                    "summary",
                    "--file",
                    str(self.data_file),
                    "--month",
                    "2026-12",
                ]
            )
        self.assertEqual(code_summary, 0)
        output = stdout_summary.getvalue()
        self.assertIn("Total Spent  : $42.75", output)
        self.assertIn("Groceries", output)
        self.assertIn("Market", output)


if __name__ == "__main__":
    unittest.main()
