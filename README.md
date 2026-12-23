# zippto-night-owl-analysis
Data analysis of Zippto's midnight-to-4 AM grocery delivery: data cleaning, unit economics, free-delivery experiment, dashboard and CFO memo.


# 🌙 Zippto Night Owl: does midnight delivery pay for itself?

Zippto launched 12 AM to 4 AM grocery delivery in 4 cities and made delivery free for a random half of users.
**CFO:** "Nights burn cash." **Growth:** "Nights build a habit."
This repo settles it with data, on about 340,000 raw orders over 16 weeks.

## The short answer (so far)

| | Night | Day |
|---|---|---|
| Orders since launch | 16.9% of all | 83.1% |
| Avg order value | ₹475 | ₹575 |
| On-time delivery | 80.3% | 66.6% |
| Margin per order (after night store cost) | **-₹21.5** | **+₹97.2** |

- Night orders earn money on each order (+₹48.7 before store cost) but **lose money once the fixed night store cost is counted**.
- Free delivery lifted night orders per user by **+14.9%**, but the lift faded from **+36.6% in week 1 to about 0% by week 8**, and it lowered margin per user.

## What is in this repo

| Path | What it is |
|---|---|
| `my-work/day1_cleaning.ipynb` | Data understanding and cleaning, step by step, with headings |
| `questions.md` | The 12 business questions and definitions |
| `.gitignore` | Keeps the raw dataset out of the repo |

Coming: unit economics notebook, experiment readout, dashboard link, report PDF, CFO memo.

## Data problems found and fixed

| Problem | Rows | Fix |
|---|---|---|
| Same order logged twice (app and legacy_pos) | 3,702 | Kept one row per `order_id` + `status` |
| 13 city spellings for 4 cities | 102,359 | Mapped with `lower()`, `trim()` and `CASE` |
| `legacy_pos` timestamps in UTC | 102,224 | Added 5h 30m to get IST |
| Test orders | 900 | Removed |
| Refunds as negative rows (`-R` ids) | 10,005 | Linked back to the original order |
| Cancelled orders | 8,661 | Removed |

340,249 raw rows became **316,981 clean delivered orders**.

**Why the time zone fix matters most:** the night window is 00:00 to 04:00 IST. Without converting UTC to IST, night orders land in the wrong hour and even the wrong date.

## How to run it

1. Download the dataset from the competition page and put the CSV files in a folder named `data/`.
2. `pip install duckdb pandas ipykernel`
3. Open `my-work/day1_cleaning.ipynb` and choose **Restart and Run All**.

Tools: Python, SQL (DuckDB), Jupyter.

## How AI was used

AI tools helped with writing and explaining the code. Every cleaning step was run, checked against the data and understood before being kept. A fuller note on where AI helped and where it was wrong will be in the report.
