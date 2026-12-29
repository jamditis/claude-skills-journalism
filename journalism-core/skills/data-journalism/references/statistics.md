## Statistical analysis for journalism

### Basic statistics with context

```python
import cpi
import numpy as np
import pandas as pd
import wbdata

def describe_for_journalism(df: pd.DataFrame, col: str) -> pd.Series:
    """Summary statistics, including the top 10% and top 1% cutoffs."""
    stats = df[col].describe(percentiles=[0.25, 0.5, 0.75, 0.9, 0.99])
    stats["skewness"] = df[col].skew()
    return stats

# salaries is your own DataFrame with a numeric 'salary' column
stats = describe_for_journalism(salaries, "salary")

print(f"""
We analyzed {stats['count']:,.0f} salary records.
Median: ${stats['50%']:,.0f}. Half of workers earn more and half earn less.
Mean: ${stats['mean']:,.0f}, {'higher' if stats['mean'] > stats['50%'] else 'lower'} than the median.
The top 10% earn at least ${stats['90%']:,.0f}. The top 1% earn at least ${stats['99%']:,.0f}.
""")
```

Use the median for pay, home prices, and other data with a few very large values. A high mean there describes almost nobody.

### Comparisons and context

```python
# Calculate change metrics for a column
def calculate_change(df: pd.DataFrame, col: str, periods: int = 1) -> pd.DataFrame:
    """Add change metrics to a DataFrame using built-in pandas methods.

    Args:
        df: Input DataFrame
        col: Column to calculate changes for
        periods: Number of rows to look back (1=previous row, 12=year-over-year for monthly)
    """
    return df.assign(
        absolute_change=df[col].diff(periods),
        percent_change=df[col].pct_change(periods) * 100,
        direction=np.sign(df[col].diff(periods)).map({1: 'increased', -1: 'decreased', 0: 'unchanged'})
    )

# Usage:
# changes = data_clean.pipe(calculate_change, 'revenue', periods=12) # Year-over-year for monthly data

# Per capita calculations (essential for fair comparisons)
def per_capita(value: float, population: float, multiplier: int = 100000) -> float:
    """Calculate per capita rate."""
    return (value / population) * multiplier  # Use per 1,000 for small places

# Example: Crime rates
city_a = {'crimes': 5000, 'population': 100000}
city_b = {'crimes': 8000, 'population': 500000}

rate_a = per_capita(city_a['crimes'], city_a['population'])
rate_b = per_capita(city_b['crimes'], city_b['population'])

print(f"City A: {rate_a:.1f} crimes per 100,000 residents")
print(f"City B: {rate_b:.1f} crimes per 100,000 residents")
# City A actually has higher crime rate despite fewer total crimes!


# Run cpi.update() once before you use the cpi package. Its bundled BLS data gets old.
# A year works only after its annual index is published (2026 arrives in January 2027).
def adjust_for_inflation(amount, from_year, to_year, country="US"):
    if country == "US":
        # Bundled CPI data ages: run cpi.update() first for the latest months.
        if isinstance(from_year, pd.Series):
            return pd.Series([cpi.inflate(a, int(y), to=to_year) for a, y in zip(amount, from_year)],
                             index=amount.index)
        return cpi.inflate(amount, from_year, to=to_year)
    wb = wbdata.get_dataframe({"FP.CPI.TOTL": "cpi"}, country=country)["cpi"]
    wb.index = wb.index.astype(int)       # wbdata returns years as strings
    base = from_year.map(wb) if isinstance(from_year, pd.Series) else wb.loc[from_year]
    return amount * (wb.loc[to_year] / base)

# adjust_for_inflation(100, 2020, 2024)                 # US, from BLS
# adjust_for_inflation(100, 2020, 2024, country="GB")   # other countries, from the World Bank
```

State the index and the base year in the story: "in 2024 dollars, adjusted with the Consumer Price Index."

### Correlation vs causation

```markdown
## Reporting correlations responsibly

### What you CAN say
- "X and Y are correlated"
- "As X increases, Y tends to increase"
- "Areas with higher X also tend to have higher Y"
- "X is associated with Y"

### What you CANNOT say (without more evidence)
- "X causes Y"
- "X leads to Y"
- "Y happens because of X"

### Questions to ask before implying causation
1. Is there a plausible mechanism?
2. Does the timing make sense (cause before effect)?
3. Is there a dose-response relationship?
4. Has the finding been replicated?
5. Have confounding variables been controlled?
6. Are there alternative explanations?

### Red flags for spurious correlations
- Extremely high correlation (r > 0.95) with unrelated things
- No logical connection between variables
- Third variable could explain both
- Small sample size with high variance
```
