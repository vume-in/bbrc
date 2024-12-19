import csv
import re

def parse_code_name(field):
    # This regex captures something like [020] followed by spaces and a name.
    # It extracts "020" and then "AB Bank" from "[020]  AB Bank".
    pattern = r'^\[(\d+)\]\s*(.*)$'
    match = re.match(pattern, field.strip())
    if match:
        code = match.group(1)
        name = match.group(2).strip()
        return code, name
    return "", field.strip()

input_file = 'bank_routing_codes.csv'
output_file = 'bank_routing_codes_names.csv'

with open(input_file, 'r', encoding='utf-8') as infile, open(output_file, 'w', newline='', encoding='utf-8') as outfile:
    reader = csv.reader(infile)
    writer = csv.writer(outfile)
    
    # Read the header from the original file
    header = next(reader)  # e.g. ["BanksCodes & Names", "DistrictsCodes & Names", "BranchesCodes & Names", "RoutingNumbers"]
    
    # Write new header
    writer.writerow(['BankCode','BankName','DistrictCode','DistrictName','BranchCode','BranchName','RoutingNumber'])
    
    for row in reader:
        if len(row) < 4:
            continue
        
        bank_field = row[0]
        district_field = row[1]
        branch_field = row[2]
        routing_number = row[3].strip()
        
        bank_code, bank_name = parse_code_name(bank_field)
        district_code, district_name = parse_code_name(district_field)
        branch_code, branch_name = parse_code_name(branch_field)
        
        writer.writerow([bank_code, bank_name, district_code, district_name, branch_code, branch_name, routing_number])
