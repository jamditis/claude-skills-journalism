## Data cleaning and preparation

### Common data problems

Clean one column at a time, keep the original column, and count what changed. Do not drop rows inside a cleaning chain: exclusions are reporting decisions that belong in the methodology.

```python
import pandas as pd
from rapidfuzz import fuzz, process


def standardize_name(name) -> str | None:
    """'SMITH, John ' and 'john  smith' both become 'JOHN SMITH'."""
    if pd.isna(name):
        return None
    name = " ".join(str(name).split()).upper()
    if "," in name:  # LAST, FIRST
        last, first = name.split(",", 1)
        name = f"{first.strip()} {last.strip()}".strip()
    return name


def parse_date(value) -> pd.Timestamp:
    """Accept only listed formats. Anything else stays missing for review."""
    if pd.isna(value):
        return pd.NaT
    # 03/04/2024 is ambiguous. Confirm month-first or day-first with the source.
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%B %d, %Y", "%d-%b-%y"):
        try:
            return pd.to_datetime(value, format=fmt)
        except ValueError:
            continue
    return pd.NaT


def flag_outliers(series: pd.Series, k: float = 1.5) -> pd.Series:
    """Mark values far outside the middle half. Flags to check, not errors to delete."""
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    return (series < q1 - k * (q3 - q1)) | (series > q3 + k * (q3 - q1))


def similar_names(names: pd.Series, threshold: int = 90) -> pd.DataFrame:
    """Pairs of names that may be the same. A person decides."""
    unique = sorted(names.dropna().unique())
    pairs = [
        (name, match, round(score))
        for i, name in enumerate(unique)
        for match, score, _ in process.extract(
            name, unique[i + 1:], scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold, limit=None)
    ]
    return pd.DataFrame(pairs, columns=["name", "possible_match", "score"])


# Read IDs, ZIP codes, and phone numbers as text to keep leading zeros.
raw = pd.read_csv("data/raw/payments.csv", dtype={"zip": str, "vendor_id": str})

clean = raw.assign(
    amount_clean=pd.to_numeric(raw["amount"].astype(str).str.replace(r"[$,]", "", regex=True),
                               errors="coerce"),
    name_clean=raw["name"].map(standardize_name),
    date_clean=raw["date"].map(parse_date),
)
clean["amount_outlier"] = flag_outliers(clean["amount_clean"])

# Every value that failed to convert needs a look before you go on.
for column in ("amount", "date"):
    failed = clean[clean[column].notna() & clean[f"{column}_clean"].isna()]
    print(f"{column}: {len(failed)} values did not convert")
    print(failed[column].unique()[:20])

print("Exact duplicate rows:", raw.duplicated().sum())
print(similar_names(clean["name_clean"]))
```

A duplicate row can be a real second payment. Ask the agency what one row means before you remove any.

### Data validation checklist

```markdown
## Pre-analysis data validation

### Structural checks
- [ ] Row count matches expected
- [ ] Column count and names correct
- [ ] Data types appropriate
- [ ] No unexpected null columns

### Content checks
- [ ] Date ranges make sense
- [ ] Numeric values within expected bounds
- [ ] Categorical values match expected options
- [ ] Geographic data resolves correctly
- [ ] IDs are unique where expected

### Consistency checks
- [ ] Totals add up to expected values
- [ ] Cross-tabulations balance
- [ ] Related fields are consistent
- [ ] Time series is continuous

### Source verification
- [ ] Can trace back to original source
- [ ] Methodology documented
- [ ] Known limitations noted
- [ ] Update frequency understood
```

## AI-assisted analysis: cautions

AI tools can speed up exploration, code generation, and pattern surfacing, but they have specific failure modes that journalists must guard against. Two well-known cases show people relying on invented output. In *Mata v. Avianca* (2023), a federal court fined lawyers $5,000 over fake case citations. In [*Moffatt v. Air Canada*](https://decisions.civilresolutionbc.ca/crt/crtd/en/525448/1/document.do) (2024), a tribunal in British Columbia found the airline liable for negligent misrepresentation after its chatbot gave a wrong refund policy.

### What LLMs reliably get wrong

- **Calculations at scale**, A model may produce a confident-looking sum, percentage, or rate that is wrong. Re-run any LLM-produced number in pandas, SQL, or R yourself before publishing.
- **Source citations**, Models hallucinate plausible URLs, paper titles, dataset names, and FOIA exemptions that don't exist. Verify every cited source by visiting it.
- **Dataset columns**, When asked to describe a dataset's structure, an LLM may invent columns that aren't there. Cross-check against the actual schema (`df.dtypes`, `df.columns.tolist()`).
- **Statistical reasoning**, LLMs confuse correlation with causation, conflate sample statistics with population parameters, and misapply tests. Treat any analytical claim as a hypothesis to verify, not a finding.

### Methodology disclosure

When AI was used in any stage (data cleaning, analysis, visualization, drafting), disclose it in the methodology box. Editors and readers need to know which steps had a human in the loop and which were automated.

- State the tool and version (e.g., "We used [tool and exact model version] to draft the cleaning pipeline; the code was reviewed and run by [reporter]").
- State what was verified (e.g., "All numerical results were re-computed in pandas; all source citations were independently confirmed").
- State what was not verified (if relevant).

### Reproducibility

When using AI to generate analysis code, save the prompt, the model name, and the version alongside the code. AI-generated code is part of your methodology and should be reproducible by another reporter on the same data.
