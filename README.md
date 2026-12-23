# Predicting Service-Request Resolution Times in the UAE FAHR Customer Happiness System

![Status](https://img.shields.io/badge/Status-Final%20Submission%20(v1.0)-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)

> **Note:** This repository contains the complete five-notebook analysis and modeling pipeline, exported CSV/Parquet result artifacts, 300 dpi figures, and the final compiled journal manuscript (`paper/COMP6601_FinalReport_113481_Alaa.pdf`) with its LaTeX source.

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

## Key Findings (Held-Out Test Set, `n = 7,231`)

* **RQ1 (Duration Regression):** Ridge Log-Linear ($\alpha = 0.1$) achieves the lowest test MAE (`2.7891` days, RMSE `6.3535` days, $R^2 = 0.1617$), beating tuned Random Forest (`2.9070` days), Per-Service Median (`2.9837` days), and Global Median (`3.0873` days) baselines.
* **RQ2 (Working Clocks & Ablation):** Apparent Friday (`2.8877` calendar days median) and UAE public-holiday (`2.7900` calendar days median) penalties drop below one working day (`0.8814` and `0.4271` working days) once closed-office hours are excluded. Nested ablation confirms that **past-only open team queue workload** drives the primary out-of-sample gain across Ridge, Random Forest, and CatBoost.
* **RQ3 (Delay Classification Under Drift):** During the March 2026 volume surge, delay prevalence rises from `25.01%` (train) to `40.71%` (test). CatBoost beats the Majority-Class baseline (`ROC-AUC = 0.7033`, `PR-AUC = 0.5730`), with `t = 0.50` leading on Balanced Accuracy (`0.6560` vs. `0.6336`) and `t = 0.29` leading on F1 (`0.6339` vs. `0.5980`).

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
│       ├── cv_artifacts/                   # NB04 config/CV + NB05 Sec. 10 CV Parquet tables
│       └── test_artifacts/                 # NB05 Sec. 11 held-out test Parquet tables
├── figures/                                # Generated plots exported at 300 dpi (fig01-fig18)
├── paper/                                  # Final journal manuscript & LaTeX source
│   ├── figures/                            # Manuscript figures
│   ├── COMP6601_FinalReport_113481_Alaa.pdf
│   ├── elsarticle-template-num.tex
│   ├── cas-refs.bib
│   ├── elsarticle-num.bst
│   └── elsarticle.cls
├── results/                                # Human-readable CSV exports of all result tables
│   ├── train/                              # Cross-validation and training-fold CSV tables
│   └── test/                               # Held-out test, ablation, CI & error CSV tables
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

## Reproducibility Map (Paper Tables & Figures)

All empirical tables and figures in the manuscript are generated directly by running Notebooks `01` through `05` in order:

| Manuscript Item | Source Notebook / File | Output Artifact(s) |
| :--- | :--- | :--- |
| **Table 1:** Related work summary | Manual literature synthesis (`paper/elsarticle-template-num.tex`) | Cited via `paper/cas-refs.bib` |
| **Table 2:** Hyperparameter search & tuning | `04_baselines_and_ml_tuning.ipynb` | `data/processed/cv_artifacts/cv_frozen_config.json` |
| **Table 3:** Main CV & held-out test comparison (RQ1 & RQ3) | `04` & `05_ablation_and_final_evaluation.ipynb` | `results/test/rq1_master_summary.csv`, `rq3_master_summary.csv` (and Parquet in `data/processed/`) |
| **Table 4:** Nested feature ablation (G0 to G5) | `05_ablation_and_final_evaluation.ipynb` | `results/test/rq2_test_ablation.csv`, `rq3_cb_test_ablation.csv` |
| **Error analysis stats (Sec. 6.3 & 7.3)** | `05_ablation_and_final_evaluation.ipynb` | `results/test/err_by_month.csv`, `err_by_service.csv` |
| **Figure 1:** Raw vs. `log1p` resolution days | `02_split_and_core_eda.ipynb` | `figures/fig01_train_target_distribution.png` |
| **Figure 2:** Five-stage anti-leakage pipeline | Conceptual diagram (draw.io) | `paper/figures/FinalMethod.pdf` |
| **Figure 3:** RQ1 test diagnostics | `05_ablation_and_final_evaluation.ipynb` | `figures/fig14_rq1_test_diagnostics.png` |
| **Figure 4:** RQ2 clocks & day-of-week medians | `05_ablation_and_final_evaluation.ipynb` | `figures/fig15_rq2_test_clocks_and_dow.png` |
| **Figure 5:** Feature importance comparison | `05_ablation_and_final_evaluation.ipynb` | `figures/fig17_feature_importance_comparison.png` |
| **Figure 6:** RQ3 confusion matrix, ROC & PR curves | `05_ablation_and_final_evaluation.ipynb` | `figures/fig16_rq3_test_evaluation.png` |

*(Extended exploratory, CV ablation, and threshold-sensitivity plots `fig02` to `fig13` and `fig18` are also generated inside `figures/` by Notebooks `02` to `05`.)*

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
   * **From committed processed artifacts:** All intermediate `.parquet` datasets, `cv_artifacts/`, and `test_artifacts/` are included in `data/processed/`, and readable CSV summaries are exported in `results/train/` and `results/test/`.

3. **Run the notebooks sequentially from top to bottom (with `fahr_utils.py` in the root folder):**
   1. `01_data_prep_and_audit.ipynb` (exports `fahr_cleaned_data.csv` and `fahr_cleaned.parquet`)
   2. `02_split_and_core_eda.ipynb` (locks the `2026-03-01` split, exports `train_split.parquet` and `test_split.parquet`, and runs core train-only EDA)
   3. `03_feature_engineering_and_eda.ipynb` (builds temporal, UAE calendar, working-time, and workload features; exports `train_features.parquet` and `test_features.parquet`)
   4. `04_baselines_and_ml_tuning.ipynb` (runs 5-fold expanding-window `TimeSeriesSplit` CV and exports baseline/tuned CV tables and `cv_frozen_config.json` to `data/processed/cv_artifacts/`)
   5. `05_ablation_and_final_evaluation.ipynb` (runs CV-only RQ2 ablation and sensitivity checks, appends Section 10 tables to `cv_artifacts/`, unlocks `test_data` once, and exports final tables to `test_artifacts/` and `results/`)

4. **Compile the manuscript PDF (optional):**
   Upload the contents of `paper/` (`elsarticle-template-num.tex`, `cas-refs.bib`, `elsarticle-num.bst`, `elsarticle.cls`, and `paper/figures/`) to Overleaf or run `pdflatex` / `bibtex` locally.

---

## Reproducibility Notes

* **Random Seed:** Fixed at `SEED = 42` across stochastic steps (with multi-seed stability checks for CatBoost in Notebook 04).
* **Shared Pipeline Module:** `fahr_utils.py` centralizes feature whitelists, forbidden leakage columns, preprocessing pipelines, fold-safe $Q_3$ labeling, metric functions, and CatBoost configuration used across Notebooks 04 and 05.
* **Environment Versions:** Tested with `python 3.14.6`, `numpy 2.4.6`, `pandas 3.0.3`, `scikit-learn 1.9.0`, `catboost 1.2.10`, `holidays 0.109`, `hijridate 2.6.0`, `openpyxl 3.1.5`, and `pyarrow 23.0.1`.

---

## AI Use Acknowledgement

I acknowledge the use of Generative Artificial Intelligence tools (Google Gemini) during the development of this repository. These tools were used to assist with refactoring code into modular notebooks and `fahr_utils.py`, reviewing anti-leakage and validation logic, checking diagnostics, formatting the LaTeX manuscript, and refining documentation phrasing (including this README). All research questions, experimental designs, code execution, generated outputs, interpretations, and final conclusions were independently reviewed and verified by the author, who takes full responsibility for the accuracy, originality, and academic integrity of this work.