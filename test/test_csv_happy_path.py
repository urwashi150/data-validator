from src.validator import validate_csv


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
