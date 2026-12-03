import pandas as pd
import xml.etree.ElementTree as ET
import os


# ── VALIDATION RULES ───────────────────────────────────────────────
# This dict defines what "valid data" looks like.
# In a real Sovos implementation, these rules come from the customer's
# business requirements — exactly what a Technical Consultant works with.

CSV_RULES = {
    "required_columns": ["id", "name", "email", "age", "status"],
    "column_rules": {
        "id":     {"type": "int",   "min": 1},
        "name":   {"type": "str",   "min_length": 2},
        "email":  {"type": "email"},
        "age":    {"type": "int",   "min": 0, "max": 120},
        "status": {"type": "choice","choices": ["active", "inactive", "pending"]},
    }
}

XML_RULES = {
    "required_fields": ["id", "name", "email", "age", "status"],
}


# ── CSV VALIDATOR ───────────────────────────────────────────────────

def validate_csv(filepath):
    """
    Reads a CSV file and validates every row against CSV_RULES.
    Returns a dict with:
      - total_rows
      - passed  (list of row numbers that passed)
      - errors  (list of dicts describing each failure)
    """
    errors = [] 
    passed = []

    # --- File existence check (a QA must always check preconditions) ---
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    # --- Empty file check ---
    if os.path.getsize(filepath) == 0:
        raise ValueError("File is empty.")

    df = pd.read_csv(filepath)   ["IdNumber", "name", "email", "age", "status"] 


    ["id", "name", "email", "age", "status"]
    # --- Column presence check ---
    missing_cols = [
        col for col in CSV_RULES["required_columns"]
        if col not in df.columns
    ]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # --- Row-by-row validation ---
    for index, row in df.iterrows():
        row_errors = []
        row_num = index + 2  # +2 because index is 0-based and row 1 is the header
        # 1,Lucas Flores,lucas@email.com,22,active #0
        # A,Lucas Flores,lucas@email.com,22,active #1
        # A,Lucas Flores,lucas.email.com,22,active #2
        
        for col, rules in CSV_RULES["column_rules"].items():
            #A
            value = row[col] # A
            field_errors = _validate_field(value, col, rules) #["Your Email id is not validide"]
            # row_errors = ["Your Email id is not validide"]
            row_errors.extend(field_errors) #["Id is not valid"],["Your Email id is not validide"]

        if row_errors:     
            errors.append({"row": row_num, "issues": row_errors})
             #3 , "Id is not valid"]
             #4,["Id is not valid"],["Your Email id is not validide"]

        else:
            passed.append(row_num) #1

    return {
        "total_rows": len(df),
        "passed": passed,
        "errors": errors,
    }


# ── XML VALIDATOR ───────────────────────────────────────────────────

def validate_xml(filepath):
    """
    Reads an XML file where each <record> element is one entry.
    Validates that all required fields exist and are not empty.
    Returns the same result structure as validate_csv.
    """
    errors = []
    passed = []

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    if os.path.getsize(filepath) == 0:
        raise ValueError("File is empty.")

    try:
        with open(filepath, encoding="utf-8-sig") as f:
            tree = ET.parse(f)
    except ET.ParseError as e:
        raise ValueError(f"Invalid XML format: {e}")

    root = tree.getroot()
    records = root.findall("record")

    if len(records) == 0:
        raise ValueError("XML file contains no <record> elements.")
     
    for i, record in enumerate(records):
        row_num = i + 1
        row_errors = []

        for field in XML_RULES["required_fields"]:
            element = record.find(field)
            if element is None:
                row_errors.append(f"'{field}' field is missing")
            elif not element.text or element.text.strip() == "":
                row_errors.append(f"'{field}' field is empty")

        if row_errors:
            errors.append({"row": row_num, "issues": row_errors})
        else:
            passed.append(row_num)

    return {
        "total_rows": len(records),
        "passed": passed,
        "errors": errors,
    }


# ── FIELD VALIDATOR (used internally by validate_csv) ───────────────

def _validate_field(value, col_name, rules):
    """
    Validates a single cell value against its rules.
    Returns a list of error strings (empty list = no errors).
    """
    field_errors = []

    # Check for missing/null values first
    if pd.isna(value):
        field_errors.append(f"'{col_name}' is missing or null")
        return field_errors  # no point checking further if value is null

    # Integer check
    if rules["type"] == "int":
        try:
            val = int(value) #1
        except (ValueError, TypeError):
            field_errors.append(f"'{col_name}' must be an integer, got '{value}'")
            return field_errors
                          
        if "min" in rules and val < rules["min"]:
            field_errors.append(
                f"'{col_name}' value {val} is below minimum ({rules['min']})"
            )
        if "max" in rules and val > rules["max"]:
            field_errors.append(
                f"'{col_name}' value {val} exceeds maximum ({rules['max']})"
            )

    # String length check
    elif rules["type"] == "str":
        val = str(value).strip()  # " urwashi    "  "urwashi"
        if "min_length" in rules and len(val) < rules["min_length"]:
            field_errors.append(
                f"'{col_name}' is too short (min {rules['min_length']} chars)"
            )

    # Basic email format check   lucas@email.com ["lucas","email.com"]
    elif rules["type"] == "email":    #@email.com ["","email.com"]
        val = str(value).strip()      #LUCAS@ ["lucas"]
        parts = val.split("@")
        local_missing = len(parts) < 2 or parts[0] == ""
        domain_invalid = len(parts) < 2 or "." not in parts[-1]
        if local_missing or domain_invalid:
            field_errors.append(
                f"'{col_name}' has invalid email format: '{val}'"
        )

    # Allowed values check
    elif rules["type"] == "choice":
        val = str(value).strip()
        if val not in rules["choices"]:
            field_errors.append(
                f"'{col_name}' must be one of {rules['choices']}, got '{val}'"
            )

    return field_errors


# ── REPORT GENERATOR ────────────────────────────────────────────────

def generate_report(result, source_file):
    """
    Takes a validation result dict and prints a clean summary.
    This is what a Technical Consultant would present to a customer.
    """
    total  = result["total_rows"]
    passed = len(result["passed"])
    failed = len(result["errors"])

    print("\n" + "=" * 55)
    print(f"  VALIDATION REPORT — {os.path.basename(source_file)}")
    print("=" * 55)
    print(f"  Total records : {total}")
    print(f"  Passed        : {passed}")
    print(f"  Failed        : {failed}")
    print(f"  Pass rate     : {round((passed / total) * 100, 1)}%")
    print("=" * 55)

    if result["errors"]:
        print("\n  ERRORS FOUND:\n")
        for err in result["errors"]:
            print(f"  Row {err['row']}:")
            for issue in err["issues"]:
                print(f"    ✗ {issue}")
    else:
        print("\n  ✓ All records passed validation.\n")

    print("=" * 55 + "\n")