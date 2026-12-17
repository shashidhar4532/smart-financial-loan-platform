import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


# =========================================================
# CONFIGURATION
# =========================================================

PAGES = {
    "main_product": (
        "https://www.hdfc.bank.in/personal-loan"
    ),

    "eligibility": (
        "https://www.hdfc.bank.in/personal-loan/"
        "eligibility-criteria"
    ),

    "rates_and_fees": (
        "https://www.hdfc.bank.in/personal-loan/"
        "interest-rates-and-charges"
    ),

    "documentation": (
        "https://www.hdfc.bank.in/personal-loan/"
        "documentation"
    ),

    "salaried": (
        "https://www.hdfc.bank.in/personal-loan/"
        "loan-for-salaried"
    )
}


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0 Safari/537.36"
    )
}


BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw" / "hdfc"
PROCESSED_DIR = BASE_DIR / "data" / "processed" / "hdfc"
DEBUG_DIR = BASE_DIR / "data" / "debug" / "hdfc"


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
# FETCH PAGE
# =========================================================

def fetch_page(url):

    print()
    print("-" * 70)
    print(f"Fetching:")
    print(url)

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        print(
            f"HTTP status: {response.status_code}"
        )

        return {
            "success": True,
            "status_code": response.status_code,
            "html": response.text,
            "error": None
        }

    except requests.RequestException as error:

        print(
            f"ERROR: {error}"
        )

        return {
            "success": False,
            "status_code": None,
            "html": None,
            "error": str(error)
        }


# =========================================================
# CLEAN HTML
# =========================================================

def clean_html(html):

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
# PAGE STRUCTURE
# =========================================================

