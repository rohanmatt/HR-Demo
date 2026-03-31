import random
from datetime import date
import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

n_employees = 180
months = pd.date_range('2025-04-01', '2026-03-01', freq='MS')

depts = ['Operations', 'Retail', 'Customer Support', 'Logistics', 'Finance', 'HR', 'Sales']
locations = ['Melbourne CBD', 'Southbank', 'Docklands', 'Richmond']
employment_types = ['Full-time', 'Part-time', 'Casual']
awards = ['Clerks Award', 'Retail Award', 'Hospitality Award', 'MA000021']

base_rate_ranges = {
    'Clerks Award': (29, 41),
    'Retail Award': (27, 36),
    'Hospitality Award': (28, 38),
    'MA000021': (30, 44),
}

overtime_multipliers = {'Full-time': 1.5, 'Part-time': 1.5, 'Casual': 1.75}
allowance_prob = {'Operations': 0.35, 'Retail': 0.18, 'Customer Support': 0.08, 'Logistics': 0.42,
                  'Finance': 0.06, 'HR': 0.05, 'Sales': 0.12}
absent_prob = {'Operations': 0.11, 'Retail': 0.08, 'Customer Support': 0.12, 'Logistics': 0.09,
               'Finance': 0.05, 'HR': 0.04, 'Sales': 0.07}
turnover_month_prob = {m.strftime('%Y-%m'): 0.02 + (0.015 if m.month in [6, 12, 1] else 0) for m in months}

employees = []
for i in range(1, n_employees + 1):
    dept = random.choice(depts)
    award = random.choices(awards, weights=[0.32, 0.24, 0.14, 0.30], k=1)[0]
    emp_type = random.choices(employment_types, weights=[0.58, 0.24, 0.18], k=1)[0]
    min_rate, max_rate = base_rate_ranges[award]
    base_rate = round(random.uniform(min_rate, max_rate), 2)
    hire_month = random.choice(pd.date_range('2022-01-01', '2025-12-01', freq='MS'))
    employees.append({
        'employee_id': f'E{i:04d}',
        'employee_name': f'Employee {i:03d}',
        'department': dept,
        'location': random.choice(locations),
        'employment_type': emp_type,
        'award_code': award,
        'base_hourly_rate': base_rate,
        'hire_date': hire_month.date(),
    })

employees_df = pd.DataFrame(employees)

records = []
terminated = set()
for _, emp in employees_df.iterrows():
    active = True
    termination_month = None
    for month in months:
        if month.date() < emp['hire_date']:
            continue
        if termination_month and month >= termination_month:
            continue
        month_key = month.strftime('%Y-%m')
        if active and random.random() < turnover_month_prob[month_key] and month > pd.Timestamp(emp['hire_date']) + pd.DateOffset(months=3):
            termination_month = month + pd.DateOffset(months=1)
            terminated.add(emp['employee_id'])

        if emp['employment_type'] == 'Full-time':
            scheduled_hours = random.randint(148, 168)
        elif emp['employment_type'] == 'Part-time':
            scheduled_hours = random.randint(72, 124)
        else:
            scheduled_hours = random.randint(48, 108)

        absence_hours = 0
        if random.random() < absent_prob[emp['department']]:
            absence_hours = random.choice([4, 7.6, 8, 12, 16])

        overtime_hours = max(0, round(np.random.normal(7 if emp['department'] in ['Operations', 'Logistics'] else 3.5, 3), 1))
        if random.random() < 0.18:
            overtime_hours = 0

        worked_hours = max(0, scheduled_hours - absence_hours)
        allowance = round(random.uniform(18, 120), 2) if random.random() < allowance_prob[emp['department']] else 0.0
        bonus = round(random.uniform(80, 500), 2) if emp['department'] == 'Sales' and random.random() < 0.15 else 0.0

        overtime_multiplier = overtime_multipliers[emp['employment_type']]
        expected_rate = emp['base_hourly_rate']
        paid_rate = expected_rate

        # Inject data issues/anomalies for QA demonstration
        anomaly_flags = []
        if random.random() < 0.035:
            paid_rate = round(expected_rate * random.uniform(0.84, 0.95), 2)
            anomaly_flags.append('Underpayment risk')
        if random.random() < 0.02:
            overtime_hours = round(overtime_hours + random.uniform(10, 22), 1)
            anomaly_flags.append('Excessive overtime')
        if random.random() < 0.025:
            allowance = round(allowance + random.uniform(140, 320), 2)
            anomaly_flags.append('Allowance anomaly')
        if random.random() < 0.018:
            worked_hours = worked_hours + random.randint(8, 18)
            anomaly_flags.append('Timesheet mismatch')

        gross_pay = round((worked_hours * paid_rate) + (overtime_hours * paid_rate * overtime_multiplier) + allowance + bonus, 2)
        expected_gross_pay = round((max(0, scheduled_hours - absence_hours) * expected_rate) +
                                   (overtime_hours * expected_rate * overtime_multiplier) + allowance + bonus, 2)
        pay_variance = round(gross_pay - expected_gross_pay, 2)

        compliance_risk = 'High' if any(flag in anomaly_flags for flag in ['Underpayment risk', 'Timesheet mismatch']) else \
                          'Medium' if 'Excessive overtime' in anomaly_flags or 'Allowance anomaly' in anomaly_flags else 'Low'

        record = {
            'pay_period': month.date(),
            'employee_id': emp['employee_id'],
            'employee_name': emp['employee_name'],
            'department': emp['department'],
            'location': emp['location'],
            'employment_type': emp['employment_type'],
            'award_code': emp['award_code'],
            'hire_date': emp['hire_date'],
            'scheduled_hours': scheduled_hours,
            'absence_hours': round(absence_hours, 1),
            'worked_hours': round(worked_hours, 1),
            'overtime_hours': round(overtime_hours, 1),
            'expected_hourly_rate': round(expected_rate, 2),
            'paid_hourly_rate': round(paid_rate, 2),
            'allowances': round(allowance, 2),
            'bonus': round(bonus, 2),
            'gross_pay': gross_pay,
            'expected_gross_pay': expected_gross_pay,
            'pay_variance': pay_variance,
            'anomaly_flags': ', '.join(anomaly_flags) if anomaly_flags else 'None',
            'compliance_risk': compliance_risk,
            'terminated_next_month': 'Yes' if termination_month and month + pd.DateOffset(months=1) == termination_month else 'No',
        }
        records.append(record)

payroll_df = pd.DataFrame(records)

# A small reference table for dashboard explanations and data model showcase
kpi_reference = pd.DataFrame([
    ['Headcount', 'Unique active employees in selected pay periods'],
    ['Turnover %', 'Employees marked terminated next month divided by active headcount'],
    ['Absenteeism %', 'Absence hours divided by scheduled hours'],
    ['Overtime %', 'Overtime hours divided by worked hours'],
    ['Labour Cost', 'Total gross pay across selected employees and periods'],
    ['Payroll QA Exceptions', 'Rows with anomaly flags other than None'],
], columns=['metric', 'definition'])

employees_df.to_csv('/mnt/data/streamlit_hr_payroll_demo/employees.csv', index=False)
payroll_df.to_csv('/mnt/data/streamlit_hr_payroll_demo/payroll_records.csv', index=False)
kpi_reference.to_csv('/mnt/data/streamlit_hr_payroll_demo/kpi_reference.csv', index=False)

print('Generated files: employees.csv, payroll_records.csv, kpi_reference.csv')
print(payroll_df.head())
