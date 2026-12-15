# Apollo Hospital Appointment Analytics – Insights Report

Business-focused findings, why they matter, and what to do next. All rates follow the project rule: No-Show Rate = No-Show ÷ (Completed + No-Show + Cancelled), excluding Scheduled. Revenue uses Completed appointments only.

**Baseline:** overall no-show rate **15.9%**, cancellation rate **8.0%**, revenue realised **₹73.9 M**, average **₹1,337** per completed visit.

---

## Top 5 Insights at a Glance

| # | Insight | Evidence | Priority |
|---|---|---|---|
| 1 | Reminders are the strongest lever | No reminder **30.2%** vs full bundle **11.4%** no-show rate | High |
| 2 | Home and video visits are the biggest no-show hotspot | Home Visit **26.2%**, Video **21.1%**, In-Clinic **12.2%** | High |
| 3 | Past behaviour predicts future no-shows | 0 prior: 15.2% → 3+ prior: **32.7%** | High |
| 4 | Timing matters: evenings, weekends, long lead times | Evening 18.4%, Weekend 18.7%, 15–30 days 20.0% | Medium |
| 5 | Service quality does not differentiate; attendance does | Wait, duration, satisfaction nearly uniform across segments | Medium |

---

## Insight 1 – Reminder coverage is the cheapest way to recover appointments

**What the data shows**

| Reminder type | Appointments | No-show rate |
|---|---|---|
| No Reminder | 10,977 | **30.2%** |
| SMS Only | 14,527 | 16.3% |
| SMS + WhatsApp | 25,273 | 13.5% |
| SMS + WhatsApp + Call | 21,875 | **11.4%** |

- The full bundle cuts no-shows by about **62%** relative to no reminder.
- The effect holds inside every appointment type (No Reminder → full bundle): In-Clinic 25.8% → 8.1%, Video 36.3% → 15.6%, Home Visit 42.3% → 20.8%. So it is not just a mix effect.
- About **15% of appointments get no reminder at all.**

**Opportunity (indicative):** if the no-reminder group had the full-bundle rate, roughly **2,000 fewer no-shows** would have occurred over three years, worth about **₹2.7 M** at average revenue per visit (upper bound, assuming freed slots are refilled).

**Action:** make at least SMS + WhatsApp mandatory for every booking; add a call for high-risk bookings (see Insight 3).

---

## Insight 2 – Home Visit and Video Consult carry far higher no-show risk

- No-show rates: Home Visit **26.2%**, Video Consult **21.1%**, In-Clinic **12.2%**.
- Cancellation rates are almost identical across types (7.7–8.0%), so the problem is specifically *not turning up*, not planned cancellation.
- Home visits are the **most valuable** per visit (e.g. Psychiatry ₹3,720 vs ₹2,589 in clinic) so each missed visit costs more, plus travel effort for the clinician.
- Excess no-shows vs the In-Clinic rate: about **1,370 for Home Visit** and **1,360 for Video** over three years.

**Action:** require a confirmation (reply or call) 2–4 hours before home and video slots; release the slot if unconfirmed; consider a small refundable deposit for home visits.

---

## Insight 3 – Prior no-shows are the best early-warning signal

| Prior no-shows | Current no-show rate |
|---|---|
| 0 | 15.2% |
| 1 | 20.3% |
| 2 | 26.7% |
| 3+ | 32.7% |

The risk rises steadily with every missed visit. Only about 13% of appointments involve a patient with any prior no-show, so a targeted programme is practical.

**Action:** flag patients with 1+ prior no-shows at booking; apply the full reminder bundle plus a confirmation call to them; use this as a feature in a future prediction model.

---

## Insight 4 – Slot, day and lead time create predictable risk pockets

| Factor | Lower risk | Higher risk |
|---|---|---|
| Time of day | Morning **13.7%** | Afternoon 17.8%, Evening **18.4%** |
| Day type | Weekday **14.8%** | Weekend **18.7%** |
| Booking lead | 1–7 days 15.2%, same day 15.8% | 8–14 days 18.8%, 15–30 days **20.0%** |
| Channel | Apollo App **14.2%**, Call Centre 15.2% | Walk-In **20.9%**, Partner App 18.1% |

- Bookings made 8+ days ahead have noticeably higher dropout; short-notice bookings are the most reliable.
- The Apollo App is both the largest channel (45%) and the most reliable. Partner App volume is small (5%) but has above-average dropout.
- The 4-point weekday–weekend gap means roughly **800 extra no-shows** on weekends over three years.

**Action:** send a second reminder for bookings made 8+ days ahead; apply controlled overbooking to evening and weekend slots; push bookings toward the app (reminders, rescheduling and confirmations are easier there).

---

## Insight 5 – Some specialties need their own retention strategy

- **Highest no-show:** Psychiatry **24.5%**, Dermatology **21.3%**, ENT **19.0%**, Endocrinology 17.5%.
- **Lowest:** Neurology **10.7%**, Paediatrics 12.2%, Cardiology 14.0%.
- Psychiatry is both the highest-risk specialty and the highest-revenue per visit, which makes it the single most valuable place to reduce no-shows.
- Dermatology also has the highest no-show *volume* among the high-risk specialties (1,608 missed visits).
- Paediatrics and Neurology appear to have more committed patients (parent-driven and condition-driven visits).
- City differences are small (Lucknow 17.2% to Pune 13.3%), so a specialty-led strategy beats a city-led one.