def inspect_page(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    result = {
        "title": None,
        "headings": [],
        "list_items": [],
        "tables": []
    }

    # -----------------------------------------------------
    # TITLE
    # -----------------------------------------------------

    title = soup.find("title")

    if title:

        result["title"] = title.get_text(
            " ",
            strip=True
        )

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

                cell_text = cell.get_text(
                    " ",
                    strip=True
                )

                if cell_text:
                    cells.append(cell_text)

            if cells:
                rows.append(cells)

        if rows:
            result["tables"].append(rows)

    return result


# =========================================================
# SAVE PAGE DATA
# =========================================================

def save_page_files(
    page_name,
    html,
    clean_text,
    structure
):

    html_file = (
        RAW_DIR /
        f"{page_name}.html"
    )

    text_file = (
        RAW_DIR /
        f"{page_name}.txt"
    )

    debug_file = (
        DEBUG_DIR /
        f"{page_name}_structure.json"
    )

    html_file.write_text(
        html,
        encoding="utf-8"
    )

    text_file.write_text(
        clean_text,
        encoding="utf-8"
    )

    debug_file.write_text(
        json.dumps(
            structure,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        f"HTML saved: {html_file}"
    )

    print(
        f"Text saved: {text_file}"
    )

    print(
        f"Structure saved: {debug_file}"
    )


# =========================================================
# FIND IMPORTANT TEXT
# =========================================================

def find_relevant_text(text):

    keywords = [

        "loan amount",
        "loan up to",
        "interest rate",
        "interest rates",
        "processing fee",
        "processing fees",

        "eligibility",
        "eligible",

        "minimum income",
        "monthly income",
        "net income",

        "age",
        "employment",
        "employed",
        "employer",

        "work experience",
        "experience",

        "credit score",
        "cibil",
        "credit history",

        "documentation",
        "documents",

        "tenure",
        "repayment",

        "salary",
        "salaried",
        "self-employed",

        "geographic location",
        "existing credit",
        "property"
    ]

    # Split the cleaned text into reasonably sized pieces.
    pieces = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    relevant = []

    for piece in pieces:

        piece = piece.strip()

        if not piece:
            continue

        if any(
            keyword.lower() in piece.lower()
            for keyword in keywords
        ):

            if piece not in relevant:

                relevant.append(piece)

    return relevant


# =========================================================
# EXTRACT NUMBERS WITHOUT INTERPRETING TOO MUCH
# =========================================================

def extract_numeric_mentions(text):

    patterns = [

        r"₹\s*[\d,.]+\s*(?:lakh|lakhs|lac|lacs|crore|crores)?",

        r"Rs\.?\s*[\d,.]+\s*(?:lakh|lakhs|lac|lacs|crore|crores)?",

        r"\b\d+(?:\.\d+)?\s*%",

        r"\b\d+(?:\.\d+)?\s*years?\b",

        r"\b\d+(?:\.\d+)?\s*months?\b",

        r"\b\d+\s*(?:to|-)\s*\d+\s*years?\b"
    ]

    matches = []

    for pattern in patterns:

        found = re.findall(
            pattern,
            text,
            re.IGNORECASE
        )

        for item in found:

            if item not in matches:
                matches.append(item)

    return matches


# =========================================================
# PROCESS ONE PAGE
# =========================================================

def process_page(
    page_name,
    url
):

    print()
    print("=" * 70)
    print(
        f"PAGE: {page_name}"
    )
    print("=" * 70)

    fetched = fetch_page(url)

    if not fetched["success"]:

        return {
            "page_name": page_name,
            "url": url,
            "success": False,
            "status_code": fetched["status_code"],
            "error": fetched["error"]
        }

    html = fetched["html"]

    clean_text = clean_html(
        html
    )

    structure = inspect_page(
        html
    )

    relevant_text = find_relevant_text(
        clean_text
    )

    numeric_mentions = (
        extract_numeric_mentions(
            clean_text
        )
    )

    save_page_files(
        page_name,
        html,
        clean_text,
        structure
    )

    return {

        "page_name":
            page_name,

        "url":
            url,

        "success":
            True,

        "status_code":
            fetched["status_code"],

        "retrieved_at_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "page_title":
            structure["title"],

        "headings":
            structure["headings"],

        "relevant_text":
            relevant_text,

        "numeric_mentions":
            numeric_mentions,

        "tables":
            structure["tables"]
    }


# =========================================================
# BUILD HDFC DATASET
# =========================================================

def build_dataset():

    pages = {}

    for page_name, url in PAGES.items():

        pages[page_name] = process_page(
            page_name,
            url
        )

    return {

        "lender":
            "HDFC Bank",

        "category":
            "Personal Loan",

        "product_name":
            "HDFC Bank Personal Loan",

        "scrape_run": {

            "started_at_utc":
                datetime.now(
                    timezone.utc
                ).isoformat(),

            "page_count":
                len(PAGES)
        },

        "pages":
            pages
    }


# =========================================================
# VALIDATION
# =========================================================

def validate_dataset(dataset):

    warnings = []

    pages = dataset.get(
        "pages",
        {}
    )

    successful_pages = 0

    for page_name, page in pages.items():

        if page.get("success"):

            successful_pages += 1

        else:

            warnings.append(
                f"Failed to fetch page: {page_name}"
            )

    if successful_pages == 0:

        warnings.append(
            "No HDFC pages were successfully fetched."
        )

    return warnings


# =========================================================
# SAVE FINAL DATASET
# =========================================================

def save_dataset(dataset):

    output_file = (
        PROCESSED_DIR /
        "hdfc_personal_loan_v2.json"
    )

    output_file.write_text(
        json.dumps(
            dataset,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print()
    print(
        f"Final dataset saved:"
    )
    print(
        output_file
    )

    return output_file


# =========================================================
# MAIN
# =========================================================

def main():

    print()
    print("=" * 70)
    print("HDFC PERSONAL LOAN SCRAPER V2")
    print("=" * 70)

    create_directories()

    dataset = build_dataset()

    warnings = validate_dataset(
        dataset
    )

    dataset["validation"] = {

        "status":
            "warning"
            if warnings
            else "passed",

        "warnings":
            warnings
    }

    output_file = save_dataset(
        dataset
    )

    print()
    print("=" * 70)
    print("SCRAPING COMPLETED")
    print("=" * 70)

    print()
    print(
        json.dumps(
            dataset["validation"],
            indent=2,
            ensure_ascii=False
        )
    )

    print()
    print(
        f"JSON: {output_file}"
    )

    print()


# =========================================================
# PROGRAM ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()