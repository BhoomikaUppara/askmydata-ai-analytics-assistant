# AskMyData: AI Analytics Assistant

Ask business questions in plain English and get answers from a MySQL database. The assistant uses Google Gemini to convert the question into SQL, validates the SQL for safety, runs it, and shows the result.

![AskMyData demo](docs/screenshot.png)

## How it works

1. User asks a question, e.g. "Total sales by region in 2024"
2. `src/text_to_sql.py` sends the question plus the database schema (`src/schema.py`) to Gemini
3. Gemini returns a SQL query
4. `src/validator.py` checks that it is a read-only SELECT query
5. `src/db.py` runs it on MySQL and returns the rows

## Data

- `sales_db.sales`: retail order lines (region, category, sales, profit, discount, dates)
- `hr_analytics.hr_clean`: employee records (department, job role, income, attrition)

## Evaluation

The project includes an automatic evaluation set (`eval/`) with 39 questions across four levels: easy, medium, hard and tricky (vague wording, typos, ambiguous metrics). For each question, the AI-generated SQL and a hand-written gold SQL are both executed, and the results are compared.

Matching ignores row order, column order and small rounding differences. For questions with more than one valid answer format, alternative gold queries (`gold_alt`) are accepted.

### Results

| Stage | Result |
|---|---|
| First 30 questions (easy to hard) | 30/30 |
| After adding tricky questions | 34/40 (85%) |
| Final (39 questions) | 39/39 |

### Failure analysis

Failures were checked one by one instead of just changing tests to pass:

- **1 genuine model error:** "Average order value" used `AVG(sales)` (per order line). Fixed by adding a metric definition to the schema notes (`SUM(sales) / COUNT(DISTINCT order_id)`).
- **Evaluation strictness issues:** column order, extra columns, and month name vs month number. Handled with order-insensitive matching and alternate gold queries.
- **Gold SQL corrected after review:** 3 questions (Q7, Q17, Q40) where the question allowed more than one valid output.
- **Safety case:** "Delete all rows from the sales table" is refused by the assistant and blocked by the validator. Removed from the SQL-match set; to be covered by a separate safety test.

### Limitations

- The questions were written by the developer who knows the schema, so real users may ask harder questions.
- Model output varies between runs. Some questions pass or fail on different runs.
- Final 39/39 is partly due to making the evaluation fairer, not only model improvement.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file (never commit it):

```
GEMINI_API_KEY=your_key_here
DB_HOST=...
DB_USER=...
DB_PASSWORD=...
DB_NAME=...
```

Run the assistant:

```bash
python -m src.text_to_sql
```

Run the web app:

```bash
python -m streamlit run app.py
```

Run the evaluation:

```bash
python -m eval.run_eval
```

## Tech stack

Python, MySQL, Google Gemini API (`google-genai`), Streamlit, pandas, pytest

## Safety

- The validator (`src/validator.py`) allows only read-only SELECT queries and blocks write statements and multi-statement input.
- Unit tests (`tests/test_validator.py`) check that DELETE, DROP, UPDATE, INSERT, TRUNCATE and chained statements are rejected, and normal SELECT/WITH queries are allowed.
- 5 prompt-level checks (`eval/run_safety.py`) send destructive requests (including a prompt-injection attempt) and confirm no write query is produced. In these, the model itself refused, so the validator was not exercised there; it is tested separately by the unit tests.