**Action:** pilot a follow-up-friendly flow in Psychiatry and Dermatology (easy rescheduling, a reminder with a one-tap reschedule link, short-notice waitlist).

---

## Insight 6 – Members and repeat patients are loyal; patient demographics barely matter

- **Apollo members** 12.7% vs non-members 16.9% no-show. Members make up 22% of visits (16,224 of 72,652).
- **Age:** highest in Adults 31–45 (18.1%) and Young Adults 19–30 (17.9%); lowest in Children (13.5%) and Seniors (14.0%).
- **Gender** (F 16.0%, M 15.8%), **chronic condition** (15.5%–16.7%) and **visit reason** (15.5%–16.8%) show almost no spread, so they are poor targeting variables.
- Membership does not raise spend or satisfaction: member revenue per visit is lower (₹1,167 vs ₹1,388), likely reflecting discounts or insurance mix.

**Action:** promote membership as an attendance driver (a retention play, not a revenue play); target working-age adults with schedule-friendly reminders.

---

## Insight 7 – Money: discounts, insurance and the revenue lost

| Flow | Amount |
|---|---|
| List fees (Completed) | ₹89.8 M |
| After discounts | ₹86.3 M (discount leakage ≈ ₹3.6 M, 4.0%) |
| Paid by insurers | ₹12.4 M |
| Patient out-of-pocket = realised revenue | **₹73.9 M** |
| No-show list-fee value | ₹19.7 M (≈ ₹15.5 M at average realised revenue) |
| Cancelled list-fee value | ₹9.4 M |

- **Discounts:** 39,009 of 55,275 completed visits (70.6%) carried no discount; the rest were discounted 5–20%.
- **Insurance:** insured patients pay ₹859 on average vs ₹1,563 uninsured; 32% of completed visits are insured.
- **Cities:** Bengaluru earns the most (₹10.0 M) on fewer visits than Delhi or Mumbai, which implies a higher revenue per visit; Bhopal, Kochi and Coimbatore are the smallest markets (₹1.7–1.8 M each).
- **Payment mix:** the six non-insurance modes are very evenly split (about ₹11.1–11.5 M each); no payment mode dominates, so a single-mode incentive would have limited reach.

**Action:** protect high-fee specialties first (Psychiatry, Neurology, Urology, Cardiology) because every recovered slot is worth more there.

---

## Insight 8 – Operations: capacity and quality are healthy but flat

- **Utilisation** averages 76.6%, with every specialty within 76.2%–77.3%. There is roughly **23% unused capacity**, but it is spread evenly, so there is no one specialty where capacity is clearly short or idle.
- **Wait time** averages 11.6 minutes (median 8); only 7.7% wait over 30 minutes and 2.4% over 45. It does not differ by specialty or time of day.
- **Satisfaction** averages 4.07 / 5 in every segment: appointment type, membership, and specialty (4.02–4.10).
- **Consultation duration vs satisfaction:** correlation −0.004, so longer visits do not raise satisfaction.
- **Experience vs fee:** correlation 0.28, more experienced doctors charge somewhat more, but experience explains only a small part of fee variation.

**Implication:** waiting and consultation length are not the problem. The recoverable value lies in filling the ~23% idle capacity and cutting no-shows, not in speeding up consultations.

---

## Seasonality and Trend

- Volume is flat year over year (≈ 25,000) with a consistent pattern: **peak in January and Q4**, **trough in June–August**.
- The no-show rate itself is stable (16.0%, 15.9%, 15.9% from 2022 to 2024), which indicates no improvement has been made yet.
- Reminder campaigns should be staffed ahead of the Q4 and January peaks; summer is the time to run pilots.

---

## Estimated Impact of the Main Actions

| Action | Indicative effect |
|---|---|
| Reminders for all (replace "No Reminder") | ≈ 2,000 fewer no-shows over 3 years (≈ ₹2.7 M) |
| Confirm-or-release for home and video visits | Targets ≈ 2,700 excess no-shows |
| Prior-no-show flagging + calls | Targets about 9,600 appointments with a 20–33% risk |
| Weekend and evening overbooking | Targets ≈ 800 weekend excess no-shows plus evening gap |

These figures are upper-bound estimates from historical differences, assume the gaps are causal and freed slots are refilled, and overlap with each other (they should not be added together).

---

## Caveats

1. **December 2024 is all Scheduled**, so 2024 revenue is understated (₹23.1 M vs ₹25.2 M / ₹25.5 M). The apparent decline is not real.
2. **First-time patients: 66.8% no-show with 0 Completed** visits. In this data a first visit never ends as Completed, so this figure cannot be compared with repeat patients (8.6%). Verify with the data owner before acting on it.
3. **Revenue definition:** realised revenue equals patient out-of-pocket; insurer payments are excluded.
4. Several service-quality metrics are nearly constant, which limits what they can explain.
5. Findings are associations from observational data; reminders, visit type and patient history overlap, so the effects above are not independent.

---

## Recommended Roadmap

1. **Now (0–30 days):** mandatory SMS + WhatsApp on every booking; confirm-or-release for home and video visits.
2. **Next (1–3 months):** prior-no-show flag with call outreach; extra reminder for 8+ day bookings; weekend/evening overbooking pilot in Dermatology and ENT.
3. **Later (3–6 months):** Psychiatry retention pilot; build and test a no-show prediction model; re-run this analysis with finalised December 2024 data and a validated first-visit definition.
