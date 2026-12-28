# index-membership-benchmark

Data and code for Kim, E. *The Role of the Top Group in Long-Term Index Membership: Evidence From the S&P 500 and the FTSE 350*.

## Data

- `sp500_coded.csv`: yearly membership of all S&P 500 companies, with ID numbers in place of names (S001 to S832; 2 = S&P 100, 1 = other 400, 0 = not in the index)
- `ftse350_coded.csv`: the same for the FTSE 350 (F001 to F714; 2 = FTSE 100, 1 = other 250, 0 = not in the index)
- `sp500_duplicates.csv`: IDs that refer to the same company
- `sp100_sources.csv`: public announcements used to check departures from the S&P 100

## Run

```
pip install -r requirements.txt
python scripts/tables.py
python scripts/robustness.py
python scripts/later_checks.py
python scripts/figures.py
```

This produces Tables 1, 3, 4, and 5 and both figures in `results/`. `robustness.py` prints Table 6, and `later_checks.py` prints Tables 7 and 8. Company names are not included. The license covers the code only.
