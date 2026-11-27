"""
test_act2_utils.py - Verification and regression test suite for Act 2 routines.
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Add src to path
SRC_DIR = Path(__file__).resolve().parent.parent / 'src'
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from act2_utils import (
    validate_departments,
    decompose_fund_gap,
    cluster_bootstrap_median_diff,
    cluster_bootstrap_median_diff_by_group,
    cluster_bootstrap_fund_gap,
    cluster_bootstrap_spend_share,
    classify_sector,
    cles,
    INFRA_DEPTS_PRIMARY,
    SOCIAL_DEPTS_PRIMARY
)


def test_decompose_fund_gap_identity():
    """
    Test 1: Đẳng thức bắt buộc gap_total == gap_general + gap_other (< 1e-6).
    """
    rng = np.random.default_rng(42)
    n = 200
    df_synth = pd.DataFrame({
        'sector': rng.choice(['Infrastructure & Operations', 'Social Welfare & Community'], size=n),
        'fund_desc': rng.choice(['General Fund', 'Capital Fund', 'Water Utility Fund'], size=n),
        'transaction_amount': rng.uniform(10, 5000, size=n)
    })
    
    decomp = decompose_fund_gap(
        df=df_synth,
        sector_col='sector',
        sector_a='Infrastructure & Operations',
        sector_b='Social Welfare & Community',
        fund_col='fund_desc',
        general_label='General Fund',
        amount_col='transaction_amount'
    )
    
    gap_tot = decomp.loc[2, 'Tổng chi (Total)']
    gap_gen = decomp.loc[2, 'Quỹ chung (General Fund)']
    gap_oth = decomp.loc[2, 'Quỹ khác (Other Funds)']
    
    assert abs(gap_tot - (gap_gen + gap_oth)) < 1e-6, f"Lệch đẳng thức: {gap_tot} != {gap_gen} + {gap_oth}"


def test_synthetic_shift_coverage():
    """
    Test 2: Dữ liệu tổng hợp có chênh lệch thật +100: CI 95% chứa +100.
    """
    rng = np.random.default_rng(42)
    n_days = 60
    rows_per_day = 30
    
    dates = []
    amounts = []
    is_end = []
    
    date_seq = pd.date_range('2025-01-01', periods=n_days, freq='D').strftime('%Y-%m-%d')
    for d in range(n_days):
        end_flag = (d % 6 == 0)
        base = 300.0 if end_flag else 200.0
        daily_amounts = rng.exponential(scale=base, size=rows_per_day)
        daily_amounts = daily_amounts - np.median(daily_amounts) + base
        
        dates.extend([date_seq[d]] * rows_per_day)
        amounts.extend(daily_amounts)
        is_end.extend([end_flag] * rows_per_day)
        
    df_synth = pd.DataFrame({
        'date': dates,
        'department': 'TestDept',
        'is_period_end': is_end,
        'transaction_amount': amounts
    })
    
    res = cluster_bootstrap_median_diff_by_group(
        df=df_synth,
        group_col='department',
        flag_col='is_period_end',
        amount_col='transaction_amount',
        cluster_col='date',
        min_rows=50,
        B=500,
        seed=42
    )
    
    row = res['by_group'].iloc[0]
    ci_l = row['ci_lower']
    ci_u = row['ci_upper']
    
    assert ci_l <= 100.0 <= ci_u, f"95% CI [{ci_l:.2f}, {ci_u:.2f}] không chứa giá trị thật +100.0"


def test_cluster_bootstrap_single_group_benchmark():
    """
    Test 3: Chạy cluster_bootstrap_median_diff_by_group với một nhóm 'toàn bộ' trên dữ liệu 2025 thật:
    CI phải gần (±$15) CI hiện có [138.36, 283.92].
    """
    raw_path = Path(__file__).resolve().parent.parent / 'data/raw/Accounts_Payable_Current.csv'
    if not raw_path.exists():
        print("Bỏ qua test_cluster_bootstrap_single_group_benchmark vì không thấy file CSV.")
        return
        
    df = pd.read_csv(raw_path)
    df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
    df_2025 = df[df['transaction_date'].dt.year == 2025].copy()
    days_in_month = df_2025['transaction_date'].dt.days_in_month
    df_2025['is_period_end'] = (days_in_month - df_2025['transaction_date'].dt.day) <= 4
    df_2025['date'] = df_2025['transaction_date'].dt.date
    df_2025['all_group'] = 'Citywide'
    
    res = cluster_bootstrap_median_diff_by_group(
        df=df_2025,
        group_col='all_group',
        flag_col='is_period_end',
        amount_col='transaction_amount',
        cluster_col='date',
        min_rows=100,
        B=2000,
        seed=42
    )
    
    row = res['by_group'].iloc[0]
    ci_l = row['ci_lower']
    ci_u = row['ci_upper']
    
    anchor_l = 138.36
    anchor_u = 283.92
    
    assert abs(ci_l - anchor_l) <= 15.0, f"ci_lower {ci_l:.2f} lệch quá $15 so với anchor {anchor_l}"
    assert abs(ci_u - anchor_u) <= 15.0, f"ci_upper {ci_u:.2f} lệch quá $15 so với anchor {anchor_u}"


def test_validate_departments_real_data():
    """
    Test 4: Kiểm tra validate_departments trên dữ liệu thật 2025: không thiếu phòng ban cốt lõi.
    """
    raw_path = Path(__file__).resolve().parent.parent / 'data/raw/Accounts_Payable_Current.csv'
    if not raw_path.exists():
        print("Bỏ qua test_validate_departments_real_data vì không thấy file CSV.")
        return
    df = pd.read_csv(raw_path)
    df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
    df_2025 = df[df['transaction_date'].dt.year == 2025].copy()
    
    summary = validate_departments(df_2025)
    assert isinstance(summary, pd.DataFrame)
    assert 'department' in summary.columns
    assert 'row_count' in summary.columns
    assert 'total_amount' in summary.columns
    assert len(summary) > 0


def test_classify_sector_schemes():
    """
    Test 5: Kiểm tra classify_sector cho đủ 3 scheme ('primary', 'three_sector', 'swapped').
    """
    df_test = pd.DataFrame({
        'department': ['Utilities', 'Parks and Recreation', 'Police', 'Unknown Dept']
    })
    s_prim = classify_sector(df_test, scheme='primary').tolist()
    s_three = classify_sector(df_test, scheme='three_sector').tolist()
    s_swap = classify_sector(df_test, scheme='swapped').tolist()

    assert s_prim == ['Infrastructure & Operations', 'Social Welfare & Community', 'Unclassified', 'Unclassified']
    assert s_three == ['Infrastructure & Operations', 'Social Welfare & Community', 'Public Safety & Administration', 'Unclassified']
    assert s_swap == ['Infrastructure & Operations', 'Infrastructure & Operations', 'Unclassified', 'Unclassified']


def test_cles_exact_values():
    """
    Test 6: Kiểm tra cles với nhóm tách biệt hoàn toàn, giống hệt, và có NaN.
    """
    assert cles(np.array([10.0, 20.0]), np.array([1.0, 2.0])) == 1.0
    assert cles(np.array([5.0, 5.0]), np.array([5.0, 5.0])) == 0.5
    assert abs(cles(np.array([10.0, np.nan]), np.array([1.0])) - 1.0) < 1e-12


def test_cluster_bootstrap_spend_share_and_fund_gap():
    """
    Test 7: Kiểm tra cluster_bootstrap_spend_share (tổng 2 khối = 100%) và cluster_bootstrap_fund_gap (đẳng thức từng mẫu boot).
    """
    df_synth = pd.DataFrame({
        'vendor_name': ['V1', 'V1', 'V2', 'V3', 'V4'],
        'sector': [
            'Infrastructure & Operations', 'Infrastructure & Operations',
            'Social Welfare & Community', 'Social Welfare & Community', 'Infrastructure & Operations'
        ],
        'fund_desc': ['Water Utility Fund', 'General Fund', 'General Fund', 'Sugar Tax Fund', 'Fleet Fund'],
        'transaction_amount': [600.0, 100.0, 200.0, 100.0, 100.0],
    })
    res_infra = cluster_bootstrap_spend_share(
        df_synth, 'sector', 'Infrastructure & Operations', 'transaction_amount', 'vendor_name',
        baseline_sector='Social Welfare & Community', B=100, seed=42
    )
    res_soc = cluster_bootstrap_spend_share(
        df_synth, 'sector', 'Social Welfare & Community', 'transaction_amount', 'vendor_name',
        baseline_sector='Infrastructure & Operations', B=100, seed=42
    )
    assert abs((res_infra['share'] + res_soc['share']) - 100.0) < 1e-6

    gap_boot = cluster_bootstrap_fund_gap(
        df_synth, 'sector', 'Infrastructure & Operations', 'Social Welfare & Community',
        cluster_col='vendor_name', B=100, seed=42
    )
    assert abs(gap_boot['gap_total']['estimate'] - (gap_boot['gap_general']['estimate'] + gap_boot['gap_other']['estimate'])) < 1e-6
    diff_boot = gap_boot['gap_total']['boot'] - (gap_boot['gap_general']['boot'] + gap_boot['gap_other']['boot'])
    assert np.all(np.abs(diff_boot) < 1e-6)


def test_edge_cases_and_invalid_scheme():
    """
    Test 8: Kiểm tra ValueError khi scheme không hợp lệ, xử lý NaN trong cluster_col,
    và dữ liệu rỗng cho cluster_bootstrap_spend_share / cluster_bootstrap_fund_gap.
    """
    # (a) classify_sector raises ValueError on unknown scheme
    df_scheme = pd.DataFrame({'department': ['Utilities']})
    raised = False
    try:
        classify_sector(df_scheme, scheme='invalid_scheme')
    except ValueError:
        raised = True
    assert raised, "classify_sector phải raise ValueError với scheme không hợp lệ"

    # (b) cluster_bootstrap_median_diff handles NaN in cluster_col without dropping rows
    # If NaN rows were dropped by groupby, all True rows (amount=100) or False rows (amount=10) would disappear
    df_nan_cluster = pd.DataFrame({
        'date': [np.nan, np.nan, '2025-01-02', '2025-01-02'],
        'is_period_end': [True, False, True, False],
        'transaction_amount': [100.0, 10.0, 110.0, 20.0],
    })
    res_med = cluster_bootstrap_median_diff(
        df=df_nan_cluster,
        flag_col='is_period_end',
        amount_col='transaction_amount',
        cluster_col='date',
        B=50,
        seed=42,
    )
    # Observed diff includes NaN-cluster rows: median([100, 110]) - median([10, 20]) = 105 - 15 = 90
    assert abs(res_med['diff_median'] - 90.0) < 1e-6
    assert len(res_med['boot_diffs']) == 50

    # Also verify case where all True rows are in the NaN cluster (would return NaN if dropped)
    df_nan_only_true = pd.DataFrame({
        'date': [np.nan, np.nan, '2025-01-02', '2025-01-02'],
        'is_period_end': [True, False, False, False],
        'transaction_amount': [100.0, 10.0, 20.0, 30.0],
    })
    res_nan_only = cluster_bootstrap_median_diff(
        df=df_nan_only_true,
        flag_col='is_period_end',
        amount_col='transaction_amount',
        cluster_col='date',
        B=20,
        seed=42,
    )
    assert abs(res_nan_only['diff_median'] - 80.0) < 1e-6
    assert not np.isnan(res_nan_only['ci_lower'])

    # (c) cluster_bootstrap_spend_share and cluster_bootstrap_fund_gap handle empty DataFrame gracefully
    df_empty = pd.DataFrame(columns=['vendor_name', 'sector', 'fund_desc', 'transaction_amount'])
    empty_share = cluster_bootstrap_spend_share(
        df_empty, 'sector', 'Infrastructure & Operations', 'transaction_amount', 'vendor_name',
        baseline_sector='Social Welfare & Community', B=50, seed=42
    )
    assert np.isnan(empty_share['share'])
    assert np.isnan(empty_share['ci_lower'])
    assert np.isnan(empty_share['ci_upper'])
    assert len(empty_share['boot_shares']) == 0

    empty_gap = cluster_bootstrap_fund_gap(
        df_empty, 'sector', 'Infrastructure & Operations', 'Social Welfare & Community',
        cluster_col='vendor_name', B=50, seed=42
    )
    for k in ('gap_total', 'gap_general', 'gap_other'):
        assert np.isnan(empty_gap[k]['estimate'])
        assert np.isnan(empty_gap[k]['ci_lower'])
        assert np.isnan(empty_gap[k]['ci_upper'])
        assert len(empty_gap[k]['boot']) == 0


if __name__ == '__main__':
    print("Running test_decompose_fund_gap_identity...")
    test_decompose_fund_gap_identity()
    print("PASSED: test_decompose_fund_gap_identity")

    print("Running test_synthetic_shift_coverage...")
    test_synthetic_shift_coverage()
    print("PASSED: test_synthetic_shift_coverage")

    print("Running test_cluster_bootstrap_single_group_benchmark...")
    test_cluster_bootstrap_single_group_benchmark()
    print("PASSED: test_cluster_bootstrap_single_group_benchmark")

    print("Running test_validate_departments_real_data...")
    test_validate_departments_real_data()
    print("PASSED: test_validate_departments_real_data")

    print("Running test_classify_sector_schemes...")
    test_classify_sector_schemes()
    print("PASSED: test_classify_sector_schemes")

    print("Running test_cles_exact_values...")
    test_cles_exact_values()
    print("PASSED: test_cles_exact_values")

    print("Running test_cluster_bootstrap_spend_share_and_fund_gap...")
    test_cluster_bootstrap_spend_share_and_fund_gap()
    print("PASSED: test_cluster_bootstrap_spend_share_and_fund_gap")

    print("Running test_edge_cases_and_invalid_scheme...")
    test_edge_cases_and_invalid_scheme()
    print("PASSED: test_edge_cases_and_invalid_scheme")

    print("\nALL 8 TESTS PASSED SUCCESSFULLY!")
