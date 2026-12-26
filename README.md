# zippto-night-owl-analysis
Data analysis of Zippto's midnight-to-4 AM grocery delivery: data cleaning, unit economics, free-delivery experiment, dashboard and CFO memo.

# 🌙 Zippto Night Owl: does midnight delivery pay for itself?

Zippto launched 12 AM to 4 AM grocery delivery in 4 cities and made delivery free for a random half of users.
**CFO:** "Nights burn cash." **Growth:** "Nights build a habit."
This repo settles it with data, on about 340,000 raw orders over 16 weeks.

🔗 **Live dashboard:** https://zippto-night-owl-analysis-whgfxyykhkehc8chjr8dyq.streamlit.app/

📄 **Report** (CFO memo, 12 answers, experiment, AI judgment): [report.pdf](report.pdf)

## Decision

Stop free night delivery, pause night delivery in Hyderabad and Gurugram, and trial paid night delivery in Bengaluru and Mumbai.

## Key results (since 28 Sep 2026)

| | Night | Day |
|---|---|---|
| Share of orders | 16.9% | 83.1% |
| Average order value | ₹475 | ₹575 |
| On-time delivery | 80.3% | 66.6% |
| Refund rate | 2.72% | 1.81% |
| Margin per order (after night store cost) | **-₹21.5** | **+₹97.2** |

- A night order earns +₹48.7 before store cost, but **loses money once the night store cost is counted**.
- Free delivery lifted night orders per user by **14.9%**, but the lift faded from **36.6% in week 1 to about 0% by week 8**, and margin per user fell.

## What is in this repo

| Path | What it is |
|---|---|
| `day1_data_cleaning.ipynb` | Data understanding and cleaning |
| `day2_margin_and_questions.ipynb` | Margin, the 12 questions and the experiment |
| `app.py`, `app_data/` | Streamlit dashboard and its data |
| `report.pdf` | Final report and CFO memo |
| `questions.md` | The 12 business questions |

## Data problems found and fixed

| Problem | Rows | Fix |
|---|---|---|
| Duplicate order rows | 3,702 | Kept one row per `order_id` and `status` |
| 13 city spellings for 4 cities | 102,359 | Mapped to 4 names |
| `legacy_pos` timestamps in UTC | 102,224 | Converted to IST |
| Test orders | 900 | Removed |
| Refunds as negative rows (`-R` ids) | 10,005 | Linked back to the original order |
| Cancelled orders | 8,661 | Removed |

340,249 raw rows became **316,981 clean delivered orders**.

**Why the time zone fix matters:** the night window is 00:00 to 04:00 IST. Without converting UTC to IST, orders land in the wrong hour and sometimes the wrong date.

## How to run it

1. Download the dataset from the competition page and put the files in a folder named `data/`.
2. `pip install -r requirements.txt scipy ipykernel nbformat`
3. Open `day2_margin_and_questions.ipynb` and choose **Run All** (it runs the Day 1 notebook first).
4. `streamlit run app.py`

Tools: Python, SQL (DuckDB), Jupyter, Streamlit.