from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from features import (
    anomaly_radar,
    apply_filters,
    benchmark_summary,
    business_summary,
    calculate_kpis,
    department_summary,
    exception_table,
    export_exception_csv,
    generate_commentary,
    get_top_alerts,
    load_data,
    monthly_summary,
    qa_summary,
    risk_summary,
)

st.set_page_config(page_title='Workforce Intelligence Lab', page_icon='✨', layout='wide')


@st.cache_data
def get_data():
    return load_data()


payroll_df, employees_df, kpi_df = get_data()

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(51,102,255,0.12), transparent 28%),
            radial-gradient(circle at top right, rgba(0,224,193,0.10), transparent 24%),
            linear-gradient(180deg, #0b1020 0%, #11182b 35%, #151d33 100%);
    }
    .block-container {
        padding-top: 1.2rem;
    }
    .hero {
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 28px;
        padding: 1.8rem 1.8rem 1.4rem 1.8rem;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, rgba(28,37,65,0.92), rgba(17,24,39,0.75));
        box-shadow: 0 18px 50px rgba(0,0,0,0.28);
    }
    .hero:before {
        content: '';
        position: absolute;
        width: 240px;
        height: 240px;
        top: -80px;
        right: -60px;
        background: radial-gradient(circle, rgba(0,224,193,0.25), transparent 65%);
        border-radius: 50%;
    }
    .eyebrow {
        color: #7dd3fc;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .hero-title {
        font-size: 2.35rem;
        font-weight: 800;
        color: #f8fafc;
        margin: 0.25rem 0 0.55rem 0;
        line-height: 1.05;
    }
    .hero-sub {
        color: #cbd5e1;
        font-size: 1rem;
        max-width: 780px;
        line-height: 1.55;
    }
    .pill {
        display: inline-block;
        padding: 0.32rem 0.7rem;
        margin: 0.4rem 0.35rem 0 0;
        border-radius: 999px;
        color: #e2e8f0;
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.07);
        font-size: 0.84rem;
    }
    .glass {
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 22px;
        padding: 1rem 1rem 0.9rem 1rem;
        background: rgba(255,255,255,0.04);
        backdrop-filter: blur(10px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.16);
        height: 100%;
    }
    .glass h4 {
        margin-top: 0;
        color: #f8fafc;
    }
    .callout {
        border-left: 4px solid #22d3ee;
        background: rgba(34,211,238,0.08);
        padding: 0.9rem 1rem;
        border-radius: 14px;
        color: #e2e8f0;
        margin-top: 0.8rem;
    }
    .signal-good {color: #86efac; font-weight: 700;}
    .signal-watch {color: #fcd34d; font-weight: 700;}
    .signal-critical {color: #fca5a5; font-weight: 700;}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header('Control panel')
    min_period, max_period = payroll_df['pay_period'].min(), payroll_df['pay_period'].max()
    period_range = st.date_input(
        'Pay period range',
        value=(min_period.date(), max_period.date()),
        min_value=min_period.date(),
        max_value=max_period.date(),
    )
    departments = st.multiselect('Department', sorted(payroll_df['department'].unique()), default=sorted(payroll_df['department'].unique()))
    employment_types = st.multiselect('Employment type', sorted(payroll_df['employment_type'].unique()), default=sorted(payroll_df['employment_type'].unique()))
    risks = st.multiselect('Compliance risk', sorted(payroll_df['compliance_risk'].unique()), default=sorted(payroll_df['compliance_risk'].unique()))
    show_only_exceptions = st.toggle('Exceptions only', value=False)
    st.markdown('---')
    st.caption('Synthetic data. Real-world style analytics, controls, and stakeholder storytelling.')

if isinstance(period_range, tuple) and len(period_range) == 2:
    start_date, end_date = pd.to_datetime(period_range[0]), pd.to_datetime(period_range[1])
else:
    start_date, end_date = min_period, max_period

filtered = apply_filters(
    payroll_df=payroll_df,
    start_date=start_date,
    end_date=end_date,
    departments=departments,
    employment_types=employment_types,
    risks=risks,
    show_only_exceptions=show_only_exceptions,
)

if filtered.empty:
    st.warning('No records match the selected filters.')
    st.stop()

kpis = calculate_kpis(filtered)
business = business_summary(filtered)
monthly = monthly_summary(filtered)
dept = department_summary(filtered)
benchmarks = benchmark_summary(filtered, kpi_df)
alerts = get_top_alerts(filtered)
commentary = generate_commentary(business)
radar = anomaly_radar(filtered)

hero_left, hero_right = st.columns([1.6, 1])
with hero_left:
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">Portfolio Demo • Workforce Intelligence Lab</div>
            <div class="hero-title">A  HR and payroll analytics demo</div>
            <div class="hero-sub">
                Built to mirror the internship brief: dashboards, payroll QA, compliance review, anomaly detection,
                workforce cost analysis, and commercially clear communication for HR, Payroll, and Finance teams.
            </div>
            <div style="margin-top:0.4rem;">
                <span class="pill">Dashboarding</span>
                <span class="pill">Payroll validation</span>
                <span class="pill">Risk detection</span>
                <span class="pill">Leadership briefing</span>
                <span class="pill">Python + pandas + Plotly + Streamlit</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hero_right:
    g1, g2 = st.columns(2)
    with g1:
        fig = go.Figure(go.Indicator(
            mode='gauge+number',
            value=kpis.data_health_score,
            title={'text': 'Data Health'},
            gauge={'axis': {'range': [0, 100]}, 'bar': {'thickness': 0.28}, 'steps': [
                {'range': [0, 50], 'color': 'rgba(248,113,113,0.35)'},
                {'range': [50, 75], 'color': 'rgba(251,191,36,0.35)'},
                {'range': [75, 100], 'color': 'rgba(74,222,128,0.35)'}
            ]}
        ))
        fig.update_layout(height=230, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor='rgba(0,0,0,0)', font={'color': 'white'})
        st.plotly_chart(fig, use_container_width=True)
    with g2:
        fig = go.Figure(go.Indicator(
            mode='gauge+number',
            value=kpis.risk_pulse,
            title={'text': 'Risk Pulse'},
            gauge={'axis': {'range': [0, 100]}, 'bar': {'thickness': 0.28}, 'steps': [
                {'range': [0, 35], 'color': 'rgba(74,222,128,0.35)'},
                {'range': [35, 65], 'color': 'rgba(251,191,36,0.35)'},
                {'range': [65, 100], 'color': 'rgba(248,113,113,0.35)'}
            ]}
        ))
        fig.update_layout(height=230, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor='rgba(0,0,0,0)', font={'color': 'white'})
        st.plotly_chart(fig, use_container_width=True)

m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric('Headcount', f'{kpis.headcount:,}')
m2.metric('Turnover %', f'{kpis.turnover_pct}%')
m3.metric('Absenteeism %', f'{kpis.absenteeism_pct}%')
m4.metric('Overtime %', f'{kpis.overtime_pct}%')
m5.metric('Labour Cost', f'${kpis.labour_cost:,.0f}')
m6.metric('QA Exceptions', f'{kpis.qa_exceptions:,}')

c1, c2, c3 = st.columns([1.1, 1.1, 1])
with c1:
    st.markdown(f"<div class='glass'><h4>Leadership snapshot</h4><p>{commentary['summary']}</p></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='glass'><h4>What I would do next</h4><p>{commentary['actions']}</p></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='glass'><h4>Founder-style briefing</h4><p>{commentary['board_note']}</p></div>", unsafe_allow_html=True)

command_tab, qa_tab, risk_tab, story_tab, proof_tab = st.tabs([
    'Command Center',
    'Payroll QA Engine',
    'Risk Theater',
    'Executive Storytelling',
    'Proof of Fit',
])

with command_tab:
    x1, x2 = st.columns([1.2, 1])
    with x1:
        fig = px.area(monthly, x='month', y='labour_cost', markers=True, title='Labour cost trend with monthly momentum')
        fig.update_layout(height=380, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
    with x2:
        fig = px.bar(monthly, x='month', y=['overtime_hours', 'absence_hours', 'exceptions'], barmode='group', title='Operational pressure by month')
        fig.update_layout(height=380, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    x3, x4 = st.columns(2)
    with x3:
        fig = px.treemap(dept, path=['department'], values='labour_cost', color='avg_risk_score', title='Cost concentration by department')
        fig.update_layout(height=430, margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig, use_container_width=True)
    with x4:
        fig = px.scatter(
            dept,
            x='avg_absence', y='avg_overtime', size='headcount', color='avg_risk_score',
            hover_name='department', text='department', title='Department pressure map'
        )
        fig.update_traces(textposition='top center')
        fig.update_layout(height=430, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

with qa_tab:
    qa_df = qa_summary(filtered)
    exceptions = exception_table(filtered)
    q1, q2 = st.columns([0.9, 1.7])
    with q1:
        st.subheader('Control checks')
        st.dataframe(qa_df, use_container_width=True, hide_index=True)
        st.download_button(
            'Download exception register',
            data=export_exception_csv(filtered),
            file_name='payroll_exception_register.csv',
            mime='text/csv',
            use_container_width=True,
        )
    with q2:
        st.subheader('Highest-priority payroll exceptions')
        st.dataframe(
            exceptions,
            use_container_width=True,
            hide_index=True,
            column_config={
                'gross_pay': st.column_config.NumberColumn(format='$%.2f'),
                'expected_gross_pay': st.column_config.NumberColumn(format='$%.2f'),
                'gross_pay_gap': st.column_config.NumberColumn(format='$%.2f'),
                'paid_hourly_rate': st.column_config.NumberColumn(format='$%.2f'),
                'expected_hourly_rate': st.column_config.NumberColumn(format='$%.2f'),
                'risk_score': st.column_config.ProgressColumn('Risk score', min_value=0, max_value=100),
            },
        )
    st.markdown("<div class='callout'><strong>Why is this different:</strong> the app does not stop at KPIs. It reconciles expected vs paid values, ranks exception severity, and produces a review-ready register.</div>", unsafe_allow_html=True)

with risk_tab:
    risk_df = risk_summary(filtered)
    r1, r2 = st.columns(2)
    with r1:
        fig = px.bar(risk_df, x='department', y='size', color='compliance_risk', title='Risk profile by department', barmode='stack')
        fig.update_layout(height=380, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
    with r2:
        fig = px.scatter(
            radar,
            x='worked_hours', y='gross_pay_gap', size='risk_score', color='severity_bucket',
            hover_name='label', title='Anomaly radar: where effort, pay variance, and risk collide'
        )
        fig.update_layout(height=380, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader('Top alerts')
    st.dataframe(
        alerts,
        use_container_width=True,
        hide_index=True,
        column_config={
            'risk_score': st.column_config.ProgressColumn('Risk score', min_value=0, max_value=100),
            'gross_pay_gap': st.column_config.NumberColumn(format='$%.2f'),
        },
    )

with story_tab:
    s1, s2 = st.columns([1.2, 1])
    with s1:
        st.subheader('Department business table')
        st.dataframe(
            business,
            use_container_width=True,
            hide_index=True,
            column_config={
                'labour_cost': st.column_config.NumberColumn(format='$%.2f'),
                'avg_labour_cost': st.column_config.NumberColumn(format='$%.2f'),
                'cost_per_head': st.column_config.NumberColumn(format='$%.2f'),
                'efficiency_signal': st.column_config.NumberColumn(format='$%.2f'),
            },
        )
    with s2:
        fig = px.bar(business, x='department', y='cost_per_head', color='qa_exceptions', title='Cost per head vs exception pressure')
        fig.update_layout(height=370, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f"""
        <div class='glass'>
            <h4>Tomorrow morning leadership note</h4>
            <p>{commentary['board_note']}</p>
            <p><strong>Why this matters:</strong> this translates data into action, which is what makes an analytics intern useful in a real commercial setting.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with proof_tab:
    p1, p2 = st.columns([1.1, 1])
    with p1:
        st.subheader('Role-to-project mapping')
        role_map = pd.DataFrame({
            'Job requirement': [
                'Build HR and payroll dashboards',
                'Reconcile HRIS and payroll data',
                'Perform payroll QA checks',
                'Identify anomalies and compliance risks',
                'Translate analysis for non-technical stakeholders',
                'Use Excel/Power BI/SQL style reporting logic',
            ],
            'Shown in this project': [
                'Interactive KPI cards, trend charts, treemap, pressure map',
                'Expected vs paid rate and gross pay validation',
                'Rule-based checks for overtime, allowances, and variance',
                'Risk pulse, anomaly radar, top alerts register',
                'Leadership snapshot, action recommendations, board note',
                'Structured calculations, tabular outputs, export-ready exception register',
            ]
        })
        st.dataframe(role_map, use_container_width=True, hide_index=True)
    with p2:
        st.subheader('Benchmark view')
        st.dataframe(benchmarks, use_container_width=True, hide_index=True)
        st.markdown(
            "<div class='callout'><strong>Again why different?:</strong> this is more than a dashboard. It behaves like a mini workforce analytics product, with controls, severity ranking, exports, and executive interpretation.</div>",
            unsafe_allow_html=True,
        )
