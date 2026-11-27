"""
act2_utils.py - Modular Analytics and Estimation Utilities for Act 2 (Questions 3 & 4)
"""

from typing import Dict, Any, Optional, List
import numpy as np
import pandas as pd
from scipy import stats

# 1. SECTOR CLASSIFICATION & VALIDATION ROUTINES (D3, D6)

# Các phòng ban
VALID_CITY_DEPTS = {
    "City Attorney's Office",
    "City Council",
    "City Manager's Office",
    "Climate Initiatives",
    "Communications and Engagement",
    "Community Vitality",
    "Facilities and Fleet",
    "Finance",
    "Fire-Rescue",
    "Fundwide / Citywide",
    "General Government",
    "Housing and Human Services",
    "Human Resources",
    "Innovation and Technology",
    "Library",
    "Municipal Court",
    "Open Space and Mountain Parks",
    "Parks and Recreation",
    "Planning and Development Services",
    "Police",
    "Police/Fire Pensions",
    "Transportation and Mobility",
    "Utilities"
}

# Hạ tầng
INFRA_DEPTS_PRIMARY = [
    'Utilities',
    'Facilities and Fleet',
    'Transportation and Mobility'
]

# An sinh xã hội
SOCIAL_DEPTS_PRIMARY = [
    'Housing and Human Services',
    'Community Vitality',
    'Parks and Recreation',
    'Library'
]

# An ninh và Hành chính
PUBLIC_SAFETY_ADMIN_DEPTS = [
    'Police',
    'Fire-Rescue',
    "City Manager's Office",
    "City Attorney's Office",
    'Finance',
    'Human Resources',
    'Innovation and Technology',
    'Communications and Engagement',
    'Municipal Court',
    'City Council'
]

# Map của các phòng ban vào các khối
PRIMARY_MAPPING = {
    'Utilities': 'Infrastructure & Operations',
    'Facilities and Fleet': 'Infrastructure & Operations',
    'Transportation and Mobility': 'Infrastructure & Operations',
    'Housing and Human Services': 'Social Welfare & Community',
    'Community Vitality': 'Social Welfare & Community',
    'Parks and Recreation': 'Social Welfare & Community',
    'Library': 'Social Welfare & Community'
}

THREE_SECTOR_MAPPING = {
    **PRIMARY_MAPPING,
    **{dept: 'Public Safety & Administration' for dept in PUBLIC_SAFETY_ADMIN_DEPTS}
}

SWAPPED_MAPPING = {
    **PRIMARY_MAPPING,
    'Parks and Recreation': 'Infrastructure & Operations'
}

assert set(INFRA_DEPTS_PRIMARY).issubset(VALID_CITY_DEPTS), "Lỗi: Có phòng ban trong INFRA_DEPTS_PRIMARY không tồn tại trong dữ liệu!"
assert set(SOCIAL_DEPTS_PRIMARY).issubset(VALID_CITY_DEPTS), "Lỗi: Có phòng ban trong SOCIAL_DEPTS_PRIMARY không tồn tại trong dữ liệu!"
assert set(PUBLIC_SAFETY_ADMIN_DEPTS).issubset(VALID_CITY_DEPTS), "Lỗi: Có phòng ban trong PUBLIC_SAFETY_ADMIN_DEPTS không tồn tại trong dữ liệu!"


def classify_sector(df: pd.DataFrame, dept_col: str = 'department', scheme: str = 'primary') -> pd.Series:
    """
    Phân loại phòng ban sang khối chính sách bằng dictionary mapping.
    scheme: 'primary' (7 phòng ban), 'three_sector' (3 khối), 'swapped' (chuyển Parks sang Hạ tầng).
    """
    mappings = {
        'primary': PRIMARY_MAPPING,
        'three_sector': THREE_SECTOR_MAPPING,
        'swapped': SWAPPED_MAPPING,
    }
    if scheme not in mappings:
        raise ValueError(f"Kịch bản phân loại không hợp lệ: {scheme}")

    clean_depts = df[dept_col].astype(str).str.strip()
    return clean_depts.map(mappings[scheme]).fillna('Unclassified')


