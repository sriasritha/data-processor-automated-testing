import pandas as pd

def run_all_checks(df: pd.DataFrame) -> list:
    """
    Runs a suite of automated data quality checks on a DataFrame.
    Returns a list of test result dicts.
    """
    results = []

    # ── 1. Check: File is not empty ─────────────────────────────────────────
    results.append(_check(
        name    = 'Dataset Not Empty',
        desc    = 'Verifies the CSV has at least one row of data.',
        passed  = len(df) > 0,
        detail  = f'{len(df)} rows found.' if len(df) > 0 else 'Dataset is empty!'
    ))

    # ── 2. Check: No completely empty columns ───────────────────────────────
    empty_cols = [c for c in df.columns if df[c].isnull().all()]
    results.append(_check(
        name    = 'No Fully Empty Columns',
        desc    = 'Checks that no column is entirely null/missing.',
        passed  = len(empty_cols) == 0,
        detail  = f'All columns have data.' if not empty_cols
                  else f'Fully empty columns: {", ".join(empty_cols)}'
    ))

    # ── 3. Check: Missing values < 20% per column ───────────────────────────
    high_null_cols = []
    for col in df.columns:
        pct = df[col].isnull().mean() * 100
        if pct > 20:
            high_null_cols.append(f'{col} ({pct:.1f}%)')

    results.append(_check(
        name    = 'Missing Values < 20%',
        desc    = 'Each column should have less than 20% missing values.',
        passed  = len(high_null_cols) == 0,
        detail  = 'All columns are within acceptable null threshold.' if not high_null_cols
                  else f'High null columns: {", ".join(high_null_cols)}'
    ))

    # ── 4. Check: No duplicate rows ─────────────────────────────────────────
    dup_count = int(df.duplicated().sum())
    results.append(_check(
        name    = 'No Duplicate Rows',
        desc    = 'Checks for exact duplicate records in the dataset.',
        passed  = dup_count == 0,
        detail  = 'No duplicate rows found.' if dup_count == 0
                  else f'{dup_count} duplicate row(s) detected.'
    ))

    # ── 5. Check: Column names are clean (no spaces/special chars) ──────────
    bad_names = [c for c in df.columns if ' ' in c or not c.replace('_','').isalnum()]
    results.append(_check(
        name    = 'Clean Column Names',
        desc    = 'Column names should have no spaces or special characters.',
        passed  = len(bad_names) == 0,
        detail  = 'All column names are clean.' if not bad_names
                  else f'Problematic columns: {", ".join(bad_names)}'
    ))

    # ── 6. Check: Numeric columns have no negative values (optional) ────────
    neg_cols = []
    for col in df.select_dtypes(include='number').columns:
        if (df[col] < 0).any():
            neg_cols.append(col)

    results.append(_check(
        name    = 'No Negative Values in Numeric Columns',
        desc    = 'Numeric columns should not contain unexpected negative values.',
        passed  = len(neg_cols) == 0,
        detail  = 'No negative values found.' if not neg_cols
                  else f'Negative values in: {", ".join(neg_cols)}'
    ))

    # ── 7. Check: Consistent data types per column ──────────────────────────
    mixed_cols = []
    for col in df.columns:
        col_data = df[col].dropna()
        if col_data.empty:
            continue
        type_set = set(type(v).__name__ for v in col_data)
        if len(type_set) > 1:
            mixed_cols.append(col)

    results.append(_check(
        name    = 'Consistent Data Types',
        desc    = 'Each column should contain values of the same data type.',
        passed  = len(mixed_cols) == 0,
        detail  = 'All columns have consistent data types.' if not mixed_cols
                  else f'Mixed types in: {", ".join(mixed_cols)}'
    ))

    # ── 8. Check: At least one numeric column exists ─────────────────────────
    num_cols = df.select_dtypes(include='number').columns.tolist()
    results.append(_check(
        name    = 'Has Numeric Columns',
        desc    = 'Dataset should contain at least one numeric column for analysis.',
        passed  = len(num_cols) > 0,
        detail  = f'Numeric columns: {", ".join(num_cols)}' if num_cols
                  else 'No numeric columns found.'
    ))

    # ── 9. Check: Row count is reasonable (> 1 row) ──────────────────────────
    results.append(_check(
        name    = 'Sufficient Data Rows',
        desc    = 'Dataset should have more than 1 row to be meaningful.',
        passed  = len(df) > 1,
        detail  = f'{len(df)} rows — sufficient for analysis.' if len(df) > 1
                  else 'Only 1 or 0 rows found. Too little data.'
    ))

    # ── 10. Check: No column has all identical values ─────────────────────────
    constant_cols = [c for c in df.columns if df[c].nunique() == 1]
    results.append(_check(
        name    = 'No Constant Columns',
        desc    = 'Columns where every value is the same carry no useful information.',
        passed  = len(constant_cols) == 0,
        detail  = 'All columns have varied values.' if not constant_cols
                  else f'Constant (useless) columns: {", ".join(constant_cols)}'
    ))

    return results


def _check(name: str, desc: str, passed: bool, detail: str) -> dict:
    return {
        'name'  : name,
        'desc'  : desc,
        'passed': passed,
        'status': 'PASS' if passed else 'FAIL',
        'detail': detail
    }
