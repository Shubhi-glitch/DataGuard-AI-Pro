import json

import numpy as np
import pandas as pd
import pytest
from analyzer import DataAnalyzer

rng = np.random.default_rng(0)


def test_clean_data_scores_100():
    df = pd.DataFrame({"a": rng.uniform(size=200), "b": rng.uniform(size=200)})
    result = DataAnalyzer(df).run_full_analysis()
    assert result["quality_score"] == 100
    assert result["anomalies"]["total_anomalies"] == 0


def test_planted_outliers_are_found():
    values = rng.normal(size=(300, 2))
    values[[10, 200]] = 50
    result = DataAnalyzer(pd.DataFrame(values, columns=["a", "b"])).detect_anomalies()
    assert set(result["row_numbers"][:2]) == {11, 201}


def test_missing_values_and_duplicates_are_counted():
    df = pd.DataFrame({"city": ["Pune", "Pune", None, "Delhi"], "n": [1, 1, 2, 3]})
    result = DataAnalyzer(df).run_full_analysis()
    assert result["missing_values"] == {"city": {"count": 1, "percentage": 25.0}}
    assert result["duplicates"]["count"] == 1
    assert result["quality_score"] < 100


def test_inconsistent_text_is_reported():
    df = pd.DataFrame({"city": ["Delhi", "delhi ", "Pune"], "ok": ["x", "y", "z"]})
    assert DataAnalyzer(df).check_inconsistencies() == {"city": "Mixed case, Extra spaces"}


def test_result_is_valid_json_even_with_empty_columns():
    df = pd.DataFrame({"empty": [np.nan] * 30, "n": range(30), "when": pd.date_range("2026-01-01", periods=30)})
    json.dumps(DataAnalyzer(df).run_full_analysis(), allow_nan=False)


def test_empty_dataset_is_rejected():
    with pytest.raises(ValueError):
        DataAnalyzer(pd.DataFrame({"a": []}))