def validate_departments(
    df: pd.DataFrame,
    dept_col: str = 'department',
    amount_col: str = 'transaction_amount'
) -> pd.DataFrame:
    """
    Liệt kê các phòng ban nằm ngoài phân loại chính 7 phòng ban (Unclassified) kèm số dòng và tổng tiền.
    """
    dept_series = df[dept_col].fillna('Unassigned').astype(str).str.strip()
    unclassified = sorted(list(set(dept_series.unique()) - set(PRIMARY_MAPPING.keys())))

    records = []
    total_rows = len(df)
    total_spend = float(df[amount_col].sum())
    for dept in unclassified:
        sub = df[dept_series == dept]
        dept_spend = float(sub[amount_col].sum())
        records.append({
            'department': dept,
            'row_count': len(sub),
            'total_amount': dept_spend,
            'pct_rows': float(len(sub) / total_rows * 100.0) if total_rows > 0 else 0.0,
            'pct_spend': float(dept_spend / total_spend * 100.0) if total_spend != 0 else 0.0,
        })

    if not records:
        return pd.DataFrame(columns=['department', 'row_count', 'total_amount', 'pct_rows', 'pct_spend'])
    return pd.DataFrame(records).sort_values(by='total_amount', ascending=False).reset_index(drop=True)

# 2. NON-PARAMETRIC EFFECT SIZES (D5)

def cles(x: np.ndarray, y: np.ndarray) -> float:
    """
    Common Language Effect Size (CLES): P(X > Y) + 0.5 * P(X == Y) = U / (n1 * n2).
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x[~np.isnan(x)]
    y = y[~np.isnan(y)]

    n1, n2 = len(x), len(y)
    if n1 == 0 or n2 == 0:
        return np.nan

    u_stat, _ = stats.mannwhitneyu(x, y, alternative='two-sided')
    return float(u_stat / (n1 * n2))


# 3. STATISTICAL ESTIMATION & BOOTSTRAP ROUTINES

def cluster_bootstrap_median_diff(
    df: pd.DataFrame,
    flag_col: str,
    amount_col: str,
    cluster_col: str,
    B: int = 2000,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Cluster Bootstrap lấy mẫu có hoàn lại theo cụm (ví dụ: ngày giao dịch) để ước lượng
    khoảng tin cậy 95% cho chênh lệch trung vị (nhóm True - nhóm False).
    """
    rng = np.random.default_rng(seed)

    df_work = df
    if df[cluster_col].isna().any():
        df_work = df.copy()
        df_work[cluster_col] = df_work[cluster_col].fillna('__MISSING_CLUSTER__')

    cluster_map = {}
    for cluster_id, group_df in df_work.groupby(cluster_col):
        t_vals = group_df[group_df[flag_col]][amount_col].values
        f_vals = group_df[~group_df[flag_col]][amount_col].values
        cluster_map[cluster_id] = (t_vals, f_vals)

    cluster_keys = np.array(list(cluster_map.keys()))
    n_clusters = len(cluster_keys)

    obs_t = df_work[df_work[flag_col]][amount_col].values
    obs_f = df_work[~df_work[flag_col]][amount_col].values
    if len(obs_t) == 0 or len(obs_f) == 0:
        return {'diff_median': np.nan, 'ci_lower': np.nan, 'ci_upper': np.nan, 'boot_diffs': np.array([])}
    obs_diff = float(np.nanmedian(obs_t) - np.nanmedian(obs_f))

    boot_diffs = np.empty(B, dtype=float)
    for b in range(B):
        sampled_keys = rng.choice(cluster_keys, size=n_clusters, replace=True)
        sample_t = [cluster_map[k][0] for k in sampled_keys if len(cluster_map[k][0]) > 0]
        sample_f = [cluster_map[k][1] for k in sampled_keys if len(cluster_map[k][1]) > 0]

        if not sample_t or not sample_f:
            boot_diffs[b] = np.nan
        else:
            boot_diffs[b] = np.nanmedian(np.concatenate(sample_t)) - np.nanmedian(np.concatenate(sample_f))

    return {
        'diff_median': obs_diff,
        'ci_lower': float(np.nanpercentile(boot_diffs, 2.5)),
        'ci_upper': float(np.nanpercentile(boot_diffs, 97.5)),
        'boot_diffs': boot_diffs,
    }


