import pytest

from src.validator import validate_xml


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
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("name" in issue for issue in all_issues)

    def test_invalid_xml_catches_missing_field(self, invalid_xml):
        result = validate_xml(invalid_xml)
        all_issues = [issue for error in result["errors"] for issue in error["issues"]]
        assert any("missing" in issue for issue in all_issues)

    def test_malformed_xml_raises_value_error(self, malformed_xml):
        with pytest.raises(ValueError, match="Invalid XML"):
            validate_xml(malformed_xml)

    def test_file_not_found_raises_error(self):
        with pytest.raises(FileNotFoundError):
            validate_xml("data/does_not_exist.xml")
