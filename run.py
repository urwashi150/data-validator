from src.validator import validate_csv, validate_xml, generate_report

# Test CSV
result = validate_csv("data/sample_valid.csv")
generate_report(result, "sample_valid.csv")

result = validate_csv("data/sample_invalid.csv")
generate_report(result, "sample_invalid.csv")

# Test XML
result = validate_xml("data/sample.xml")
generate_report(result, "sample.xml")