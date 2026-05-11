import pytest
import os
import sys

# This tells Python where to find your src/ folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.validator import validate_csv, validate_xml, _validate_field


# ================================================================
#  FIXTURES
#  Fixtures are reusable setup helpers — pytest injects them
#  automatically into any test that lists them as a parameter.
#  In QA terms, this is your "test environment setup".
# ================================================================

@pytest.fixture
def valid_csv(tmp_path):
    """Creates a temporary valid CSV file for testing."""
    content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,22,active\n2,Maria Garcia,maria@email.com,30,inactive\n"
    f = tmp_path / "valid.csv"
    f.write_text(content)
    return str(f)

@pytest.fixture
def invalid_csv(tmp_path):
    """Creates a temporary CSV with multiple known errors."""
    content = "id,name,email,age,status\n1,A,not-an-email,200,unknown\n2,,maria@email.com,30,inactive\n"
    f = tmp_path / "invalid.csv"
    f.write_text(content)
    return str(f)

@pytest.fixture
def missing_column_csv(tmp_path):
    """CSV that is missing the 'status' column entirely."""
    content = "id,name,email,age\n1,Lucas,lucas@email.com,22\n"
    f = tmp_path / "missing_col.csv"
    f.write_text(content)
    return str(f)

@pytest.fixture
def empty_file(tmp_path):
    """A completely empty file."""
    f = tmp_path / "empty.csv"
    f.write_text("")
    return str(f)

@pytest.fixture
def valid_xml(tmp_path):
    """Creates a temporary valid XML file."""
    content = """<?xml version="1.0" encoding="UTF-8"?>
<records>
    <record>
        <id>1</id>
        <name>Lucas Flores</name>
        <email>lucas@email.com</email>
        <age>22</age>
        <status>active</status>
    </record>
</records>"""
    f = tmp_path / "valid.xml"
    f.write_text(content, encoding="utf-8")
    return str(f)

@pytest.fixture
def invalid_xml(tmp_path):
    """XML with a missing field and an empty field."""
    content = """<?xml version="1.0" encoding="UTF-8"?>
<records>
    <record>
        <id>1</id>
        <name></name>
        <email>lucas@email.com</email>
        <age>22</age>
        <status>active</status>
    </record>
    <record>
        <id>2</id>
        <email>maria@email.com</email>
        <age>30</age>
        <status>inactive</status>
    </record>
</records>"""
    f = tmp_path / "invalid.xml"
    f.write_text(content, encoding="utf-8")
    return str(f)

@pytest.fixture
def malformed_xml(tmp_path):
    """XML with broken syntax — missing closing tag."""
    content = """<?xml version="1.0" encoding="UTF-8"?>
<records>
    <record>
        <id>1</id>
        <name>Lucas</name>
</records>"""
    f = tmp_path / "malformed.xml"
    f.write_text(content, encoding="utf-8")
    return str(f)


# ================================================================
#  CSV TESTS — HAPPY PATH
#  These verify the system works correctly with good data.
#  In QA terms: "positive test cases"
# ================================================================

class TestCSVHappyPath:

    def test_valid_csv_returns_correct_total(self, valid_csv):
        result = validate_csv(valid_csv)
        assert result["total_rows"] == 2

    def test_valid_csv_all_rows_pass(self, valid_csv):
        result = validate_csv(valid_csv)
        assert len(result["errors"]) == 0

    def test_valid_csv_passed_list_contains_all_rows(self, valid_csv):
        result = validate_csv(valid_csv)
        assert len(result["passed"]) == 2

    def test_valid_csv_result_has_required_keys(self, valid_csv):
        result = validate_csv(valid_csv)
        assert "total_rows" in result
        assert "passed" in result
        assert "errors" in result


# ================================================================
#  CSV TESTS — ERROR DETECTION
#  These verify the validator correctly catches bad data.
#  In QA terms: "negative test cases"
# ================================================================

