# Design Notes

## Goal
Analyze library borrowing patterns with reproducible statistical outputs.

## Data model
One row represents one borrowing record. `record_id` is a unique identifier; `month` is 1–12; `membership_type` is the grouping variable; `books_borrowed` and `borrowing_days` are numeric measures.

## Design choices
- Settings are stored in `config.json`; `SIGNIFICANCE_LEVEL` can override the configured alpha.
- Input validation runs before plotting or statistical tests.
- Scatter plot uses month against books borrowed and adds a least-squares trend line.
- Boxplots compare borrowing duration across membership types.
- Skewness is calculated per group to describe asymmetry.
- One-way ANOVA compares mean borrowing duration across the configured membership groups.

## Statistical assumptions and limitations
One-way ANOVA assumes independent observations, approximately normal residuals within groups, and reasonably similar group variances. Review these assumptions before drawing conclusions. A significant ANOVA only indicates that at least one mean differs; a post-hoc test is needed to locate the differences. The included data is synthetic and intended for learning, not operational library decisions.

## Error handling and edge cases
The program reports missing config/data files, invalid JSON, invalid alpha, missing columns, empty input, duplicate IDs, invalid numeric values, out-of-range months, non-positive borrowing duration, blank categories, and groups with fewer than two observations.
