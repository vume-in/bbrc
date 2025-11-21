# Bangladesh Bank Routing Codes

This project scrapes bank routing codes from a series of web pages, processes the scraped data to produce a refined CSV file, and then embeds that data into a self-contained Go HTTP service binary. The HTTP service provides a JSON endpoint for querying bank details by routing code.

## Overview

1. **Crawler (Python)**:
   A Python script (`crawler.py`) that:
   - Iterates over a series of URLs containing HTML tables of bank routing codes.
   - Parses each page with BeautifulSoup.
   - Aggregates all routing data into a `bank_routing_codes.csv` file.

2. **Parser (Python)**:
   A second Python script (`parser.py`) that:
   - Reads `bank_routing_codes.csv`.
   - Extracts and separates the various code and name fields into distinct columns.
   - Outputs a cleaner CSV file (e.g. `data.csv`) suitable for embedding in the Go service.

3. **Go HTTP Service**:
   A Go program that:
   - Embeds `data.csv` into the binary using Go’s `embed` package.
   - Provides a `/routing/{routingNumber}` HTTP endpoint.
   - Returns JSON data similar to the specified format, including the routing code as IFSC.

## Dependencies

- **Python**:
  - [uv](https://docs.astral.sh/uv/)
  - `requests`, `beautifulsoup4`

- **Go**:
  - Go 1.16+ (for `embed`)
  - `github.com/gorilla/mux`

## Build and Run Steps

1. **Ensure all source files are in place**:
   - `crawler.py` and `parser.py` in the project’s main directory.
   - `main.go` and `data.csv` (to be generated) inside the `routing/` directory.

2. **Run the build script**:
   The `build.sh` script or `Makefile` handles the entire workflow.

   ```bash
   chmod +x build.sh
   ./build.sh
   ```
   
   or
   
   ```bash
   make
   ```
   
   **What this does:**
   
   `build.sh` or `Makefile` runs the  multi-stage `Dockerfile` which
   
   - Installs `uv` which runs the scripts and manages their dependencies (httpx,beautifulsoup4).
   - Runs `crawler.py` to generate bank_routing_codes.csv.
   - Runs `parser.py` to process bank_routing_codes.csv into data.csv.
   - Copies data.csv into the routing directory.
   - Changes into the routing directory, initializes or updates the Go module, and builds the Go executable (routing-server).

4. **Run the Go executable**:

   After build.sh completes, the routing-server binary will be found in the `dist` directory.

   ```bash
   cd dist
   ./routing-server
   ```

The service will start on port `:8080`. Access it via:

    curl http://localhost:8080/ROUTING_NUMBER

**Sample JSON Response**

When querying a valid routing number, the service returns JSON in the following format:

```json
{
    "BANK": "Some Bank Name",
    "IFSC": "123456789",
    "BRANCH": "Some Branch",
    "ADDRESS": "N/A",
    "CONTACT": "N/A",
    "CITY": "N/A",
    "DISTRICT": "Some District",
    "STATE": "N/A",
    "RTGS": false,
    "BANKCODE": "123"
}
```

IFSC is populated with the requested routing code, and other non-available fields are set to placeholders (N/A, false).

## Running the Server on a Custom Port

By default, the server starts on port `8080`. You can specify a different port by setting the `PORT` environment variable:

```bash
PORT=9090 ./routing-server
```

## Customization

- **Adjusting URLs in crawler.py:**

  Update the base URL pattern or number of pages to scrape.

- **Adjusting CSV parsing in parser.py:**

   Change code and name extraction logic if the input CSV structure changes.

- **Modifying the Go JSON structure:**

  Update ResponseJSON in main.go or related logic to reflect your final desired output and data availability.

## License

This project is open-source and available under [LICENSE] (if applicable).
