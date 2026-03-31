# Workforce Intelligence Lab

A high-impact Streamlit portfolio demo built to feel less like a class dashboard and more like a mini workforce analytics product.

A Streamlit portfolio project designed to showcase skills aligned with an **Intern Data Analyst** role focused on **HR, payroll, workforce analytics, reporting, and compliance review**.

This project uses a **synthetic workforce and payroll dataset** to demonstrate how live business data could be turned into dashboards, payroll QA checks, exception reporting, and commercial insights for non-technical stakeholders.

---

## Why this project matches the role

This app was built to reflect the job requirements closely, including:

- HR and payroll dashboard creation
- workforce reporting across headcount, turnover, absenteeism, overtime, and labour cost
- payroll reconciliation and quality assurance checks
- anomaly detection and compliance risk surfacing
- commercial storytelling for HR, Payroll, and Finance stakeholders
- modular Python structure with logic separated from the UI

---

## Project structure

```text
streamlit_hr_payroll_demo/
│
├── app.py                  # Streamlit UI and page layout
├── features.py             # Data processing, KPIs, summaries, QA logic
├── generate_dataset.py     # Synthetic dataset generator
├── payroll_records.csv     # Synthetic payroll-level records
├── employees.csv           # Synthetic employee data
├── kpi_reference.csv       # KPI benchmark reference data
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## Key features

### 1. Executive dashboard
- Headcount
- Turnover %
- Absenteeism %
- Overtime %
- Labour cost
- Payroll QA exceptions

### 2. Payroll QA and reconciliation
- Paid hourly rate vs expected hourly rate
- Gross pay variance checks
- Overtime threshold flags
- Allowance anomaly checks
- Exception register for payroll review

### 3. Compliance and risk reporting
- Department-level risk profile
- Medium/high-risk case analysis
- Audit-style payroll issue surfacing

### 4. Commercial insights
- Department labour cost summaries
- Cost per head
- Turnover proxy
- Clear stakeholder-friendly commentary
- Suggested actions based on the results

### 5. Portfolio-ready structure
- Clean modular code
- Synthetic dataset included
- Easy to extend with SQL, Power BI, or Excel exports later

---

## Screenshot 
![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)
![alt text](image-6.png)
---

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## What this demonstrates technically

- **Python** for data handling and workflow logic
- **pandas** for filtering, aggregation, reconciliation, and KPI calculations
- **Plotly** for interactive visualisations
- **Streamlit** for building a polished analytics app
- **Excel-style business logic** for payroll validation and reporting

---

## What this demonstrates from a business perspective

This project is not just about charts. It is designed to show:

- attention to detail in workforce data validation
- ability to spot anomalies and discrepancies
- understanding of payroll and compliance-related reporting
- ability to present findings clearly to non-technical stakeholders
- commercial thinking around workforce costs and risk

---

## Ideas for future improvements

- add SQL-backed data storage instead of CSVs
- add downloadable audit reports in Excel format
- connect to a Power BI style semantic layer
- add role-based dashboard views for HR, Payroll, and Finance
- add forecasting for turnover and labour cost trends

---

