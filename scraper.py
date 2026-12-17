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
    "https://sbi.co.in/web/personal-banking/loans/"
    "personal-loans/sbi-personal-loan"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0 Safari/537.36"
    )
}

# Use the folder containing this Python file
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

    print("Fetching SBI Personal Loan page...")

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

    path = RAW_DIR / "sbi_personal_loan.html"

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

    # Remove elements that do not represent
    # useful visible page content.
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

    path = RAW_DIR / "sbi_personal_loan.txt"

    path.write_text(
        text,
        encoding="utf-8"
    )

    print(
        f"Clean text saved: {path}"
    )


# =========================================================
# FIND LIST ITEMS
# =========================================================

def find_li_by_text(soup, phrase):

    """
    Find <li> elements containing a specific phrase.

    This is much safer than searching the entire webpage
    using a broad regular expression.
    """

    matches = []

    for li in soup.find_all("li"):

        text = li.get_text(
            " ",
            strip=True
        )

        if phrase.lower() in text.lower():

            matches.append(
                li
            )

    return matches


# =========================================================
# LOAN AMOUNT
# =========================================================

def extract_loan_amount(soup):

    """
    Extract:

        Minimum: ₹ 1 lakh
        Maximum: ₹ 50 lakh

    directly from the relevant <li> elements.
    """

    minimum = None
    maximum = None

    minimum_text = None
    maximum_text = None

    for li in soup.find_all("li"):

        text = li.get_text(
            " ",
            strip=True
        )

        # Minimum loan amount
        if re.search(
            r"^Minimum\s*:",
            text,
            re.IGNORECASE
        ):

            match = re.search(
                r"₹\s*([\d,.]+)\s*lakh[s]?",
                text,
                re.IGNORECASE
            )

            if match:

                value = float(
                    match.group(1)
                    .replace(",", "")
                )

                minimum = int(
                    value * 100000
                )

                minimum_text = text

        # Maximum loan amount
        if re.search(
            r"^Maximum\s*:",
            text,
            re.IGNORECASE
        ):

            match = re.search(
                r"₹\s*([\d,.]+)\s*lakh[s]?",
                text,
                re.IGNORECASE
            )

            if match:

                value = float(
                    match.group(1)
                    .replace(",", "")
                )

                maximum = int(
                    value * 100000
                )

                maximum_text = text

    if minimum is None and maximum is None:

        return None

    return {

        "min": minimum,

        "max": maximum,

        "currency": "INR",

        "original_text": (
            f"{minimum_text or ''} "
            f"{maximum_text or ''}"
        ).strip()
    }


# =========================================================
# INTEREST RATE
# =========================================================

