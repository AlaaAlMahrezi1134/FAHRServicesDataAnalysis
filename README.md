# Predicting Service-Request Resolution Times in the UAE FAHR Customer Happiness System

![Status](https://img.shields.io/badge/Status-Code%20Complete%20%7C%20Manuscript%20in%20Progress-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)

> **Note:** The five-notebook analysis and modeling pipeline is complete. Final journal manuscript preparation is in progress.

---

## Project Overview

This project investigates creation-time prediction of service-request resolution duration and early delay risk in the **UAE Federal Authority for Government Human Resources (FAHR)** Customer Happiness System. The 25 monthly resolved-case reports span August 2024 to August 2026, yielding `27,836` valid requests after cleaning. All modeling uses a strict chronological split at `2026-03-01` (`Created On`):

* **Training Split (`2023-01-30` to `2026-02-27`):** `20,605` requests (`74.0%`), including pre-August 2024 carry-over requests resolved during the reporting window. All EDA, feature analysis, model selection, hyperparameter tuning (`TimeSeriesSplit`), per-service $Q_3$ delay thresholds, and classification threshold calibration run strictly on this split.
* **Held-Out Test Split (`2026-03-01` to `2026-08-31`):** `7,231` requests (`26.0%`), kept locked until the single final evaluation in Notebook 05 (Section 11).

The pipeline evaluates three research questions:

1. **RQ1 (Continuous Duration Prediction):** Estimating request resolution time (in days, modeled on the `log1p` scale) at submission using Random Forest against Global Median, Per-Service Median, OLS Log-Linear, and tuned Ridge baselines.
2. **RQ2 (Timing, Calendar & Workload Effects):** Measuring how submission timing (hour, day of week, after-hours), UAE weekends, public holidays, Ramadan, and past-only team queue congestion behave across calendar days, 24-hour UAE working days, and federal shift hours, alongside nested feature-group ablation.
3. **RQ3 (Early Delay Risk Classification):** Detecting service-specific delayed requests (exceeding each service's training-only $Q_3$ duration) at ticket creation using CatBoost against a Majority-Class baseline, evaluated with F1, Balanced Accuracy, ROC-AUC, and PR-AUC.

---

## Data Source, Policy & Rights

* **Dataset Source:** [UAE FAHR Open Data Portal: Resolved Cases Reports](https://www.fahr.gov.ae/en/opendata/studies-and-statistic/statistics/) (`46,345` raw records across 25 monthly `.xlsx` files cleaned to `27,836` valid requests across `32` services, `11` teams, and `4` channels).
* **Service Catalog:** [UAE FAHR Services Directory](https://www.fahr.gov.ae/en/services/)
* **Data Usage Policy:** Governed by the [UAE FAHR Open Data Usage Policy](https://www.fahr.gov.ae/en/opendata/open-data-usage-policy/), permitting public research and technical reuse with attribution to FAHR.
* **Code Copyright:** © 2026 AlaaAlMahrezi1134. All rights reserved pending peer-reviewed publication; shared publicly for academic review and verification.

---

## Repository Structure

```text
FAHRServicesDataAnalysis/
├── data/
│   ├── raw/                                # 25 monthly FAHR Excel reports (.xlsx)
│   └── processed/
│       ├── fahr_cleaned_data.csv           # Cleaned dataset (Notebook 01)
│       ├── fahr_cleaned.parquet            # Cleaned dataset with exact dtypes (Notebook 01)
│       ├── train_split.parquet             # Locked chronological train split (Notebook 02)
│       ├── test_split.parquet              # Locked chronological test split (Notebook 02)
│       ├── train_features.parquet          # Engineered train features (Notebook 03)
│       ├── test_features.parquet           # Engineered test features (Notebook 03)
│       ├── cv_artifacts/                   # 14 files: NB04 config/CV + NB05 Sec. 10 CV tables
│       │   ├── cv_frozen_config.json
│       │   ├── global_med_cv.parquet
│       │   ├── service_med_cv.parquet
│       │   ├── ols_cv.parquet
│       │   ├── ridge_cv.parquet
│       │   ├── rf_cv.parquet
│       │   ├── dummy_cv.parquet
│       │   ├── cb_t05_cv.parquet
│       │   ├── cb_clf_cv.parquet
│       │   ├── reg_ablation_cv.parquet
│       │   ├── cb_ablation_cv.parquet
│       │   ├── clock_ablation_cv.parquet
│       │   ├── sens_rq1_cv.parquet
│       │   └── sens_rq3_cv.parquet
│       └── test_artifacts/                 # 15 files: NB05 Sec. 11 held-out test tables
│           ├── rq1_test_results.parquet
│           ├── rq1_bootstrap_ci.parquet
│           ├── rq1_master_summary.parquet
│           ├── rq2_cv_vs_test_snap.parquet
│           ├── rq2_test_ablation.parquet
│           ├── rq2_test_dow.parquet
│           ├── rq2_test_regimes.parquet
│           ├── rq2_test_ramadan.parquet
│           ├── rq3_test_results.parquet
│           ├── rq3_bootstrap_ci.parquet
│           ├── rq3_cb_test_ablation.parquet
│           ├── rq3_master_summary.parquet
│           ├── err_by_month.parquet
│           ├── err_by_service.parquet
│           └── test_predictions.parquet
├── figures/                                # Generated plots exported at 300 dpi
├── fahr_utils.py                           # Shared constants, pipelines & helpers (Notebooks 04-05)
├── 01_data_prep_and_audit.ipynb            # Ingestion, header cleaning, audits & export
├── 02_split_and_core_eda.ipynb             # Chronological split & train-only core EDA
├── 03_feature_engineering_and_eda.ipynb    # Calendar/working-time features & feature-level EDA
├── 04_baselines_and_ml_tuning.ipynb        # Anti-leakage checks, baselines & CV tuning
├── 05_ablation_and_final_evaluation.ipynb  # RQ2 ablation, sensitivity checks & test evaluation
├── requirements.txt                        # Python dependencies
├── .gitattributes
├── .gitignore
└── README.md
```

---

## How to Run

1. **Clone the repository and install dependencies:**
   ```bash
   git clone [https://github.com/AlaaAlMahrezi1134/FAHRServicesDataAnalysis.git](https://github.com/AlaaAlMahrezi1134/FAHRServicesDataAnalysis.git)
   cd FAHRServicesDataAnalysis
   pip install -r requirements.txt
   ```

2. **Choose your starting point:**
   * **From raw Excel reports:** Place the 25 monthly FAHR `.xlsx` reports inside `data/raw/` and run all five notebooks in order.
   * **From committed processed artifacts:** All intermediate `.parquet` datasets, `cv_artifacts/`, and `test_artifacts/` are included in `data/processed/`, so you can reproduce any stage directly from Notebook 02 onward without re-parsing the raw Excel files.

3. **Run the notebooks sequentially from top to bottom (with `fahr_utils.py` in the root folder):**
   1. `01_data_prep_and_audit.ipynb` (exports `fahr_cleaned_data.csv` and `fahr_cleaned.parquet`)
   2. `02_split_and_core_eda.ipynb` (locks the `2026-03-01` split, exports `train_split.parquet` and `test_split.parquet`, and runs core train-only EDA)
   3. `03_feature_engineering_and_eda.ipynb` (builds temporal, UAE calendar, working-time, and workload features; exports `train_features.parquet` and `test_features.parquet`)
   4. `04_baselines_and_ml_tuning.ipynb` (runs 5-fold expanding-window `TimeSeriesSplit` CV and exports the baseline/tuned CV tables and `cv_frozen_config.json` to `data/processed/cv_artifacts/`)
   5. `05_ablation_and_final_evaluation.ipynb` (runs CV-only RQ2 ablation and sensitivity checks, appends 5 Section 10 tables to `data/processed/cv_artifacts/`, unlocks `test_data` once, and exports 15 final tables to `data/processed/test_artifacts/`)

---

## Reproducibility Notes

* **Random Seed:** Fixed at `SEED = 42` across stochastic steps (with multi-seed stability checks for CatBoost in Notebook 04).
* **Shared Pipeline Module:** `fahr_utils.py` centralizes feature whitelists, forbidden leakage columns, preprocessing pipelines, fold-safe $Q_3$ labeling, metric functions, and CatBoost configuration used across Notebooks 04 and 05.
* **Environment Versions:** Tested with `numpy 2.4.6`, `pandas 3.0.3`, `scikit-learn 1.9.0`, `catboost 1.2.10`, and `pyarrow 23.0.1`. Run `pip freeze` in the execution environment if exact pinning of remaining packages is needed.

---

## AI Use Acknowledgement

I acknowledge the use of Generative Artificial Intelligence tools (Google Gemini) during the development of this repository. These tools were used to assist with refactoring code into modular notebooks and `fahr_utils.py`, reviewing anti-leakage and validation logic, checking diagnostics, and refining documentation phrasing (including this README). All research questions, experimental designs, code execution, generated outputs, interpretations, and final conclusions were independently reviewed and verified by the author, who takes full responsibility for the accuracy, originality, and academic integrity of this work.