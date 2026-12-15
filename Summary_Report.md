# Apollo Hospital Appointment Analytics – Summary Report

**Scope:** 75,000 appointments · 32,705 patients · 320 doctors · 15 cities · Jan 2022 – Dec 2024

---

## 1. Objective

To understand how appointments flow through Apollo's network, where they are lost (no-shows and cancellations), what that costs, and how reminders, patient segments, pricing and doctor operations affect outcomes.

## 2. Data and Method

- **Sources:** `apollo_appointments_fact.csv` (52 columns) joined to `apollo_doctors_dim.csv` (15 columns) on `doctor_id`.
- **Cleaning:** dates converted to datetime; true blanks identified (only the four service-quality columns, null for non-Completed rows by design); 0 duplicates; 0 unmatched doctor IDs. `None` was kept as a valid category in chronic condition, membership type, insurance provider and cancellation reason.
- **Metric rules:** No-Show Rate = No-Show ÷ (Completed + No-Show + Cancelled), excluding Scheduled. Revenue and quality metrics use Completed appointments only.
- **Tools:** pandas, Matplotlib/Seaborn (notebook), Plotly + Streamlit (six-page dashboard).

## 3. Key Metrics

| Metric | Value |
|---|---|
| Total appointments | 75,000 |
| Completed | 55,275 (73.7%) |
| No-Show | 11,584 (15.4% of all; **15.9% rate**) |
| Cancelled | 5,793 (7.7% of all; 8.0% rate) |
| Scheduled (Dec 2024) | 2,348 (3.1%) |
| Revenue realised | ₹73.89 M |
| Average revenue per Completed visit | ₹1,337 |
| Estimated revenue lost to no-shows | ≈ ₹15.5 M (list-fee value ₹19.7 M) |
| Average doctor utilisation | 76.6% |
| Average wait time | 11.6 min (median 8) |
| Average consultation | 18.4 min |
| Average satisfaction | 4.07 / 5 |

## 4. Findings by Section

### 4.1 Business Overview
- Volume is **stable at ~25,000 appointments a year** (24,868 in 2022; 25,054 in 2023; 25,078 in 2024).
- Clear **seasonality**: January and Q4 are peaks (~2,400 per month in January; Q4 ≈ 6,800–7,000); June–August is the trough (~1,800–1,900 per month).
- **Booking channels:** Apollo App 45.4%, Website 24.7%, Call Centre 14.9%, Walk-In 10.0%, Partner App 4.9%.
- **Mode:** In-Clinic 65.5%, Video Consult 21.1%, Home Visit 13.4%.

### 4.2 No-Show Analysis
- **Specialty:** highest Psychiatry 24.5%, Dermatology 21.3%, ENT 19.0%; lowest Neurology 10.7%, Paediatrics 12.2%.
- **City:** narrow range, Lucknow 17.2% to Pune 13.3%.
- **Lead time:** Same-day 15.8%, 1–7 days 15.2%, 8–14 days 18.8%, 15–30 days 20.0%.
- **Time and day:** Morning 13.7% vs Afternoon 17.8% and Evening 18.4%; Weekday 14.8% vs Weekend 18.7%.
- **Appointment type:** Home Visit 26.2%, Video Consult 21.1%, In-Clinic 12.2%.
- **Channel:** Walk-In 20.9%, Partner App 18.1%, Website 17.2%, Call Centre 15.2%, Apollo App 14.2%.

### 4.3 Reminder and Engagement
- **Reminders work:** No Reminder 30.2% → SMS only 16.3% → SMS+WhatsApp 13.5% → SMS+WhatsApp+Call 11.4%.
- **Prior no-shows predict future no-shows:** 0 prior 15.2%, 1 prior 20.3%, 2 prior 26.7%, 3+ prior 32.7%.
- **Members** no-show less (12.7% vs 16.9% for non-members).
- **First-time patients** show 66.8% vs repeat patients 8.6% (see caveat in Section 6).

### 4.4 Patient and Demographic Segmentation
- **Age:** highest in Adults 31–45 (18.1%) and Young Adults (17.9%); lowest in Children (13.5%) and Seniors (14.0%).
- **Gender** (16.0% F vs 15.8% M) and **chronic condition** (15.5%–16.7%) make almost no difference.
- **Visit reason:** all reasons fall in a tight 15.5%–16.8% band; most common are Follow-up, Routine Checkup and Chronic Condition Management.
- **Age by specialty:** Paediatrics averages 9.3 years (max 18); Gynaecology and Psychiatry average ~42, with 679 and 481 patients under 18 respectively.

### 4.5 Financial Performance
- **Totals (Completed):** list fees ₹89.8 M → charged ₹86.3 M after discounts → insurer paid ₹12.4 M → patient out-of-pocket / realised revenue ₹73.9 M.
- **Revenue loss:** no-shows represent ₹19.7 M of list fees; cancellations another ₹9.4 M.
- **By type:** Home Visit earns the most per visit and Video Consult the least in every specialty; Psychiatry is highest (₹3,720 home / ₹2,589 clinic / ₹2,001 video) and General Physician lowest (₹925 / ₹611 / ₹533).
- **By city:** Bengaluru ₹10.0 M, Delhi ₹10.0 M, Mumbai ₹9.0 M lead; Bhopal, Kochi and Coimbatore are lowest (₹1.7–1.8 M).
- **Payment mix:** the six non-insurance modes are evenly split at ~₹11.1–11.5 M each.
- **Insurance:** insured patients pay ₹859 on average vs ₹1,563 for uninsured.

### 4.6 Doctor Utilisation and Service Quality
- **Utilisation** averages 76.6% (range 55–98%); specialty averages sit in a narrow 76.2%–77.3% band.
- **Wait time:** 11.6 min average; 7.7% wait over 30 min. It does not vary by specialty or time of day.
- **Duration vs satisfaction:** correlation −0.004, i.e. no relationship.
- **Experience vs fee:** correlation 0.28, a modest positive link.

## 5. Conclusions

1. Demand is steady and highly digital; the Apollo App is the dominant channel and also the most reliable.
2. **No-shows (≈16%) are the main controllable leakage**, driven mostly by appointment type, reminder coverage, patient history, timing and lead time.
3. Reminders are the strongest and cheapest lever found: the full bundle cuts no-shows by roughly 62% compared with no reminder.
4. Service quality metrics are uniformly good and do not differentiate segments, so operational gains lie in attendance, not in waiting or consultation time.

## 6. Data Caveats

- **Dec 2024 is entirely Scheduled**, so 2024 revenue (₹23.1 M vs ₹25.2 M in 2022 and ₹25.5 M in 2023) is understated.
- **First-time patients have no Completed visits** in the data, so their 66.8% no-show figure is not like-for-like with repeat patients.
- Revenue realised equals patient out-of-pocket; insurer-paid amounts are not counted in it.
- Results are associations from observational data, not causal proof.

## 7. Recommended Next Steps

1. Roll out multi-channel reminders to the 15% of appointments with none, starting with Home Visit and Video Consult.
2. Add confirmation steps and a deposit or overbooking policy for high-risk slots (see the Insights Report).
3. Validate the first-time-patient data with the data owner.
4. Re-run the analysis once December 2024 outcomes are final.
5. Build a predictive no-show model using prior no-shows, reminders, type, lead time and slot.