def extract_interest_rate(text):

    patterns = [

        r"interest\s+rates?\s+starting\s+from\s+"
        r"([\d.]+)\s*%",

        r"interest\s+rate\s+starting\s+from\s+"
        r"([\d.]+)\s*%",

        r"starting\s+from\s+([\d.]+)\s*%"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            return {

                "starting_rate": float(
                    match.group(1)
                ),

                "unit": "percent",

                "original_text":
                    match.group(0)
            }

    return None


# =========================================================
# AGE
# =========================================================

def extract_age(text):

    patterns = [

        r"Age\s*:\s*"
        r"(\d+)\s*[-–]\s*(\d+)\s*years?",

        r"Age\s*:\s*"
        r"(\d+)\s*to\s*(\d+)\s*years?"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            return {

                "min": int(
                    match.group(1)
                ),

                "max": int(
                    match.group(2)
                ),

                "unit": "years",

                "original_text":
                    match.group(0)
            }

    return None


# =========================================================
# MINIMUM SERVICE PERIOD
# =========================================================

def extract_service_period(soup):

    """
    Extract from the exact <li>:

    Minimum Service:
    Government/ Defence Sector employees: 6 months
    Corporate Sector employees: 12 months
    """

    result = {}

    matches = find_li_by_text(
        soup,
        "Minimum Service"
    )

    for li in matches:

        text = li.get_text(
            " ",
            strip=True
        )

        # Government / Defence
        match = re.search(
            r"Government\s*/?\s*Defence"
            r"\s*Sector\s*employees\s*:"
            r"\s*(\d+)\s*months?",
            text,
            re.IGNORECASE
        )

        if match:

            result[
                "government_defence"
            ] = {

                "minimum_months":
                    int(match.group(1)),

                "original_text":
                    match.group(0)
            }

        # Corporate
        match = re.search(
            r"Corporate\s*Sector\s*employees\s*:"
            r"\s*(\d+)\s*months?",
            text,
            re.IGNORECASE
        )

        if match:

            result[
                "corporate"
            ] = {

                "minimum_months":
                    int(match.group(1)),

                "original_text":
                    match.group(0)
            }

        if result:

            return result

    return None


# =========================================================
# MINIMUM MONTHLY SALARY
# =========================================================

def extract_minimum_salary(soup):

    """
    Extract from the exact <li>:

    Minimum Net Monthly Salary:
    Government/ Defence Sector employees: ₹20,000/-
    Corporate Sector employees: ₹25,000/-
    """

    result = {}

    matches = find_li_by_text(
        soup,
        "Minimum Net Monthly Salary"
    )

    for li in matches:

        text = li.get_text(
            " ",
            strip=True
        )

        # Government / Defence
        match = re.search(
            r"Government\s*/?\s*Defence"
            r"\s*Sector\s*employees\s*:"
            r"\s*₹\s*([\d,]+)",
            text,
            re.IGNORECASE
        )

        if match:

            result[
                "government_defence"
            ] = {

                "minimum_monthly_salary":
                    int(
                        match.group(1)
                        .replace(",", "")
                    ),

                "currency": "INR",

                "original_text":
                    match.group(0)
            }

        # Corporate
        match = re.search(
            r"Corporate\s*Sector\s*employees\s*:"
            r"\s*₹\s*([\d,]+)",
            text,
            re.IGNORECASE
        )

        if match:

            result[
                "corporate"
            ] = {

                "minimum_monthly_salary":
                    int(
                        match.group(1)
                        .replace(",", "")
                    ),

                "currency": "INR",

                "original_text":
                    match.group(0)
            }

        if result:

            return result

    return None


# =========================================================
# CREDIT SCORE
# =========================================================

def extract_credit_score(soup):

    """
    Extract credit-score requirement directly from
    the relevant <li>.
    """

    matches = find_li_by_text(
        soup,
        "Credit score"
    )

    for li in matches:

        text = li.get_text(
            " ",
            strip=True
        )

        if "decent" in text.lower():

            return text

    return None


# =========================================================
# PROCESSING FEE
# =========================================================

def extract_processing_fee(soup):

    """
    Extract the complete processing-fee <li>.
    """

    matches = find_li_by_text(
        soup,
        "Processing fee"
    )

    for li in matches:

        text = li.get_text(
            " ",
            strip=True
        )

        if text:

            return text

    return None


# =========================================================
# REQUIRED DOCUMENTS
# =========================================================

def extract_required_documents(soup):

    """
    Find the <li> containing the 'Documents required'
    heading and collect its surrounding document content.
    """

    strong = soup.find(
        "strong",
        string=re.compile(
            r"Documents\s+required",
            re.IGNORECASE
        )
    )

    if strong is None:

        return None

    parent_li = strong.find_parent(
        "li"
    )

    if parent_li is None:

        return None

    # The first item may only contain the heading.
    # Collect nearby list items belonging to the same
    # document section.
    documents = []

    current = parent_li

    # Include text from the heading item if it contains
    # additional information.
    first_text = current.get_text(
        " ",
        strip=True
    )

    if first_text:
        documents.append(
            first_text
        )

    # Look at following siblings
    for sibling in current.find_next_siblings(
        "li"
    ):

        text = sibling.get_text(
            " ",
            strip=True
        )

        if not text:
            continue

        # Stop if we hit another major section.
        if any(
            keyword.lower() in text.lower()
            for keyword in [
                "processing fee",
                "prepayment",
                "eligibility",
                "terms and conditions"
            ]
        ):

            break

        documents.append(
            text
        )

        # Safety limit
        if len(documents) >= 30:
            break

    if documents:

        return " ".join(
            documents
        )

    return None


# =========================================================
# LAST UPDATED
# =========================================================

def extract_last_updated(text):

    pattern = (
        r"Last\s+Updated\s+On\s*:\s*"
        r"([A-Za-z]+,\s*\d{2}-\d{2}-\d{4})"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:

        return match.group(1)

    return None


# =========================================================
# PRODUCT ELIGIBILITY
# =========================================================

def extract_product_eligibility(soup):

    """
    Find the actual product eligibility heading and
    collect relevant <li> elements.

    We deliberately avoid extracting the entire parent
    container because SBI's page contains navigation
    elements inside large containers.
    """

    result = []

    # Find headings that exactly equal "Eligibility"
    headings = soup.find_all(
        ["h2", "h3", "h4"]
    )

    for heading in headings:

        heading_text = heading.get_text(
            " ",
            strip=True
        )

        if heading_text.lower() != "eligibility":
            continue

        # Look for lists near this heading.
        parent = heading.parent

        if parent is None:
            continue

        list_items = parent.find_all(
            "li"
        )

        for li in list_items:

            text = li.get_text(
                " ",
                strip=True
            )

            if not text:
                continue

            # Keep only product eligibility-like
            # statements.
            eligibility_terms = [
                "Government",
                "Corporate",
                "employee",
                "salary",
                "service",
                "Credit score",
                "age",
                "Indian",
                "resident",
                "employment"
            ]

            if any(
                term.lower() in text.lower()
                for term in eligibility_terms
            ):

                if text not in result:

                    result.append(
                        text
                    )

        if result:

            break

    if result:

        return result

    return None


# =========================================================
# BUILD STANDARDIZED RECORD
# =========================================================

def parse_sbi_personal_loan(
    html,
    text
):

    print(
        "Extracting loan information..."
    )

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    record = {

        "lender":
            "State Bank of India",

        "category":
            "Personal Loan",

        "product_name":
            "SBI Personal Loan",

        "loan_amount":
            extract_loan_amount(
                soup
            ),

        "interest_rate":
            extract_interest_rate(
                text
            ),

        "age_requirement":
            extract_age(
                text
            ),

        "minimum_salary":
            extract_minimum_salary(
                soup
            ),

        "minimum_service_period":
            extract_service_period(
                soup
            ),

        "credit_score_requirement":
            extract_credit_score(
                soup
            ),

        "processing_fee":
            extract_processing_fee(
                soup
            ),

        "required_documents":
            extract_required_documents(
                soup
            ),

        "eligibility":
            extract_product_eligibility(
                soup
            ),

        "source": {

            "url":
                URL,

            "source_type":
                "official_lender_website",

            "retrieved_at_utc":
                datetime.now(
                    timezone.utc
                ).isoformat(),

            "last_updated_on_page":
                extract_last_updated(
                    text
                )
        }
    }

    return record


# =========================================================
# VALIDATION
# =========================================================

def validate_record(record):

    """
    Basic sanity checks.

    These don't decide whether the loan information is
    correct. They only catch obvious extraction errors.
    """

    warnings = []

    loan_amount = record.get(
        "loan_amount"
    )

    if loan_amount:

        minimum = loan_amount.get(
            "min"
        )

        maximum = loan_amount.get(
            "max"
        )

        if (
            minimum is not None
            and maximum is not None
            and minimum > maximum
        ):

            warnings.append(
                "Minimum loan amount is greater "
                "than maximum loan amount."
            )

    age = record.get(
        "age_requirement"
    )

    if age:

        if age["min"] > age["max"]:

            warnings.append(
                "Minimum age is greater "
                "than maximum age."
            )

    salary = record.get(
        "minimum_salary"
    )

    if salary:

        for category, values in salary.items():

            amount = values.get(
                "minimum_monthly_salary"
            )

            if amount is not None and amount < 1000:

                warnings.append(
                    f"Suspicious salary value for "
                    f"{category}: {amount}"
                )

    service = record.get(
        "minimum_service_period"
    )

    if service:

        for category, values in service.items():

            months = values.get(
                "minimum_months"
            )

            if months is not None and months <= 0:

                warnings.append(
                    f"Suspicious service period "
                    f"for {category}: {months}"
                )

    return warnings


# =========================================================
# MAIN
# =========================================================

def main():

    print()
    print("=" * 70)
    print("SBI PERSONAL LOAN SCRAPER")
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

    record = parse_sbi_personal_loan(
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
            "warning" if warnings
            else "passed",

        "warnings":
            warnings
    }

    # -----------------------------------------------------
    # SAVE JSON
    # -----------------------------------------------------

    output_file = (
        PROCESSED_DIR /
        "sbi_personal_loan.json"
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
        f"Raw HTML:\n{RAW_DIR / 'sbi_personal_loan.html'}"
    )

    print(
        f"\nClean text:\n{RAW_DIR / 'sbi_personal_loan.txt'}"
    )

    print(
        f"\nJSON:\n{output_file}"
    )

    print()


# =========================================================
# PROGRAM ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()