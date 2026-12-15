# Apollo Hospital Appointment Analytics

A Python-based exploratory data analysis (EDA) project and Streamlit dashboard on 75,000 Apollo Hospitals appointments (2022–2024). It studies appointment volume, no-show behaviour, reminder effectiveness, patient segments, financial performance, and doctor utilisation and service quality.

---

## 1. Project Overview

| Item | Detail |
|---|---|
| Domain | Healthcare operations analytics |
| Period covered | 1 Jan 2022 – 31 Dec 2024 |
| Appointments | 75,000 (one row per appointment event) |
| Patients / Doctors | 32,705 unique patients / 320 doctors |
| Geography | 15 Indian cities |
| Tools | Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit |

**Main question:** *Where is Apollo losing appointments and revenue, and what can be done about it?*

---

## 2. Repository Structure

```
apollo_EDA/
├── .venv/                                   # virtual environment (not committed)
├── Data/
│   ├── apollo_appointments_fact.csv         # raw fact table (75,000 x 52)
│   ├── apollo_doctors_dim.csv               # raw doctor dimension (320 x 15)
│   ├── apollo_appointments_cleaned.csv      # cleaned fact table (used by the app)
│   ├── apollo_doctors_cleaned.csv           # cleaned doctor dimension
│   ├── Data Dictionary.docx                 # column definitions
│   └── work.ipynb                           # full step-by-step EDA notebook
├── output/                                  # exported charts and summary tables
│   ├── charts/                              # PNG charts from the notebook
│   └── tables/                              # CSV summary tables
├── pages/
│   ├── 1_Business_Overview.py
│   ├── 2_No_Show_Analysis.py
│   ├── 3_Patient_Demographic_Segmentation.py
│   ├── 4_Financial_Performance.py
│   ├── 5_Doctor_Utilization_Service_Quality.py
│   └── 6_Reminder_Engagement_Effectiveness.py
├── app.py                                   # Streamlit home page (KPIs + data preview)
├── requirements.txt
├── README.md
├── Summary_Report.md
└── Insights_Report.md
```

> The Streamlit pages must sit in a folder named `pages/` next to `app.py`, and the cleaned CSVs in `Data/`. The app reads `Data/apollo_appointments_cleaned.csv`. The notebook lives inside `Data/`, so it reads the CSVs by file name only.

---

## 3. Data

**Fact table – `apollo_appointments_fact.csv`** (75,000 rows, 52 columns): booking details, appointment timing, patient attributes, reminders, outcome, and financial and service-quality fields.

**Dimension table – `apollo_doctors_dim.csv`** (320 rows, 15 columns): specialty, experience, fee, rating, slot duration, insurance and teleconsult flags. It joins to the fact table on `doctor_id` (0 unmatched IDs).

See `Data/Data Dictionary.docx` for every column.

### Business rules applied throughout

1. **No-Show Rate** = No-Show ÷ (Completed + No-Show + Cancelled). **Scheduled** appointments are excluded (they have no outcome yet).
2. **Revenue** metrics use **Completed** appointments only.
3. **Quality metrics** (wait time, consultation duration, satisfaction, doctor utilisation) use **Completed** appointments only; they are null for all other statuses by design.
4. The literal value `None` in `patient_chronic_condition`, `membership_type`, `insurance_provider` and `cancellation_reason` is a **valid category, not a missing value**. Data is loaded with `keep_default_na=False` to preserve it.
5. `no_show = "N/A"` marks Scheduled rows and is never converted to "No".

---

## 4. Analysis Workflow (`work.ipynb`)

1. **Load** both CSVs with `keep_default_na=False`.
2. **Clean and validate**
   - Dates converted to datetime.
   - True blanks converted to NaN (only the 4 quality columns, 19,725 rows each, which are null for non-Completed rows by design).
   - 0 duplicate rows in either table.
   - 0 orphan doctor IDs.
   - Categories and date range checked (2022-01-01 to 2024-12-31).
3. **Save** cleaned CSVs.
4. **Analyse six sections**, each with step-by-step code, tables and charts:

| # | Section | Key questions |
|---|---|---|
| 1 | Business Overview | Monthly/quarterly volume, outcome split, booking-channel mix |
| 2 | No-Show Analysis | By specialty, city, lead time, time of day, weekend, appointment type, channel |
| 3 | Reminder & Engagement | Reminder type, prior no-shows, membership, first-time vs repeat |
| 4 | Patient & Demographic Segmentation | Age, gender, chronic condition, visit reason, age by specialty |
| 5 | Financial Performance | Revenue lost to no-shows, revenue by specialty/type, city and payment mix, insurance impact |
| 6 | Doctor Utilisation & Service Quality | Utilisation, wait time, duration vs satisfaction, experience vs fee |

---

## 5. Streamlit Dashboard

Each of the six sections has its own page with a **Year** filter in the sidebar, KPI cards, interactive Plotly charts, and expandable data tables.

### Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

### `requirements.txt`

```
pandas
numpy
matplotlib
seaborn
plotly
streamlit
jupyter
```

To rerun the notebook: open `Data/work.ipynb` and run all cells (the raw CSVs are in the same folder). Run `streamlit run app.py` from the project root, not from inside `Data/`.

---

## 6. Headline Results

| Metric | Value |
|---|---|
| Overall no-show rate | **15.9%** (cancellation rate 8.0%) |
| Completed appointments | 55,275 (73.7% of all rows) |
| Revenue realised (Completed) | **₹7.39 crore** (₹73.9 M) |
| Estimated revenue lost to no-shows | **≈ ₹1.55 crore** (₹15.5 M at average realised revenue; ₹19.7 M at list fee) |
| No reminder vs full reminder bundle | **30.2% vs 11.4%** no-show rate |
| Highest-risk groups | Home Visit (26.2%), Psychiatry (24.5%), Video Consult (21.1%), Dermatology (21.3%) |

Full detail is in `Summary_Report.md` and `Insights_Report.md`.

---

## 7. Known Limitations

- **December 2024 is entirely "Scheduled"** (2,348 rows), so 2024 revenue and completed counts are understated. Do not read the 2024 revenue dip as a decline.
- **First-time patients never have a Completed outcome** in this data (0 of 9,182 rows). Their 66.8% no-show rate is therefore not comparable with repeat patients and should be treated as a data-generation artefact until validated.
- `revenue_realized` equals `patient_out_of_pocket`; the insurer-paid share (₹12.4 M) is not counted as revenue in this dataset.
- Wait time, consultation duration, satisfaction and utilisation are almost uniform across segments, so they have little explanatory power.
- The analysis is descriptive. Differences shown are associations, not proven causes.

---

## 8. Author

Prepared as a Python EDA project on Apollo Hospitals appointment data.
