from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import pandas as pd


DATA_PATH = 'payroll_records.csv'
EMP_PATH = 'employees.csv'
KPI_PATH = 'kpi_reference.csv'


@dataclass
class KPIBundle:
    headcount: int
    turnover_count: int
    turnover_pct: float
    absenteeism_pct: float
    overtime_pct: float
    labour_cost: float
    qa_exceptions: int
    risk_pulse: int
    data_health_score: int


def load_data(
    payroll_path: str = DATA_PATH,
    employee_path: str = EMP_PATH,
    kpi_path: str = KPI_PATH,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    payroll = pd.read_csv(payroll_path, parse_dates=['pay_period', 'hire_date'])
    employees = pd.read_csv(employee_path, parse_dates=['hire_date'])
    kpis = pd.read_csv(kpi_path)

    payroll['anomaly_flags'] = payroll['anomaly_flags'].fillna('None')
    payroll['month'] = payroll['pay_period'].dt.strftime('%Y-%m')
    payroll['gross_pay_gap'] = payroll['gross_pay'] - payroll['expected_gross_pay']
    payroll['rate_mismatch'] = payroll['paid_hourly_rate'] < payroll['expected_hourly_rate']
    payroll['high_overtime'] = payroll['overtime_hours'] > 20
    payroll['high_allowance'] = payroll['allowances'] > 200
    payroll['gross_variance_flag'] = payroll['gross_pay_gap'].abs() > 50
    payroll['exception_count'] = (
        payroll[['rate_mismatch', 'high_overtime', 'high_allowance', 'gross_variance_flag']]
        .sum(axis=1)
        .astype(int)
    )
    payroll['risk_score'] = (
        payroll['compliance_risk'].map({'Low': 25, 'Medium': 60, 'High': 100}).fillna(0)
        + payroll['exception_count'] * 15
    ).clip(0, 100)
    return payroll, employees, kpis


def apply_filters(
    payroll_df: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
    departments: list[str],
    employment_types: list[str],
    risks: list[str],
    show_only_exceptions: bool = False,
) -> pd.DataFrame:
    filtered = payroll_df[
        (payroll_df['pay_period'] >= pd.to_datetime(start_date))
        & (payroll_df['pay_period'] <= pd.to_datetime(end_date))
        & (payroll_df['department'].isin(departments))
        & (payroll_df['employment_type'].isin(employment_types))
        & (payroll_df['compliance_risk'].isin(risks))
    ].copy()

    if show_only_exceptions:
        filtered = filtered[filtered['anomaly_flags'] != 'None']

    return filtered


def calculate_kpis(filtered: pd.DataFrame) -> KPIBundle:
    headcount = filtered['employee_id'].nunique()
    turnover_count = int((filtered['terminated_next_month'] == 'Yes').sum())
    turnover_pct = round((turnover_count / headcount) * 100, 2) if headcount else 0.0

    scheduled_hours = filtered['scheduled_hours'].sum()
    worked_hours = filtered['worked_hours'].sum()

    absenteeism_pct = round((filtered['absence_hours'].sum() / scheduled_hours) * 100, 2) if scheduled_hours else 0.0
    overtime_pct = round((filtered['overtime_hours'].sum() / worked_hours) * 100, 2) if worked_hours else 0.0
    labour_cost = float(filtered['gross_pay'].sum())
    qa_exceptions = int((filtered['anomaly_flags'] != 'None').sum())

    risk_pulse = int(round(filtered['risk_score'].mean())) if not filtered.empty else 0
    data_health_score = max(0, 100 - min(qa_exceptions * 2, 70) - max(risk_pulse - 35, 0) // 2)

    return KPIBundle(
        headcount=headcount,
        turnover_count=turnover_count,
        turnover_pct=turnover_pct,
        absenteeism_pct=absenteeism_pct,
        overtime_pct=overtime_pct,
        labour_cost=labour_cost,
        qa_exceptions=qa_exceptions,
        risk_pulse=risk_pulse,
        data_health_score=int(data_health_score),
    )


def monthly_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    summary = filtered.groupby('month', as_index=False).agg(
        labour_cost=('gross_pay', 'sum'),
        headcount=('employee_id', 'nunique'),
        overtime_hours=('overtime_hours', 'sum'),
        absence_hours=('absence_hours', 'sum'),
        exceptions=('anomaly_flags', lambda s: (s != 'None').sum()),
        avg_risk_score=('risk_score', 'mean'),
    )
    summary['cost_per_head'] = (summary['labour_cost'] / summary['headcount']).round(2)
    return summary


def department_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    dept = filtered.groupby('department', as_index=False).agg(
        headcount=('employee_id', 'nunique'),
        labour_cost=('gross_pay', 'sum'),
        avg_overtime=('overtime_hours', 'mean'),
        avg_absence=('absence_hours', 'mean'),
        exceptions=('anomaly_flags', lambda s: (s != 'None').sum()),
        avg_risk_score=('risk_score', 'mean'),
    )
    dept['cost_per_head'] = (dept['labour_cost'] / dept['headcount']).round(2)
    dept['exception_rate'] = (dept['exceptions'] / dept['headcount']).round(2)
    return dept.sort_values('labour_cost', ascending=False)


def qa_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        'check': [
            'Rows with anomaly flags',
            'Paid rate lower than expected',
            'Overtime above 20 hours',
            'Allowance above $200',
            'Gross pay mismatch over $50',
        ],
        'count': [
            int((filtered['anomaly_flags'] != 'None').sum()),
            int(filtered['rate_mismatch'].sum()),
            int(filtered['high_overtime'].sum()),
            int(filtered['high_allowance'].sum()),
            int(filtered['gross_variance_flag'].sum()),
        ],
    })


