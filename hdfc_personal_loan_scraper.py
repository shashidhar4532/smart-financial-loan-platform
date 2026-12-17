import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup


# =========================================================
# CONFIGURATION
# =========================================================

URL = (
    "https://v.hdfcbank.com/htdocs/amp/"
    "personal-loan/eligibility_criteria.html"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0 Safari/537.36"
    )
}

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DEBUG_DIR = BASE_DIR / "data" / "debug"


# =========================================================
# DIRECTORY SETUP
# =========================================================

def create_directories():
    RAW_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    DEBUG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


# =========================================================
# FETCH WEBPAGE
# =========================================================

def fetch_page(url):

    print("Fetching HDFC Personal Loan page...")
    print(f"URL: {url}")

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    print(
        f"HTTP status: {response.status_code}"
    )

    return response.text


# =========================================================
# SAVE RAW HTML
# =========================================================

def save_raw_html(html):

    path = RAW_DIR / "hdfc_personal_loan.html"

    path.write_text(
        html,
        encoding="utf-8"
    )

    print(
        f"Raw HTML saved: {path}"
    )


# =========================================================
# CLEAN TEXT
# =========================================================

def clean_text(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    for tag in soup([
        "script",
        "style",
        "noscript",
        "svg"
    ]):
        tag.decompose()

    text = soup.get_text(
        " ",
        strip=True
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text


# =========================================================
# SAVE CLEAN TEXT
# =========================================================

def save_clean_text(text):

    path = RAW_DIR / "hdfc_personal_loan.txt"

    path.write_text(
        text,
        encoding="utf-8"
    )

    print(
        f"Clean text saved: {path}"
    )


# =========================================================
# DEBUG: EXTRACT PAGE STRUCTURE
# =========================================================

def inspect_page_structure(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    result = {
        "headings": [],
        "list_items": [],
        "tables": [],
        "links": []
    }

    # -----------------------------------------------------
    # HEADINGS
    # -----------------------------------------------------

    for heading in soup.find_all(
        ["h1", "h2", "h3", "h4", "h5"]
    ):

        text = heading.get_text(
            " ",
            strip=True
        )

        if text:
            result["headings"].append({
                "tag": heading.name,
                "text": text
            })

    # -----------------------------------------------------
    # LIST ITEMS
    # -----------------------------------------------------

    for li in soup.find_all("li"):

        text = li.get_text(
            " ",
            strip=True
        )

        if text:
            result["list_items"].append(
                text
            )

    # -----------------------------------------------------
    # TABLES
    # -----------------------------------------------------

    for table in soup.find_all("table"):

        rows = []

        for row in table.find_all("tr"):

            cells = []

            for cell in row.find_all(
                ["th", "td"]
            ):

                cells.append(
                    cell.get_text(
                        " ",
                        strip=True
                    )
                )

            if cells:
                rows.append(cells)

        if rows:
            result["tables"].append(
                rows
            )

    # -----------------------------------------------------
    # LINKS
    # -----------------------------------------------------

    for link in soup.find_all("a"):

        text = link.get_text(
            " ",
            strip=True
        )

        href = link.get("href")

        if text or href:

            result["links"].append({
                "text": text,
                "href": href
            })

    return result


# =========================================================
# SAVE DEBUG STRUCTURE
# =========================================================

def save_debug_structure(structure):

    path = DEBUG_DIR / "hdfc_page_structure.json"

    path.write_text(
        json.dumps(
            structure,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"Page structure saved: {path}"
    )


# =========================================================
# BASIC EXTRACTION
# =========================================================

def extract_basic_information(text):

    result = {}

    # -----------------------------------------------------
    # AGE
    # -----------------------------------------------------

    match = re.search(
        r"between\s+(\d+)\s+and\s+(\d+)\s+years",
        text,
        re.IGNORECASE
    )

    if match:

        result["age_requirement"] = {
            "min": int(match.group(1)),
            "max": int(match.group(2)),
            "unit": "years",
            "original_text": match.group(0)
        }

    # -----------------------------------------------------
    # MINIMUM INCOME
    # -----------------------------------------------------

    match = re.search(
        r"minimum\s+of\s+₹?\s*([\d,]+)"
        r"\s+net\s+income\s+per\s+month",
        text,
        re.IGNORECASE
    )

    if match:

        result["minimum_income"] = {
            "monthly": int(
                match.group(1).replace(",", "")
            ),
            "currency": "INR",
            "original_text": match.group(0)
        }

    # -----------------------------------------------------
    # TOTAL WORK EXPERIENCE
    # -----------------------------------------------------

    match = re.search(
        r"job\s+for\s+at\s+least\s+"
        r"(\d+)\s+years?",
        text,
        re.IGNORECASE
    )

    if match:

        result["minimum_work_experience"] = {
            "years": int(match.group(1)),
            "original_text": match.group(0)
        }

    # -----------------------------------------------------
    # CURRENT EMPLOYER EXPERIENCE
    # -----------------------------------------------------

    match = re.search(
        r"minimum\s+of\s+(\d+)\s+year"
        r"(?:s)?\s+with\s+the\s+current\s+employer",
        text,
        re.IGNORECASE
    )

    if match:

        result["minimum_current_employer_experience"] = {
            "years": int(match.group(1)),
            "original_text": match.group(0)
        }

    # -----------------------------------------------------
    # LOAN AMOUNT
    # -----------------------------------------------------

    match = re.search(
        r"loan\s+up\s+to\s+₹?\s*"
        r"([\d,.]+)\s*lacs?",
        text,
        re.IGNORECASE
    )

    if match:

        result["maximum_loan_amount"] = {
            "amount": int(
                float(
                    match.group(1).replace(",", "")
                ) * 100000
            ),
            "currency": "INR",
            "original_text": match.group(0)
        }

    return result


# =========================================================
# FIND RELEVANT TEXT
# =========================================================

def extract_relevant_sections(text):

    keywords = [
        "eligibility",
        "minimum salary",
        "minimum income",
        "loan up to",
        "interest rate",
        "processing fee",
        "documentation",
        "documents required",
        "employment",
        "work experience",
        "credit score"
    ]

    lines = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    relevant = []

    for line in lines:

        line_clean = line.strip()

        if not line_clean:
            continue

        if any(
            keyword.lower() in line_clean.lower()
            for keyword in keywords
        ):

            if line_clean not in relevant:

                relevant.append(
                    line_clean
                )

    return relevant


# =========================================================
# BUILD RECORD
# =========================================================

def parse_hdfc_personal_loan(
    html,
    text
):

    print(
        "Extracting HDFC loan information..."
    )

    structure = inspect_page_structure(
        html
    )

    basic_information = (
        extract_basic_information(text)
    )

    relevant_sections = (
        extract_relevant_sections(text)
    )

    record = {

        "lender":
            "HDFC Bank",

        "category":
            "Personal Loan",

        "product_name":
            "HDFC Bank Personal Loan",

        "extracted_information":
            basic_information,

        "relevant_source_text":
            relevant_sections,

        "page_structure": structure,

        "source": {

            "url":
                URL,

            "source_type":
                "official_lender_website",

            "retrieved_at_utc":
                datetime.now(
                    timezone.utc
                ).isoformat()
        }
    }

    return record


# =========================================================
# VALIDATION
# =========================================================

def validate_record(record):

    warnings = []

    extracted = record.get(
        "extracted_information",
        {}
    )

    # -----------------------------------------------------
    # AGE
    # -----------------------------------------------------

    age = extracted.get(
        "age_requirement"
    )

    if age:

        if age["min"] > age["max"]:

            warnings.append(
                "Minimum age is greater "
                "than maximum age."
            )

    # -----------------------------------------------------
    # INCOME
    # -----------------------------------------------------

    income = extracted.get(
        "minimum_income"
    )

    if income:

        if income["monthly"] <= 0:

            warnings.append(
                "Suspicious minimum income."
            )

    # -----------------------------------------------------
    # LOAN AMOUNT
    # -----------------------------------------------------

    loan_amount = extracted.get(
        "maximum_loan_amount"
    )

    if loan_amount:

        if loan_amount["amount"] <= 0:

            warnings.append(
                "Suspicious maximum loan amount."
            )

    return warnings


# =========================================================
# MAIN
# =========================================================

def main():

    print()
    print("=" * 70)
    print("HDFC PERSONAL LOAN SCRAPER")
    print("=" * 70)
    print()

    create_directories()

    # -----------------------------------------------------
    # FETCH
    # -----------------------------------------------------

    html = fetch_page(
        URL
    )

    # -----------------------------------------------------
    # SAVE RAW HTML
    # -----------------------------------------------------

    save_raw_html(
        html
    )

    # -----------------------------------------------------
    # CLEAN TEXT
    # -----------------------------------------------------

    text = clean_text(
        html
    )

    save_clean_text(
        text
    )

    # -----------------------------------------------------
    # PARSE
    # -----------------------------------------------------

    record = parse_hdfc_personal_loan(
        html,
        text
    )

    # -----------------------------------------------------
    # VALIDATE
    # -----------------------------------------------------

    warnings = validate_record(
        record
    )

    record["validation"] = {

        "status":
            "warning"
            if warnings
            else "passed",

        "warnings":
            warnings
    }

    # -----------------------------------------------------
    # SAVE JSON
    # -----------------------------------------------------

    output_file = (
        PROCESSED_DIR /
        "hdfc_personal_loan.json"
    )

    output_file.write_text(
        json.dumps(
            record,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # -----------------------------------------------------
    # SAVE DEBUG STRUCTURE
    # -----------------------------------------------------

    save_debug_structure(
        record["page_structure"]
    )

    # -----------------------------------------------------
    # DISPLAY RESULT
    # -----------------------------------------------------

    print()
    print("=" * 70)
    print("SCRAPING COMPLETED")
    print("=" * 70)
    print()

    print(
        json.dumps(
            record,
            indent=2,
            ensure_ascii=False
        )
    )

    print()
    print("=" * 70)
    print("FILES")
    print("=" * 70)

    print(
        f"Raw HTML:\n"
        f"{RAW_DIR / 'hdfc_personal_loan.html'}"
    )

    print(
        f"\nClean text:\n"
        f"{RAW_DIR / 'hdfc_personal_loan.txt'}"
    )

    print(
        f"\nJSON:\n"
        f"{output_file}"
    )

    print(
        f"\nDebug structure:\n"
        f"{DEBUG_DIR / 'hdfc_page_structure.json'}"
    )

    print()


# =========================================================
# PROGRAM ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()