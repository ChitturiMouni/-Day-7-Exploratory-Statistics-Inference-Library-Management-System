"""Exploratory statistical analysis for a Library Management System."""
from pathlib import Path
import json
import os
import sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_COLUMNS = {"record_id", "month", "membership_type", "books_borrowed", "borrowing_days"}

class DataValidationError(ValueError):
    """Raised when the input dataset fails validation."""

def load_config(path=None):
    config_path = Path(path) if path else ROOT / "config.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Configuration file not found: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON configuration: {exc}") from exc
    # Environment variable can override significance level without editing code.
    if os.getenv("SIGNIFICANCE_LEVEL"):
        try:
            config["significance_level"] = float(os.environ["SIGNIFICANCE_LEVEL"])
        except ValueError as exc:
            raise ValueError("SIGNIFICANCE_LEVEL must be numeric.") from exc
    alpha = config.get("significance_level")
    if not isinstance(alpha, (int, float)) or not 0 < alpha < 1:
        raise ValueError("significance_level must be between 0 and 1.")
    return config

def validate_data(df):
    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        raise DataValidationError(f"Missing required columns: {sorted(missing_columns)}")
    if df.empty:
        raise DataValidationError("Input dataset is empty.")
    if df["record_id"].isna().any() or df["record_id"].duplicated().any():
        raise DataValidationError("record_id must be present and unique.")
    for col in ["month", "books_borrowed", "borrowing_days"]:
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.isna().any():
            raise DataValidationError(f"{col} must contain valid numeric values.")
        if not np.isfinite(numeric).all():
            raise DataValidationError(f"{col} cannot contain infinite values.")
    if not df["month"].between(1, 12).all():
        raise DataValidationError("month values must be between 1 and 12.")
    if (df["books_borrowed"] < 0).any() or (df["borrowing_days"] <= 0).any():
        raise DataValidationError("Books borrowed must be non-negative and borrowing days positive.")
    if df["membership_type"].isna().any() or (df["membership_type"].astype(str).str.strip() == "").any():
        raise DataValidationError("membership_type cannot be blank.")
    return True

def analyze(df, config, output_dir):
    validate_data(df)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Scatter trend: month versus books borrowed
    x, y = config["scatter_x"], config["scatter_y"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(df[x], df[y], alpha=0.65)
    if df[x].nunique() > 1:
        slope, intercept = np.polyfit(df[x], df[y], 1)
        xs = np.linspace(df[x].min(), df[x].max(), 100)
        ax.plot(xs, slope * xs + intercept)
    ax.set(title="Library Borrowing Trend", xlabel=x.replace("_", " ").title(),
           ylabel=y.replace("_", " ").title())
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "scatter_trend.png", dpi=150)
    plt.close(fig)

    # Boxplot and skewness by membership group
    category, value = config["boxplot_category"], config["boxplot_value"]
    group_names = config["groups"]
    grouped = [df.loc[df[category] == g, value].dropna().to_numpy() for g in group_names]
    if any(len(g) < 2 for g in grouped):
        raise DataValidationError("Each configured ANOVA group needs at least two observations.")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.boxplot(grouped, labels=group_names, showmeans=True)
    ax.set(title="Borrowing Duration by Membership Type",
           xlabel="Membership Type", ylabel="Borrowing Days")
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "borrowing_days_boxplot.png", dpi=150)
    plt.close(fig)

    rows=[]
    for name, values in zip(group_names, grouped):
        rows.append({
            "membership_type": name,
            "count": int(len(values)),
            "mean_days": float(np.mean(values)),
            "median_days": float(np.median(values)),
            "standard_deviation": float(np.std(values, ddof=1)),
            "skewness": float(stats.skew(values, bias=False)) if len(values) > 2 else float("nan")
        })
    summary=pd.DataFrame(rows)
    summary.to_csv(output_dir / "group_statistics.csv", index=False)

    # One-way ANOVA: H0 = all membership groups have the same mean borrowing duration.
    f_stat, p_value = stats.f_oneway(*grouped)
    alpha=float(config["significance_level"])
    conclusion = ("Reject the null hypothesis: at least one group mean differs."
                  if p_value < alpha else
                  "Fail to reject the null hypothesis: insufficient evidence of a group mean difference.")
    anova=pd.DataFrame([{
        "test":"One-way ANOVA",
        "f_statistic":float(f_stat),
        "p_value":float(p_value),
        "significance_level":alpha,
        "conclusion":conclusion
    }])
    anova.to_csv(output_dir / "anova_results.csv", index=False)
    report = [
        "LIBRARY MANAGEMENT SYSTEM - EXPLORATORY STATISTICS",
        f"Records analyzed: {len(df)}",
        f"Significance level: {alpha}",
        "",
        "GROUP STATISTICS",
        summary.to_string(index=False),
        "",
        "ONE-WAY ANOVA",
        f"F-statistic: {f_stat:.4f}",
        f"p-value: {p_value:.6g}",
        conclusion,
        "",
        "Interpretation: skewness describes distribution asymmetry; positive values indicate a longer right tail.",
        "ANOVA tests mean differences across groups; it does not identify which pairs differ."
    ]
    (output_dir / "analysis_report.txt").write_text("\\n".join(report), encoding="utf-8")
    return {"summary":summary, "f_statistic":f_stat, "p_value":p_value, "conclusion":conclusion}

def main():
    try:
        config=load_config()
        data_path=ROOT / config["data_file"]
        df=pd.read_csv(data_path)
        result=analyze(df, config, ROOT / config["output_dir"])
        print("Analysis completed successfully.")
        print(result["summary"].to_string(index=False))
        print(f"ANOVA F={result['f_statistic']:.4f}, p={result['p_value']:.6g}")
        print("Outputs saved to:", ROOT / config["output_dir"])
    except (OSError, ValueError, KeyError, pd.errors.ParserError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
