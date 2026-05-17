"""Unit tests for the ETL transform logic."""

import sys
import os
import unittest
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from etl_process import extract_data, transform_data


SAMPLE_CSV = os.path.join(os.path.dirname(__file__), "..", "data", "raw_sales_data.csv")


class TestExtractData(unittest.TestCase):
    def test_extract_valid_csv(self):
        df = extract_data(SAMPLE_CSV)
        self.assertFalse(df.empty)
        self.assertGreater(len(df), 0)

    def test_extract_missing_file(self):
        df = extract_data("nonexistent.csv")
        self.assertTrue(df.empty)


class TestTransformData(unittest.TestCase):
    def setUp(self):
        self.raw_df = extract_data(SAMPLE_CSV)
        self.cleaned_df = transform_data(self.raw_df)

    def test_columns_lowercased(self):
        for col in self.cleaned_df.columns:
            self.assertEqual(col, col.lower())
            self.assertNotIn(" ", col)

    def test_no_duplicate_order_ids(self):
        self.assertTrue(self.cleaned_df["order_id"].is_unique)

    def test_no_null_order_ids(self):
        self.assertFalse(self.cleaned_df["order_id"].isna().any())

    def test_no_null_order_dates(self):
        self.assertFalse(self.cleaned_df["order_date"].isna().any())

    def test_total_revenue_calculated(self):
        self.assertIn("total_revenue", self.cleaned_df.columns)
        for _, row in self.cleaned_df.iterrows():
            expected = row["price"] * row["quantity"]
            self.assertAlmostEqual(row["total_revenue"], expected, places=2)

    def test_missing_price_filled_with_zero(self):
        # ORD012 has missing price in raw data
        raw = pd.DataFrame({
            "Order ID": ["ORD100"],
            "Product Name": ["Test"],
            "Product Category": ["Cat"],
            "Price": [None],
            "Quantity": [1],
            "Order Date": ["2026-01-01"]
        })
        cleaned = transform_data(raw)
        self.assertEqual(cleaned.iloc[0]["price"], 0.0)

    def test_invalid_date_dropped(self):
        # Rows with invalid dates should be dropped
        raw = pd.DataFrame({
            "Order ID": ["ORD200"],
            "Product Name": ["Bad"],
            "Product Category": ["Cat"],
            "Price": [10.0],
            "Quantity": [1],
            "Order Date": ["Invalid Date"]
        })
        cleaned = transform_data(raw)
        self.assertTrue(cleaned.empty)

    def test_empty_dataframe(self):
        cleaned = transform_data(pd.DataFrame())
        self.assertTrue(cleaned.empty)


if __name__ == "__main__":
    unittest.main()
