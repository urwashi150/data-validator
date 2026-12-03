import os
import sys

import pytest


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture
def valid_csv(tmp_path):
    content = "id,name,email,age,status\n1,Lucas Flores,lucas@email.com,22,active\n2,Maria Garcia,maria@email.com,30,inactive\n"
    f = tmp_path / "valid.csv"
    f.write_text(content)
    return str(f)


@pytest.fixture
def invalid_csv(tmp_path):
    content = "id,name,email,age,status\n1,A,not-an-email,200,unknown\n2,,maria@email.com,30,inactive\n"
    f = tmp_path / "invalid.csv"
    f.write_text(content)
    return str(f)


@pytest.fixture
def missing_column_csv(tmp_path):
    content = "id,name,email,age\n1,Lucas,lucas@email.com,22\n"
    f = tmp_path / "missing_col.csv"
    f.write_text(content)
    return str(f)


@pytest.fixture
def empty_file(tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("")
    return str(f)


@pytest.fixture
def valid_xml(tmp_path):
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
    content = """<?xml version="1.0" encoding="UTF-8"?>
<records>
    <record>
        <id>1</id>
        <name>Lucas</name>
</records>"""
    f = tmp_path / "malformed.xml"
    f.write_text(content, encoding="utf-8")
    return str(f)
