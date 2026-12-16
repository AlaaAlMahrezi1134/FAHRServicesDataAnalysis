# Predicting Service-Request Resolution Times in the UAE FAHR Customer Happiness System

![Status](https://img.shields.io/badge/Status-Work%20in%20Progress-amber)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Code License](https://img.shields.io/badge/Code%20License-MIT-green)


> **Note:** This repository is actively maintained as part of an ongoing research project. Core data ingestion, feature engineering, and modeling pipelines are available in `main.ipynb`, while final documentation and code refactoring are in progress.

---

## Project Overview

This project investigates creation-time prediction of service-request resolution duration and early delay risk in the **UAE Federal Authority for Government Human Resources (FAHR)** Customer Happiness System. Using strictly chronological validation (`Aug 2024 – Feb 2026` training vs. `Mar – Aug 2026` held-out testing), the pipeline evaluates:

1. **RQ1 — Continuous Duration Prediction:** Estimating request resolution time (in days) at submission using log-transformed regression models and historical baselines.
2. **RQ2 — Calendar & Workload Effects:** Measuring the impact of UAE public holidays, Ramadan, weekends, and real-time team queue congestion across Calendar Days vs. UAE Working Days.
3. **RQ3 — Early Delay Risk Classification:** Detecting service-specific delayed requests (exceeding each service's training-set $Q_3$ duration) at ticket creation without target leakage.

---

## Data Source, Policy & Licensing

* **Dataset Source:** [UAE FAHR Open Data Portal — Resolved Cases Reports](https://www.fahr.gov.ae/en/opendata/studies-and-statistic/statistics/) (`46,345` raw records across 25 monthly `.xlsx` files cleaned to `27,836` valid requests across `32` services, `11` teams, and `4` channels).
* **Service Catalog:** [UAE FAHR Services Directory](https://www.fahr.gov.ae/en/services/)
* **Data Usage Policy:** Governed by the [UAE FAHR Open Data Usage Policy](https://www.fahr.gov.ae/en/opendata/open-data-usage-policy/), permitting public research and technical reuse with attribution to FAHR.
* **Code License:** Source code and notebooks are licensed under the **MIT License** (see [`LICENSE`](LICENSE)).

---

## Repository Structure

```text
FAHRServicesDataAnalysis/
├── data/
│   ├── raw/                        # Monthly FAHR Excel reports (.xlsx)
│   └── processed/
│       └── fahr_cleaned_data.csv   # Cleaned dataset exported after Section 3
├── main.ipynb                      # End-to-end ingestion, EDA, feature engineering & modeling
├── requirements.txt                # Required Python packages
├── LICENSE                         # MIT License
└── README.md