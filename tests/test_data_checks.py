"""
Pytest test suite for data_checks.py
Run with: pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import pytest
from data_checks import run_all_checks

# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def clean_df():
    """A perfectly clean dataset — all checks should pass."""
    return pd.DataFrame({
        'student_id': [1, 2, 3, 4, 5],
        'name'      : ['Alice', 'Bob', 'Carol', 'Dave', 'Eve'],
        'age'       : [20, 21, 22, 23, 24],
        'score'     : [85.0, 90.5, 78.0, 92.0, 88.5]
    })

@pytest.fixture
def dirty_df():
    """A dataset with many problems — several checks should fail."""
    return pd.DataFrame({
        'student id': [1, 1, None, 4, 5],   # space in name, duplicate, null
        'name'      : ['Alice', 'Alice', None, None, None],
        'age'       : [20, 20, -1, 999, None],  # duplicate, negative
        'empty_col' : [None, None, None, None, None]  # fully empty
    })

@pytest.fixture
def empty_df():
    """An empty dataframe."""
    return pd.DataFrame()

# ── Tests ─────────────────────────────────────────────────────────────────────

class TestCleanDataset:
    def test_all_checks_run(self, clean_df):
        results = run_all_checks(clean_df)
        assert len(results) == 10, "Should run exactly 10 checks"

    def test_not_empty(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'Dataset Not Empty')
        assert check['passed'] is True

    def test_no_duplicates(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'No Duplicate Rows')
        assert check['passed'] is True

    def test_no_empty_columns(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'No Fully Empty Columns')
        assert check['passed'] is True

    def test_clean_column_names(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'Clean Column Names')
        assert check['passed'] is True

    def test_has_numeric_columns(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'Has Numeric Columns')
        assert check['passed'] is True

    def test_sufficient_rows(self, clean_df):
        results = run_all_checks(clean_df)
        check = next(r for r in results if r['name'] == 'Sufficient Data Rows')
        assert check['passed'] is True


class TestDirtyDataset:
    def test_detects_duplicates(self, dirty_df):
        results = run_all_checks(dirty_df)
        check = next(r for r in results if r['name'] == 'No Duplicate Rows')
        assert check['passed'] is False

    def test_detects_empty_column(self, dirty_df):
        results = run_all_checks(dirty_df)
        check = next(r for r in results if r['name'] == 'No Fully Empty Columns')
        assert check['passed'] is False

    def test_detects_bad_column_names(self, dirty_df):
        results = run_all_checks(dirty_df)
        check = next(r for r in results if r['name'] == 'Clean Column Names')
        assert check['passed'] is False

    def test_detects_negative_values(self, dirty_df):
        results = run_all_checks(dirty_df)
        check = next(r for r in results if r['name'] == 'No Negative Values in Numeric Columns')
        assert check['passed'] is False

    def test_detects_high_nulls(self, dirty_df):
        results = run_all_checks(dirty_df)
        check = next(r for r in results if r['name'] == 'Missing Values < 20%')
        assert check['passed'] is False


class TestEdgeCases:
    def test_single_row(self):
        df = pd.DataFrame({'col1': [1], 'col2': ['a']})
        results = run_all_checks(df)
        check = next(r for r in results if r['name'] == 'Sufficient Data Rows')
        assert check['passed'] is False

    def test_constant_column_detected(self):
        df = pd.DataFrame({'id': [1,2,3], 'status': ['active','active','active']})
        results = run_all_checks(df)
        check = next(r for r in results if r['name'] == 'No Constant Columns')
        assert check['passed'] is False

    def test_result_has_required_keys(self, clean_df):
        results = run_all_checks(clean_df)
        for r in results:
            assert 'name'   in r
            assert 'desc'   in r
            assert 'passed' in r
            assert 'status' in r
            assert 'detail' in r

    def test_status_matches_passed(self, clean_df):
        results = run_all_checks(clean_df)
        for r in results:
            if r['passed']:
                assert r['status'] == 'PASS'
            else:
                assert r['status'] == 'FAIL'