class TestCSVErrorDetection:

    def test_invalid_csv_detects_errors(self, invalid_csv):
        result = validate_csv(invalid_csv)
        assert len(result["errors"]) > 0

    def test_invalid_csv_catches_bad_email(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("email" in issue for issue in all_issues)

    def test_invalid_csv_catches_age_over_maximum(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("exceeds maximum" in issue for issue in all_issues)

    def test_invalid_csv_catches_invalid_status(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("status" in issue for issue in all_issues)

    def test_invalid_csv_catches_null_name(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("missing or null" in issue for issue in all_issues)

    def test_missing_column_raises_value_error(self, missing_column_csv):
        with pytest.raises(ValueError, match="Missing required columns"):
            validate_csv(missing_column_csv)


# ================================================================
#  CSV TESTS — EDGE CASES
#  Boundaries and unusual inputs that could slip past basic checks.
#  In QA terms: "boundary value analysis"
# ================================================================

class TestCSVEdgeCases:

    def test_empty_file_raises_value_error(self, empty_file):
        with pytest.raises(ValueError, match="empty"):
            validate_csv(empty_file)

    def test_file_not_found_raises_error(self):
        with pytest.raises(FileNotFoundError):
            validate_csv("data/does_not_exist.csv")

    def test_age_at_minimum_boundary_passes(self, tmp_path):
        """Age = 0 is the minimum allowed value — must pass."""
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,0,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_age_at_maximum_boundary_passes(self, tmp_path):
        """Age = 120 is the maximum allowed value — must pass."""
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,120,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_age_one_above_maximum_fails(self, tmp_path):
        """Age = 121 is one above maximum — must fail."""
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,121,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1

    def test_age_one_below_minimum_fails(self, tmp_path):
        """Age = -1 is one below minimum — must fail."""
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,-1,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1

    def test_name_at_minimum_length_passes(self, tmp_path):
        """Name with exactly 2 chars is the minimum — must pass."""
        content = "id,name,email,age,status\n1,Lu,lucas@email.com,22,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_name_one_below_minimum_length_fails(self, tmp_path):
        """Name with 1 char is below minimum — must fail."""
        content = "id,name,email,age,status\n1,L,lucas@email.com,22,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1


# ================================================================
#  PARAMETRIZED TESTS — EMAIL VALIDATION
#  One test function, many inputs. This is the most powerful
#  pytest pattern for data validation work.
# ================================================================

class TestEmailValidation:

    @pytest.mark.parametrize("email,should_pass", [
        ("lucas@email.com",      True),   # valid
        ("user@domain.org",      True),   # valid different TLD
        ("a@b.co",               True),   # valid short
        ("not-an-email",         False),  # missing @ and dot
        ("missing@dot",          False),  # missing dot after @
        ("@nodomain.com",        False),  # missing local part
        ("",                     False),  # empty string
    ])
    def test_email_field_validation(self, email, should_pass, tmp_path):
        content = f"id,name,email,age,status\n1,Lucas Flores,{email},22,active\n"
        f = tmp_path / "email_test.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        if should_pass:
            assert len(result["errors"]) == 0, f"Expected {email} to pass but it failed"
        else:
            assert len(result["errors"]) > 0, f"Expected {email} to fail but it passed"

    @pytest.mark.parametrize("status,should_pass", [
        ("active",   True),
        ("inactive", True),
        ("pending",  True),
        ("ACTIVE",   False),  # case sensitive
        ("deleted",  False),  # not in allowed list
        ("",         False),  # empty
    ])
    def test_status_field_validation(self, status, should_pass, tmp_path):
        content = f"id,name,email,age,status\n1,Lucas Flores,lucas@email.com,22,{status}\n"
        f = tmp_path / "status_test.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        if should_pass:
            assert len(result["errors"]) == 0
        else:
            assert len(result["errors"]) > 0


# ================================================================
#  XML TESTS
# ================================================================

class TestXMLHappyPath:

    def test_valid_xml_passes_all_records(self, valid_xml):
        result = validate_xml(valid_xml)
        assert len(result["errors"]) == 0

    def test_valid_xml_correct_total(self, valid_xml):
        result = validate_xml(valid_xml)
        assert result["total_rows"] == 1


class TestXMLErrorDetection:

    def test_invalid_xml_catches_empty_name(self, invalid_xml):
        result = validate_xml(invalid_xml)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("name" in issue for issue in all_issues)

    def test_invalid_xml_catches_missing_field(self, invalid_xml):
        result = validate_xml(invalid_xml)
        all_issues = [i for e in result["errors"] for i in e["issues"]]
        assert any("missing" in issue for issue in all_issues)

    def test_malformed_xml_raises_value_error(self, malformed_xml):
        with pytest.raises(ValueError, match="Invalid XML"):
            validate_xml(malformed_xml)

    def test_file_not_found_raises_error(self):
        with pytest.raises(FileNotFoundError):
            validate_xml("data/does_not_exist.xml")