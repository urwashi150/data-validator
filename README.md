# Data Validation Tool

A Python-based data validation tool that reads CSV and XML files,
validates each record against configurable business rules, and
generates detailed reports flagging errors by row and field.

Built to demonstrate QA engineering and technical consulting skills
relevant to SaaS implementation environments.

---

## What It Does

- Validates CSV and XML data files against a defined rule set
- Checks for missing columns, null values, type errors, boundary
  violations, invalid formats, and disallowed values
- Reports each error by row number and field name
- Generates an HTML test report via pytest

---

## Validation Rules

| Field  | Rule                                      |
|--------|-------------------------------------------|
| id     | Integer, minimum value of 1               |
| name   | String, minimum 2 characters              |
| email  | Must contain @ and a valid domain         |
| age    | Integer, between 0 and 120                |
| status | One of: active, inactive, pending         |

---

## Test Coverage — 37 Tests

| Category              | Tests | What is covered                          |
|-----------------------|-------|------------------------------------------|
| CSV Happy Path        | 4     | Valid data passes all rules              |
| CSV Error Detection   | 6     | Each rule violation is caught correctly  |
| CSV Edge Cases        | 8     | Boundaries, empty files, missing files   |
| Email Validation      | 7     | Valid and invalid email formats          |
| Status Validation     | 6     | Valid values, case sensitivity, empty    |
| XML Happy Path        | 2     | Valid XML passes all checks              |
| XML Error Detection   | 4     | Missing fields, empty fields, bad syntax |

---

## Tech Stack

- Python 3.11
- pytest + pytest-html
- pandas
- xml.etree.ElementTree

---

## Project Structure
Data-validator/
├── src/
│   └── validator.py        # Core validation logic
├── test/
│   ├── conftest.py         # Shared pytest fixtures
│   ├── test_csv_happy_path.py
│   ├── test_csv_error_detection.py
│   ├── test_csv_edge_cases.py
│   ├── test_field_validation.py
│   └── test_xml.py         # 37 pytest test cases
├── data/
│   ├── sample_valid.csv
│   ├── sample_invalid.csv
│   └── sample.xml
├── reports/
│   └── report.html         # Generated test report
├── run.py
├── .gitignore
└── README.md

---

## How to Run

**Install dependencies:**
```bash
pip install pytest pytest-html pandas lxml
```

**Run the validator:**
```bash
python run.py
```

**Run the test suite:**
```bash
pytest test -v
```

**Generate HTML report:**
```bash
pytest test -v --html=reports/report.html --self-contained-html
```

---

## Key QA Concepts Demonstrated

- **Black box testing** — tests validate behavior from the outside
  without depending on internal implementation details
- **Boundary value analysis** — explicit tests for min/max edges
  (age 0, 120, -1, 121 — name length 1 vs 2)
- **Negative testing** — every rule has a corresponding failure case
- **Parametrized testing** — single test functions covering multiple
  input variations efficiently
- **Test fixtures** — reusable setup via pytest fixtures and tmp_path