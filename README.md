# index-membership-benchmark

Data and code for Kim, E. *A Hierarchy-Aware Benchmark for Long-Term Index Membership: Evidence From the S&P 500 and the FTSE 350*.

## Data

- `sp500_yearly_counts.csv`: number of S&P 500 companies that moved, left, or stayed each year (top = S&P 100, lower = other 400)
- `sp500_sample.csv`: 20 companies from the full S&P 500 file, as an example (2 = S&P 100, 1 = other 400, 0 = not in the index)
- `sp100_departures.csv`: sources for companies that left the S&P 100
- `ftse_changes.txt`: companies added to and removed from the FTSE 100 and FTSE 250, 2009–2025

## Run

```
pip install -r requirements.txt
python scripts/tables.py
python scripts/figures.py
```

This produces Tables 1, 3, 4, and 5 and both figures in `results/`. The full S&P 500 file is not included.
