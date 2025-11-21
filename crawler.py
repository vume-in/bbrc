# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "beautifulsoup4",
#     "httpx",
# ]
# ///
import httpx
from bs4 import BeautifulSoup
import csv

CRAWLER_TARGET_URL_FORMAT = "https://www.banksbd.org/routings/{page_num}.html"
CRAWLER_OUTPUT_FILENAME = "bank_routing_codes.csv"

TableHeaderAndRowsData = tuple[list[str], list[list[str]]]


def get_routing_table(url: str) -> TableHeaderAndRowsData:
    """
    Given a URL to a page with a routing table,
    this function returns a list of rows,
    where each row is a list of cell texts.
    """
    response = httpx.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    # Find the table by a distinctive selector
    table = soup.find("table", class_="table table-striped")
    print(table)
    if not table:
        raise RuntimeError(f"table not found for {url}")

    rows = []
    # Thead for headers (if available)
    thead = table.find("thead")
    if thead:
        headers = [th.get_text(strip=True) for th in thead.find_all("th")]
    else:
        # If there's no thead, maybe the first row is headers
        first_tr = table.find("tr")
        headers = [th.get_text(strip=True) for th in first_tr.find_all("th")]

    # Tbody for data rows
    tbody = table.find("tbody")
    if not tbody:
        # Sometimes data rows could be directly under table if no tbody
        data_rows = table.find_all("tr")[1:] if thead else table.find_all("tr")
    else:
        data_rows = tbody.find_all("tr")

    for tr in data_rows:
        cells = tr.find_all(["td", "th"])
        if not cells:
            continue
        row_data = [cell.get_text(strip=True) for cell in cells]
        # Skip row if it's just headers
        if row_data == headers:
            continue
        rows.append(row_data)

    return headers, rows


def scrape_all_pages(
    start: int = 1, end: int | None = None, output_csv: str = CRAWLER_OUTPUT_FILENAME
):
    """
    Scrape all routing codes from pages until no more data is found or until an optional `end` page.
    """
    page_num = start
    headers_written = False

    with open(output_csv, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        while True:
            url = CRAWLER_TARGET_URL_FORMAT.format(page_num=page_num)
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

            if end and page_num >= end:
                break


if __name__ == "__main__":
    # Run the scraper (adjust the range as needed)
    # If you don’t know the number of pages, omit `end` and it will stop when no data is found.
    scrape_all_pages(end=5)
