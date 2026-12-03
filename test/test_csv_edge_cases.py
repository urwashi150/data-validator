import pytest

from src.validator import validate_csv


class TestCSVEdgeCases:

    def test_empty_file_raises_value_error(self, empty_file):
        with pytest.raises(ValueError, match="empty"):
            validate_csv(empty_file)

    def test_file_not_found_raises_error(self):
        with pytest.raises(FileNotFoundError):
            validate_csv("data/does_not_exist.csv")

    def test_age_at_minimum_boundary_passes(self, tmp_path):
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,0,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_age_at_maximum_boundary_passes(self, tmp_path):
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,120,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_age_one_above_maximum_fails(self, tmp_path):
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,121,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1

    def test_age_one_below_minimum_fails(self, tmp_path):
        content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,-1,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1

    def test_name_at_minimum_length_passes(self, tmp_path):
        content = "id,name,email,age,status\n1,Lu,lucas@email.com,22,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 0

    def test_name_one_below_minimum_length_fails(self, tmp_path):
        content = "id,name,email,age,status\n1,L,lucas@email.com,22,active\n"
        f = tmp_path / "boundary.csv"
        f.write_text(content)
        result = validate_csv(str(f))
        assert len(result["errors"]) == 1
