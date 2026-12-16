# Predicting Service-Request Resolution Times in the UAE FAHR Customer Happiness System

---

## Overview

Public-sector service desks handle diverse request types whose resolution times span from minutes to weeks. Prior ticketing studies frequently rely on random train/test splits and static service-level agreements (SLAs), introducing look-ahead bias and ignoring service-specific complexity.

This project investigates **creation-time prediction** of service-request resolution duration and relative delay risk in the **UAE Federal Authority for Government Human Resources (FAHR)** Customer Happiness System using strictly chronological validation, causal queue-load reconstruction, and UAE business-calendar modeling.

---

## Research Questions

1. **RQ1 — Continuous Resolution Duration:** Can a tuned Random Forest regressor predict individual request resolution time (in days) at submission more accurately than Per-Service Median and Log-Linear Ridge baselines?
2. **RQ2 — Calendar, Workload & Working-Day Effects:** How do UAE calendar features (day of week, month, UAE public holidays, Ramadan) and leak-free team queue load impact resolution performance, and how do wall-clock Calendar Days compare with UAE Working Days?
3. **RQ3 — Early Delay Risk Classification:** Can a CatBoost classifier accurately flag service-specific delayed requests (exceeding each service's training-set $Q_3$ duration) at the time of submission without target leakage?

---

## Data License & Acknowledgments

Data is sourced from the **UAE Federal Authority for Government Human Resources (FAHR)** Open Data Portal and used in accordance with the **UAE FAHR Open Data Policy**.