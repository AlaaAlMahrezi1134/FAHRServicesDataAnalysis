import pathlib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    f1_score, balanced_accuracy_score, roc_auc_score, average_precision_score,
)
from catboost import CatBoostClassifier

# Shared seeds and predictor schema
SEED = 42
SEEDS = [42, 7, 123, 2024, 999]
CATEGORICAL_COLS = ["Service", "Team", "Channel"]
NUMERIC_COLS = [
    "Created_Hour", "Created_DayOfWeek", "Created_Month",
    "Is_After_Hours", "Is_Weekend", "Is_UAE_Holiday", "Is_Ramadan",
    "Team_Active_Open_Tickets",
]
FEATURE_COLS = CATEGORICAL_COLS + NUMERIC_COLS
FORBIDDEN_COLS = {
    "Sr.#", "Created On", "Actual Case Resolve Date", "Source_File",
    "Created_DayName", "Resolution_Days", "Working_Days", "Federal_Work_Hours",
    "Log_Resolution_Days", "Log_Working_Days", "Log_Federal_Work_Hours",
    "Relative_Delay",
}

FIG_DIR = pathlib.Path("figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


def save_fig(fig, filename, dpi=300):
    """Save figure at >=300 dpi inside figures/."""
    fig.savefig(FIG_DIR / filename, dpi=dpi, bbox_inches="tight")


def eval_regression(y_true_days, y_pred_days, y_true_log=None, y_pred_log=None):
    """Score regression predictions in original days (clipped at 0) and optional log1p scale."""
    preds = np.maximum(0.0, y_pred_days)
    metrics = {
        "MAE": mean_absolute_error(y_true_days, preds),
        "RMSE": np.sqrt(mean_squared_error(y_true_days, preds)),
        "R2": r2_score(y_true_days, preds),
    }
    if y_true_log is not None and y_pred_log is not None:
        metrics["R2_Log1p"] = r2_score(y_true_log, y_pred_log)
    return metrics


def eval_classification(y_true, y_prob, threshold=0.5):
    """Score binary delay predictions across all four RQ3 metrics."""
    preds = (y_prob >= threshold).astype(int)
    return {
        "Pred_Pos_Rate": float(preds.mean()),
        "F1": f1_score(y_true, preds, zero_division=0),
        "Balanced_Acc": balanced_accuracy_score(y_true, preds),
        "ROC_AUC": roc_auc_score(y_true, y_prob),
        "PR_AUC": average_precision_score(y_true, y_prob),
    }


def summarize_mean_std(df, cols, decimals=4):
    """Format column-wise mean +/- std across folds or seeds."""
    return pd.Series({
        c: f"{df[c].mean():.{decimals}f} +/- {df[c].std(ddof=1):.{decimals}f}"
        for c in cols
    })


def build_linear_pipe(model, cat_cols=CATEGORICAL_COLS, num_cols=NUMERIC_COLS):
    """Build a leak-free OHE + StandardScaler pipeline for linear/Ridge models."""
    transformers = []
    if cat_cols:
        transformers.append(("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols))
    if num_cols:
        transformers.append(("num", StandardScaler(), num_cols))
    return Pipeline([("prep", ColumnTransformer(transformers)), ("model", model)])


def build_rf_pipe(params, cat_cols=CATEGORICAL_COLS, num_cols=NUMERIC_COLS, seed=SEED):
    """Build a leak-free OHE + unscaled numeric Random Forest pipeline."""
    transformers = []
    if cat_cols:
        transformers.append(("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols))
    if num_cols:
        transformers.append(("num", "passthrough", num_cols))
    rf = RandomForestRegressor(**params, random_state=seed, n_jobs=-1)
    return Pipeline([("prep", ColumnTransformer(transformers)), ("model", rf)])


def build_fold_delay_labels(tr_df, val_df, target_col="Resolution_Days"):
    """Compute per-service Q3 delay labels strictly from training rows."""
    service_q3 = tr_df.groupby("Service")[target_col].quantile(0.75)
    global_q3 = tr_df[target_col].quantile(0.75)
    tr_cutoff = tr_df["Service"].map(service_q3).fillna(global_q3)
    val_cutoff = val_df["Service"].map(service_q3).fillna(global_q3)
    return (
        (tr_df[target_col] > tr_cutoff).astype(int).to_numpy(),
        (val_df[target_col] > val_cutoff).astype(int).to_numpy(),
    )


def prepare_cb_fold(tr_df, val_df, cat_cols=CATEGORICAL_COLS, add_load_ratio=True):
    """Prepare CatBoost features with optional training-median Team_Load_Ratio."""
    X_tr_out, X_val_out = tr_df.copy(), val_df.copy()
    if add_load_ratio and "Team_Active_Open_Tickets" in X_tr_out.columns:
        team_med = X_tr_out.groupby("Team")["Team_Active_Open_Tickets"].median()
        global_med = X_tr_out["Team_Active_Open_Tickets"].median()
        X_tr_out["Team_Load_Ratio"] = X_tr_out["Team_Active_Open_Tickets"] / (
            X_tr_out["Team"].map(team_med).fillna(global_med) + 1.0
        )
        X_val_out["Team_Load_Ratio"] = X_val_out["Team_Active_Open_Tickets"] / (
            X_val_out["Team"].map(team_med).fillna(global_med) + 1.0
        )
    for col in cat_cols:
        X_tr_out[col] = X_tr_out[col].astype(str)
        X_val_out[col] = X_val_out[col].astype(str)
    return X_tr_out, X_val_out


def make_cb_clf(params, cat_cols=CATEGORICAL_COLS, seed=SEED):
    """Build a fast, reproducible CPU CatBoostClassifier using native one-hot splits."""
    kwargs = {k: v for k, v in params.items() if k != "auto_class_weights"}
    if params.get("auto_class_weights") is not None:
        kwargs["auto_class_weights"] = params["auto_class_weights"]
    return CatBoostClassifier(
        **kwargs,
        boosting_type="Plain",
        loss_function="Logloss",
        cat_features=cat_cols,
        one_hot_max_size=50,
        max_ctr_complexity=1,
        thread_count=4,
        random_seed=seed,
        verbose=0,
    )