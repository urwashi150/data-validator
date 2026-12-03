import pytest

from src.validator import validate_csv


class TestCSVErrorDetection:

    def test_invalid_csv_detects_errors(self, invalid_csv):
        result = validate_csv(invalid_csv)
        assert len(result["errors"]) > 0

    def test_invalid_csv_catches_bad_email(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("email" in issue for issue in all_issues)

    def test_invalid_csv_catches_age_over_maximum(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("exceeds maximum" in issue for issue in all_issues)

    def test_invalid_csv_catches_invalid_status(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("status" in issue for issue in all_issues)

    def test_invalid_csv_catches_null_name(self, invalid_csv):
        result = validate_csv(invalid_csv)
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("missing or null" in issue for issue in all_issues)

    def test_missing_column_raises_value_error(self, missing_column_csv):
        with pytest.raises(ValueError, match="Missing required columns"):
            validate_csv(missing_column_csv)
