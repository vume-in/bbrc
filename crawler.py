import requests
from bs4 import BeautifulSoup
import csv

def get_routing_table(url):
    """
    Given a URL to a page with a routing table,
    this function returns a list of rows,
    where each row is a list of cell texts.
    """
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')

    # Find the table by a distinctive selector
    table = soup.find('table', class_='table table-striped')
    print(table)
    if not table:
        return []

    rows = []
    # Thead for headers (if available)
    thead = table.find('thead')
    if thead:
        headers = [th.get_text(strip=True) for th in thead.find_all('th')]
    else:
        # If there's no thead, maybe the first row is headers
        first_tr = table.find('tr')
        headers = [th.get_text(strip=True) for th in first_tr.find_all('th')]

    # Tbody for data rows
    tbody = table.find('tbody')
    if not tbody:
        # Sometimes data rows could be directly under table if no tbody
        data_rows = table.find_all('tr')[1:] if thead else table.find_all('tr')
    else:
        data_rows = tbody.find_all('tr')

    for tr in data_rows:
        cells = tr.find_all(['td', 'th'])
        if not cells:
            continue
        row_data = [cell.get_text(strip=True) for cell in cells]
        # Skip row if it's just headers
        if row_data == headers:
            continue
        rows.append(row_data)

    return headers, rows

def scrape_all_pages(start=1, end=None, output_csv='bank_routing_codes.csv'):
    """
    Scrape all routing codes from pages until no more data is found or until an optional `end` page.
    """
    page_num = start
    all_data = []
    headers_written = False

    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)

        while True:
            url = f"https://www.banksbd.org/routings/{page_num}.html"
            print(f"Scraping: {url}")
            try:
                headers, rows = get_routing_table(url)
            except Exception as e:
                print(f"Error fetching {url}: {e}")
                break

            if not rows:
                print("No more data found. Stopping.")
                break

            if not headers_written:
                writer.writerow(headers)
                headers_written = True

            for row in rows:
                writer.writerow(row)

            page_num += 1

            if end and page_num > end:
                break

# Run the scraper (adjust the range as needed)
# If you don’t know the number of pages, omit `end` and it will stop when no data is found.
scrape_all_pages(start=1)
