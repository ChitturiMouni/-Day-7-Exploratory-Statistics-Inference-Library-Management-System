# Day 7: Exploratory Statistics Inference – Library Management System

## Overview
A Level 7 Python data-analysis project that explores library borrowing behavior using scatter trends, boxplots, skewness, and one-way ANOVA. Settings are externalized in `config.json` with an optional environment-variable override.

## Objectives
- Validate library borrowing records before analysis.
- Plot month-wise borrowing trends with a scatter plot and fitted trend line.
- Compare borrowing duration across membership types using boxplots.
- Calculate count, mean, median, standard deviation, and skewness by group.
- Run one-way ANOVA to test whether mean borrowing duration differs by membership type.
- Save charts, tables, and a readable report.

## Project Structure
```text
Day7_Library_Management_Exploratory_Statistics/
├── config.json
├── .env.example
├── data/library_borrowing.csv
├── docs/
│   ├── DESIGN_NOTES.md
│   └── Day7_Project_Documentation.docx
├── outputs/
│   ├── scatter_trend.png
│   ├── borrowing_days_boxplot.png
│   ├── group_statistics.csv
│   ├── anova_results.csv
│   └── analysis_report.txt
├── src/analysis.py
├── tests/test_analysis.py
├── run_analysis.py
├── requirements.txt
└── README.md
```

## Technologies
Python, Pandas, NumPy, Matplotlib, SciPy, unittest.

## Setup
```bash
python -m venv .venv
```
Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```
Install dependencies:
```bash
pip install -r requirements.txt
```

## Run the analysis
```bash
python run_analysis.py
```

Optional configuration override in PowerShell:
```powershell
$env:SIGNIFICANCE_LEVEL="0.01"
python run_analysis.py
```
The override is read from the environment; settings do not need to be edited in source code.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Analysis methodology
1. Load configuration and dataset.
2. Validate required columns, unique IDs, numeric values, month range, and valid borrowing measures.
3. Plot month versus books borrowed with a fitted linear trend.
4. Create a boxplot of borrowing days by membership type.
5. Calculate group statistics and skewness.
6. Run one-way ANOVA at the configured significance level.
7. Export charts and result files to `outputs/`.

## Statistical interpretation
- Scatter trend: visualizes the relationship between month and number of books borrowed.
- Boxplot: displays median, quartiles, spread, and potential outliers.
- Skewness: positive values indicate a longer right tail; negative values indicate a longer left tail.
- ANOVA: tests the null hypothesis that all configured membership groups have equal mean borrowing duration. If p-value is below alpha, reject the null hypothesis.

ANOVA assumptions include independent observations, approximate within-group normality, and similar group variances. A significant result does not reveal which groups differ; use a suitable post-hoc test for pairwise comparisons.

## Error handling and edge cases
The program checks missing or malformed configuration, invalid significance levels, absent columns, empty datasets, duplicate IDs, invalid or infinite numeric data, invalid month values, invalid borrowing values, blank membership labels, and groups with insufficient observations.

## Data
The included CSV is synthetic sample data for demonstration. Replace it with appropriately structured library records before using the analysis in a real setting.
