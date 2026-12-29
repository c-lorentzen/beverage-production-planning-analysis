"""Database-independent checks for synthetic plans and statistical methods."""

import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import pandas as pd

# Match the import path used when running the scripts directly.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from descriptive_statistics import first_quartile, third_quartile, summarize_by_flavor
from generate_synthetic_data import generate_data
from statistical_inference import analyze_mean
from statistical_visualizations import split_outliers


class SyntheticPlansTests(unittest.TestCase):
    """Check the committed CSV and in-memory generator."""

    @classmethod
    def setUpClass(cls):
        cls.plans = pd.read_csv(
            ROOT / "data" / "synthetic" / "synthetic_monthly_plans.csv"
        )

    def test_fixed_seed_reproduces_committed_plans(self):
        generated = generate_data()
        pd.testing.assert_frame_equal(generated, generate_data())
        generated["plan_month"] = generated["plan_month"].astype(str)
        pd.testing.assert_frame_equal(generated, self.plans)

    def test_one_plan_per_month_and_flavor(self):
        flavors = ["Black", "Blue", "Gold", "Green", "Ponche de Frutas", "Sandia", "Uva"]
        self.assertEqual(len(self.plans), 112)
        self.assertFalse(self.plans.isna().any().any())
        self.assertEqual(self.plans["plan_month"].nunique(), 16)
        self.assertEqual(
            self.plans.groupby("flavor").size().to_dict(),
            dict.fromkeys(flavors, 16)
        )
        self.assertFalse(self.plans.duplicated(["plan_month", "flavor"]).any())

    def test_positive_whole_cases_and_packaging(self):
        quantities = self.plans["planned_quantity"]
        self.assertTrue(pd.api.types.is_integer_dtype(quantities))
        self.assertTrue((quantities > 0).all())
        self.assertTrue((self.plans["quantity_unit"] == "cases").all())
        self.assertTrue((self.plans["can_size_ml"] == 695).all())
        self.assertTrue((self.plans["cans_per_case"] == 12).all())
        self.assertTrue((self.plans["production_line_id"] == 1).all())

    def test_gold_inference_regression(self):
        gold = self.plans.loc[self.plans["flavor"] == "Gold", "planned_quantity"]
        with redirect_stdout(StringIO()) as output:
            result = analyze_mean(gold)

        self.assertEqual(result["sample_size"], 16)
        self.assertEqual(result["mean"], 1509.4375)
        self.assertAlmostEqual(result["std_dev"], 216.3876, places=4)
        self.assertAlmostEqual(result["t_statistic"], 0.1745, places=4)
        self.assertAlmostEqual(result["p_value"], 0.863840, places=6)
        self.assertFalse(result["reject_null"])
        self.assertIn("Decision: Fail to reject H0.", output.getvalue())


class StatisticalMethodsTests(unittest.TestCase):
    """Verify calculations against hand-worked examples."""

    def test_center_and_sample_spread_by_flavor(self):
        plans = pd.DataFrame({
            "flavor": ["A", "A", "B", "A", "B", "A"],
            "planned_quantity": [8, 2, 10, 4, 12, 2]
        })
        summary = summarize_by_flavor(plans)
        self.assertEqual(summary.loc["B", "mean_cases"], 11)
        # A has mean 4 and squared deviations totaling 24.
        expected = {
            "sample_size": 4, "mean_cases": 4, "median_cases": 3,
            "minimum_cases": 2, "maximum_cases": 8, "range_cases": 6,
            "sample_variance": 8, "sample_std_dev": 8 ** 0.5,
            "q1": 2, "q3": 6, "iqr_cases": 4
        }
        for measure, value in expected.items():
            with self.subTest(measure=measure):
                self.assertAlmostEqual(summary.loc["A", measure], value)

    def test_median_of_halves_excludes_odd_middle_value(self):
        for sample in ([12, 2, 8, 4], [12, 2, 6, 8, 4]):
            with self.subTest(sample=sample):
                values = pd.Series(sample)
                self.assertEqual(first_quartile(values), 3)
                self.assertEqual(third_quartile(values), 10)

    def test_only_values_strictly_beyond_iqr_fences_are_outliers(self):
        values = pd.Series([3, 4, 10, 14, 20, 21])
        inside, outliers = split_outliers(values, q1=10, q3=14, iqr=4)
        self.assertEqual(inside.tolist(), [4, 10, 14, 20])
        self.assertEqual(outliers.tolist(), [3, 21])

    def test_confidence_interval_and_two_tailed_probability(self):
        # Mean 1499, standard error 1, df 1. The 97.5th percentile is 12.7062.
        with redirect_stdout(StringIO()):
            result = analyze_mean(pd.Series([1498, 1500]))

        lower, upper = result["interval"]
        self.assertAlmostEqual(lower, 1486.2938, places=4)
        self.assertAlmostEqual(upper, 1511.7062, places=4)
        self.assertAlmostEqual(result["t_statistic"], -1)
        self.assertAlmostEqual(result["p_value"], 0.5)

    def test_reject_null_when_interval_excludes_baseline(self):
        with redirect_stdout(StringIO()):
            result = analyze_mean(pd.Series([1519, 1521]))

        self.assertGreater(result["interval"][0], 1500)
        self.assertTrue(result["reject_null"])
