# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///

import csv
import re

INPUT_FILE = "bank_routing_codes.csv"
OUTPUT_FILE = "bank_routing_codes_names.csv"
CODE_AND_NAME_RE = r"^\[(\d+)\]\s*(.*)$"


def parse_code_and_name(value: str) -> tuple[str, str]:
    """Extracts the code and name from the value
    
    i.e. "[020] AB Bank" -> "020", "AB Bank"
    
        Args:
            value: is where you want to extract the code and name from
                following the form \"[<code>] <name>\"
        Returns:
            a tuple containing the bank code and name
    """
    match = re.match(CODE_AND_NAME_RE, value.strip())
    if match:
        code = match.group(1)
        name = match.group(2).strip()
        return code, name
    return "", value.strip()


if __name__ == "__main__":
    with (
        open(INPUT_FILE, "r", encoding="utf-8") as infile,
        open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as outfile,
    ):
        reader = csv.reader(infile)
        writer = csv.writer(outfile)

        # Read the header from the original file
        header = next(
            reader
        )  # e.g. ["BanksCodes & Names", "DistrictsCodes & Names", "BranchesCodes & Names", "RoutingNumbers"]

        # Write new header
        writer.writerow(
            [
                "BankCode",
                "BankName",
                "DistrictCode",
                "DistrictName",
                "BranchCode",
                "BranchName",
                "RoutingNumber",
            ]
        )

        for row in reader:
            if len(row) < 4:
                continue

            bank_field = row[0]
            district_field = row[1]
            branch_field = row[2]
            routing_number = row[3].strip()

            bank_code, bank_name = parse_code_and_name(bank_field)
            district_code, district_name = parse_code_and_name(district_field)
            branch_code, branch_name = parse_code_and_name(branch_field)

            writer.writerow(
                [
                    bank_code,
                    bank_name,
                    district_code,
                    district_name,
                    branch_code,
                    branch_name,
                    routing_number,
                ]
            )