def cluster_bootstrap_median_diff_by_group(
    df: pd.DataFrame,
    group_col: str,
    flag_col: str,
    amount_col: str,
    cluster_col: str,
    min_rows: int = 100,
    B: int = 1000,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Chạy Cluster Bootstrap chênh lệch trung vị cho từng nhóm (phòng ban) đủ điều kiện
    có ít nhất min_rows ở cả hai kỳ (cuối tháng và ngày thường).
    """
    df_work = df.copy()
    if df_work[group_col].isna().any():
        df_work[group_col] = df_work[group_col].fillna('Unassigned')

    records = []
    excluded_list = []
    included_rows = 0

    for g_name, grp in df_work.groupby(group_col):
        grp_end = grp[grp[flag_col]]
        grp_reg = grp[~grp[flag_col]]
        n_end, n_reg = len(grp_end), len(grp_reg)

        if n_end < min_rows or n_reg < min_rows:
            excluded_list.append({
                'group': g_name,
                'n_end': n_end,
                'n_reg': n_reg,
                'total_rows': len(grp),
                'total_amount': float(grp[amount_col].sum()),
                'reason': f'Số dòng chưa đạt ngưỡng >= {min_rows} ở cả hai kỳ ({n_end}/{n_reg})'
            })
            continue

        boot_res = cluster_bootstrap_median_diff(
            df=grp,
            flag_col=flag_col,
            amount_col=amount_col,
            cluster_col=cluster_col,
            B=B,
            seed=seed
        )
        ci_l, ci_u = boot_res['ci_lower'], boot_res['ci_upper']
        if ci_l > 0.0:
            status = 'Dương'
        elif ci_u < 0.0:
            status = 'Âm'
        else:
            status = 'Bao trùm 0'

        included_rows += len(grp)
        records.append({
            'group': g_name,
            'n_end': n_end,
            'n_reg': n_reg,
            'med_end': float(grp_end[amount_col].median()),
            'med_reg': float(grp_reg[amount_col].median()),
            'diff': boot_res['diff_median'],
            'ci_lower': ci_l,
            'ci_upper': ci_u,
            'status': status,
            'boot_diffs': boot_res['boot_diffs']
        })

    df_by_group = (
        pd.DataFrame(records).sort_values('diff', ascending=False).reset_index(drop=True)
        if records else pd.DataFrame(columns=['group', 'n_end', 'n_reg', 'med_end', 'med_reg', 'diff', 'ci_lower', 'ci_upper', 'status', 'boot_diffs'])
    )
    df_excluded = (
        pd.DataFrame(excluded_list).sort_values('total_amount', ascending=False).reset_index(drop=True)
        if excluded_list else pd.DataFrame(columns=['group', 'n_end', 'n_reg', 'total_rows', 'total_amount', 'reason'])
    )
    coverage_rows_pct = (included_rows / len(df_work) * 100.0) if len(df_work) > 0 else 0.0

    return {
        'by_group': df_by_group,
        'excluded': df_excluded,
        'coverage_rows_pct': coverage_rows_pct,
    }


def cluster_bootstrap_spend_share(
    df: pd.DataFrame,
    sector_col: str,
    target_sector: str,
    amount_col: str,
    cluster_col: str,
    included_sectors: Optional[List[str]] = None,
    baseline_sector: Optional[str] = None,
    B: int = 2000,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Cluster Bootstrap theo cụm (ví dụ: nhà thầu vendor_name) để ước lượng
    tỷ trọng chi tiêu (%) của target_sector trên tổng các khối được xét.
    """
    rng = np.random.default_rng(seed)

    if included_sectors is None:
        if baseline_sector is not None:
            included_sectors = [target_sector, baseline_sector]
        else:
            included_sectors = [s for s in df[sector_col].dropna().unique() if s != 'Unclassified']

    valid_df = df[df[sector_col].isin(included_sectors)].copy()
    if valid_df[cluster_col].isna().any():
        valid_df[cluster_col] = valid_df[cluster_col].fillna('__MISSING_CLUSTER__')
    grouped = valid_df.groupby([cluster_col, sector_col])[amount_col].sum().unstack(fill_value=0.0)
    n_clusters = len(grouped)
    if n_clusters == 0:
        return {
            'share': np.nan,
            'ci_lower': np.nan,
            'ci_upper': np.nan,
            'boot_shares': np.array([], dtype=float),
        }

    for s in included_sectors:
        if s not in grouped.columns:
            grouped[s] = 0.0

    target_arr = grouped[target_sector].values
    total_arr = grouped[included_sectors].values.sum(axis=1)

    tot_target = float(target_arr.sum())
    tot_total = float(total_arr.sum())
    obs_share = float((tot_target / tot_total) * 100.0) if tot_total != 0 else 0.0

    boot_shares = np.empty(B, dtype=float)
    for b in range(B):
        idx = rng.choice(n_clusters, size=n_clusters, replace=True)
        st = target_arr[idx].sum()
        tt = total_arr[idx].sum()
        boot_shares[b] = (st / tt) * 100.0 if tt != 0 else 0.0

    return {
        'share': obs_share,
        'ci_lower': float(np.percentile(boot_shares, 2.5)),
        'ci_upper': float(np.percentile(boot_shares, 97.5)),
        'boot_shares': boot_shares,
    }


def decompose_fund_gap(
    df: pd.DataFrame,
    sector_col: str,
    sector_a: str,
    sector_b: str,
    fund_col: str = 'fund_desc',
    general_label: str = 'General Fund',
    amount_col: str = 'transaction_amount'
) -> pd.DataFrame:
    """
    Phân rã chênh lệch chi tiêu giữa 2 khối theo đẳng thức kế toán:
    gap_total = gap_general + gap_other.
    """
    df_a = df[df[sector_col] == sector_a]
    df_b = df[df[sector_col] == sector_b]

    tot_a = float(df_a[amount_col].sum())
    gen_a = float(df_a[df_a[fund_col] == general_label][amount_col].sum())
    oth_a = tot_a - gen_a

    tot_b = float(df_b[amount_col].sum())
    gen_b = float(df_b[df_b[fund_col] == general_label][amount_col].sum())
    oth_b = tot_b - gen_b

    return pd.DataFrame([
        {
            'Thành phần (Component)': f'Khối A: {sector_a}',
            'Tổng chi (Total)': tot_a,
            'Quỹ chung (General Fund)': gen_a,
            'Quỹ khác (Other Funds)': oth_a,
        },
        {
            'Thành phần (Component)': f'Khối B: {sector_b}',
            'Tổng chi (Total)': tot_b,
            'Quỹ chung (General Fund)': gen_b,
            'Quỹ khác (Other Funds)': oth_b,
        },
        {
            'Thành phần (Component)': 'Chênh lệch (Gap = A − B)',
            'Tổng chi (Total)': tot_a - tot_b,
            'Quỹ chung (General Fund)': gen_a - gen_b,
            'Quỹ khác (Other Funds)': oth_a - oth_b,
        },
    ])


def cluster_bootstrap_fund_gap(
    df: pd.DataFrame,
    sector_col: str,
    sector_a: str,
    sector_b: str,
    cluster_col: str = 'vendor_name',
    fund_col: str = 'fund_desc',
    general_label: str = 'General Fund',
    amount_col: str = 'transaction_amount',
    B: int = 2000,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Cluster Bootstrap theo cụm nhà thầu (vendor_name) cho 3 thành phần của đẳng thức phân rã quỹ.
    """
    rng = np.random.default_rng(seed)

    sub = df[df[sector_col].isin([sector_a, sector_b])].copy()
    if sub[cluster_col].isna().any():
        sub[cluster_col] = sub[cluster_col].fillna('__MISSING_CLUSTER__')
    sub['is_gen'] = sub[fund_col] == general_label

    vendor_stats = (
        sub.groupby([cluster_col, sector_col, 'is_gen'])[amount_col]
        .sum()
        .unstack(level=[1, 2], fill_value=0.0)
    )
    n_vendors = len(vendor_stats)
    if n_vendors == 0:
        def _empty_gap() -> Dict[str, Any]:
            return {
                'estimate': np.nan,
                'ci_lower': np.nan,
                'ci_upper': np.nan,
                'boot': np.array([], dtype=float),
            }

        return {
            'gap_total': _empty_gap(),
            'gap_general': _empty_gap(),
            'gap_other': _empty_gap(),
        }

    def get_col(sec: str, is_g: bool) -> np.ndarray:
        if (sec, is_g) in vendor_stats.columns:
            return vendor_stats[(sec, is_g)].values
        return np.zeros(n_vendors, dtype=float)

    a_gen, a_oth = get_col(sector_a, True), get_col(sector_a, False)
    b_gen, b_oth = get_col(sector_b, True), get_col(sector_b, False)

    diff_gen_obs = float(a_gen.sum() - b_gen.sum())
    diff_oth_obs = float(a_oth.sum() - b_oth.sum())
    diff_tot_obs = diff_gen_obs + diff_oth_obs

    boot_gen = np.empty(B, dtype=float)
    boot_oth = np.empty(B, dtype=float)
    boot_tot = np.empty(B, dtype=float)

    for b in range(B):
        idx = rng.choice(n_vendors, size=n_vendors, replace=True)
        g_val = a_gen[idx].sum() - b_gen[idx].sum()
        o_val = a_oth[idx].sum() - b_oth[idx].sum()
        boot_gen[b] = g_val
        boot_oth[b] = o_val
        boot_tot[b] = g_val + o_val

    return {
        'gap_total': {
            'estimate': diff_tot_obs,
            'ci_lower': float(np.percentile(boot_tot, 2.5)),
            'ci_upper': float(np.percentile(boot_tot, 97.5)),
            'boot': boot_tot,
        },
        'gap_general': {
            'estimate': diff_gen_obs,
            'ci_lower': float(np.percentile(boot_gen, 2.5)),
            'ci_upper': float(np.percentile(boot_gen, 97.5)),
            'boot': boot_gen,
        },
        'gap_other': {
            'estimate': diff_oth_obs,
            'ci_lower': float(np.percentile(boot_oth, 2.5)),
            'ci_upper': float(np.percentile(boot_oth, 97.5)),
            'boot': boot_oth,
        },
    }
