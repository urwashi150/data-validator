import pytest

from src.validator import validate_csv


class TestEmailValidation:

    @pytest.mark.parametrize("email,should_pass", [
        ("lucas@email.com", True),
        ("user@domain.org", True),
        ("a@b.co", True),
        ("not-an-email", False),
        ("missing@dot", False),
        ("@nodomain.com", False),
        ("", False),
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
        ("active", True),
        ("inactive", True),
        ("pending", True),
        ("ACTIVE", False),
        ("deleted", False),
        ("", False),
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
