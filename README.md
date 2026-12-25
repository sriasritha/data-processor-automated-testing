# Data Processor & Automated Testing Tool

A full-stack web application that processes CSV files, analyses data quality,
and runs 10 automated tests — built with Python Flask, Pandas, and Pytest.

## Features
- Upload any CSV file via drag & drop or file browser
- Automatic data processing with Pandas
- 10 automated data quality checks
- Visual test report (Pass/Fail per check with progress bar)
- Charts: Pie chart (pass/fail) + Bar chart (missing values)
- Numeric column statistics (mean, min, max, nulls)
- Data preview (first 10 rows)

## Tech Stack
| Layer    | Technology          |
|----------|---------------------|
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Backend  | Python Flask        |
| Data     | Pandas              |
| Testing  | Pytest              |

## Project Structure
```
data_processor/
├── app.py               # Flask routes
├── data_checks.py       # 10 automated data quality checks
├── requirements.txt
├── sample_data.csv      # Test CSV file
├── tests/
│   └── test_data_checks.py   # Pytest test suite (16 tests)
├── static/
│   ├── css/style.css
│   └── js/main.js / results.js
└── templates/
    ├── index.html
    └── results.html
```

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python3 app.py

# 3. Open browser
http://127.0.0.1:5000

# 4. Run tests
python3 -m pytest tests/ -v
```

## Automated Checks
1. Dataset Not Empty
2. No Fully Empty Columns
3. Missing Values < 20%
4. No Duplicate Rows
5. Clean Column Names
6. No Negative Values in Numeric Columns
7. Consistent Data Types
8. Has Numeric Columns
9. Sufficient Data Rows
10. No Constant Columns