def exception_table(filtered: pd.DataFrame) -> pd.DataFrame:
    cols = [
        'pay_period', 'employee_id', 'employee_name', 'department', 'award_code',
        'paid_hourly_rate', 'expected_hourly_rate', 'overtime_hours', 'allowances',
        'gross_pay', 'expected_gross_pay', 'gross_pay_gap', 'anomaly_flags',
        'compliance_risk', 'risk_score', 'location'
    ]
    exceptions = filtered[filtered['anomaly_flags'] != 'None'][cols].copy()
    return exceptions.sort_values(['risk_score', 'pay_period'], ascending=[False, False])


def risk_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    return filtered.groupby(['department', 'compliance_risk'], as_index=False).size()


def business_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    business = filtered.groupby('department', as_index=False).agg(
        headcount=('employee_id', 'nunique'),
        labour_cost=('gross_pay', 'sum'),
        avg_labour_cost=('gross_pay', 'mean'),
        turnover_cases=('terminated_next_month', lambda s: (s == 'Yes').sum()),
        qa_exceptions=('anomaly_flags', lambda s: (s != 'None').sum()),
        avg_risk_score=('risk_score', 'mean'),
        overtime_hours=('overtime_hours', 'sum'),
        absence_hours=('absence_hours', 'sum'),
    )
    business['turnover_rate_proxy'] = (business['turnover_cases'] / business['headcount'] * 100).round(2)
    business['cost_per_head'] = (business['labour_cost'] / business['headcount']).round(2)
    business['efficiency_signal'] = (
        business['labour_cost'] / (business['headcount'] + business['qa_exceptions'] + 1)
    ).round(2)
    return business.sort_values('labour_cost', ascending=False)


def benchmark_summary(filtered: pd.DataFrame, kpi_df: pd.DataFrame) -> pd.DataFrame:
    kpis = calculate_kpis(filtered)
    current = pd.DataFrame({
        'metric': ['Headcount', 'Turnover %', 'Absenteeism %', 'Overtime %', 'Labour Cost', 'Payroll QA Exceptions'],
        'current_value': [
            kpis.headcount,
            kpis.turnover_pct,
            kpis.absenteeism_pct,
            kpis.overtime_pct,
            round(kpis.labour_cost, 2),
            kpis.qa_exceptions,
        ],
    })
    benchmark = current.merge(kpi_df, on='metric', how='left')
    benchmark['signal'] = benchmark.apply(_benchmark_signal, axis=1)
    return benchmark


def anomaly_radar(filtered: pd.DataFrame) -> pd.DataFrame:
    radar = filtered.copy()
    radar['severity_bucket'] = pd.cut(
        radar['risk_score'],
        bins=[-1, 35, 65, 100],
        labels=['Stable', 'Watch', 'Critical'],
    )
    radar['label'] = radar['employee_name'] + ' | ' + radar['department']
    return radar[[
        'label', 'department', 'worked_hours', 'overtime_hours', 'gross_pay_gap',
        'risk_score', 'severity_bucket', 'compliance_risk', 'anomaly_flags', 'location'
    ]]


def generate_commentary(business: pd.DataFrame) -> Dict[str, str]:
    if business.empty:
        return {'summary': 'No commentary available for the selected filters.'}

    top_cost = business.sort_values('labour_cost', ascending=False).iloc[0]
    top_risk = business.sort_values('qa_exceptions', ascending=False).iloc[0]
    top_turnover = business.sort_values('turnover_rate_proxy', ascending=False).iloc[0]

    summary = (
        f"{top_cost['department']} carries the largest labour cost at ${top_cost['labour_cost']:,.0f}. "
        f"{top_risk['department']} has the highest concentration of payroll QA exceptions with {int(top_risk['qa_exceptions'])} flagged rows, "
        f"while {top_turnover['department']} shows the highest turnover proxy at {top_turnover['turnover_rate_proxy']}%."
    )

    actions = (
        'Leadership focus should be on validating award-linked rates, reviewing overtime scheduling patterns, '
        'and running targeted payroll checks in the highest-risk departments before the next cycle.'
    )

    board_note = (
        f"Tomorrow morning I would brief leadership that workforce cost is concentrated in {top_cost['department']}, "
        f"control risk is most visible in {top_risk['department']}, and retention pressure appears strongest in {top_turnover['department']}."
    )

    return {'summary': summary, 'actions': actions, 'board_note': board_note}


def get_top_alerts(filtered: pd.DataFrame) -> pd.DataFrame:
    alerts = exception_table(filtered).head(5).copy()
    if alerts.empty:
        return alerts
    alerts['alert'] = alerts.apply(
        lambda row: f"{row['employee_name']} | {row['department']} | {row['anomaly_flags']}", axis=1
    )
    return alerts[['pay_period', 'alert', 'compliance_risk', 'risk_score', 'gross_pay_gap']]


def export_exception_csv(filtered: pd.DataFrame) -> bytes:
    return exception_table(filtered).to_csv(index=False).encode('utf-8')


def _benchmark_signal(row: pd.Series) -> str:
    metric = row['metric']
    value = row['current_value']

    if metric == 'Turnover %':
        return 'Healthy' if value <= 12 else 'Watch'
    if metric == 'Absenteeism %':
        return 'Healthy' if value <= 4 else 'Watch'
    if metric == 'Overtime %':
        return 'Healthy' if value <= 8 else 'Watch'
    if metric == 'Payroll QA Exceptions':
        return 'Healthy' if value <= 15 else 'Watch'
    return 'Reference'
