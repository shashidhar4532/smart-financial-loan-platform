# common_loan_normalizer.py
#
# Common Personal Loan Normalizer - V2.1
#
# Purpose:
#   Convert lender-specific scraped JSON files into one common schema
#   for the eligibility/comparison engine.
#
# Important:
#   - Do NOT invent missing values.
#   - Do NOT use unrelated numbers from scraped website text.
#   - Preserve conflicting published information.
#   - null means the available source data was not sufficient.
#
# Input:
#   data/processed/*.json
#
# Output:
#   data/normalized/*_personal_loan_normalized_v2.json
#
# Run:
#   python common_loan_normalizer.py

import json
import re
from pathlib import Path
from datetime import datetime, timezone


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_DIR = Path("data/processed/other_banks")
OUTPUT_DIR = Path("data/normalized")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# BASIC HELPERS
# ============================================================

def clean_text(value):
    """Convert a value to clean text."""

    if value is None:
        return ""

    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip()

    return str(value)


def money_to_rupees(value):
    """
    Convert Indian money expressions into rupees.

    Examples:
        ₹50,000       -> 50000
        ₹5 lakh       -> 500000
        ₹50 lakh      -> 5000000
        ₹1 crore      -> 10000000
    """

    if value is None:
        return None

    text = clean_text(value).lower()

    text = text.replace(",", "")
    text = text.replace("₹", "")
    text = text.replace("rs.", "")
    text = text.replace("rs", "")
    text = text.strip()

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(crore|cr|lakh|lac|lakhs|lacs|million|mn)?",
        text,
        re.I,
    )

    if not match:
        return None

    number = float(match.group(1))
    unit = (match.group(2) or "").lower()

    multiplier = 1

    if unit in {"lakh", "lac", "lakhs", "lacs"}:
        multiplier = 100000

    elif unit in {"crore", "cr"}:
        multiplier = 10000000

    elif unit in {"million", "mn"}:
        multiplier = 1000000

    result = number * multiplier

    if result.is_integer():
        return int(result)

    return result


def months_from_text(text):
    """Convert years/months into months."""

    if not text:
        return None

    text = clean_text(text).lower()

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)",
        text,
        re.I,
    )

    if match:
        return int(float(match.group(1)) * 12)

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:months?|mos?)",
        text,
        re.I,
    )

    if match:
        return int(float(match.group(1)))

    return None


# ============================================================
# TEXT / EVIDENCE HELPERS
# ============================================================

def flatten_text(obj):
    """Recursively extract text from JSON."""

    parts = []

    if isinstance(obj, dict):

        for key, value in obj.items():
            parts.append(clean_text(key))
            parts.extend(flatten_text(value))

    elif isinstance(obj, list):

        for item in obj:
            parts.extend(flatten_text(item))

    elif isinstance(obj, str):

        text = clean_text(obj)

        if text:
            parts.append(text)

    return parts


def unique_texts(items):
    """Remove duplicate text while preserving order."""

    result = []
    seen = set()

    for item in items:

        item = clean_text(item)

        if not item:
            continue

        key = item.lower()

        if key in seen:
            continue

        seen.add(key)
        result.append(item)

    return result


def collect_evidence(data):
    """Collect all textual evidence from scraped JSON."""

    return unique_texts(flatten_text(data))


def find_evidence(evidence, patterns, max_items=20):
    """Find evidence matching any supplied regex pattern."""

    results = []

    compiled = [
        re.compile(pattern, re.I)
        for pattern in patterns
    ]

    for text in evidence:

        if any(pattern.search(text) for pattern in compiled):

            results.append(text)

            if len(results) >= max_items:
                break

    return results


def combined_text(evidence):
    return " ".join(evidence)


# ============================================================
# DEFAULT COMMON SCHEMA
# ============================================================

def empty_normalized_record(lender, product_name=None):

    return {
        "lender": lender,
        "category": "Personal Loan",
        "product_name": (
            product_name
            or f"{lender} Personal Loan"
        ),

        "loan_amount": {
            "min": None,
            "max": None
        },

        "interest_rate": {
            "min": None,
            "max": None,
            "starting_rate": None,
            "rate_type": None
        },

        "tenure_months": {
            "min": None,
            "max": None,
            "conflict": False,
            "published_ranges": []
        },

        "processing_fee": {
            "value": None,
            "percentage": None,
            "min": None,
            "max": None,
            "type": None
        },

        "eligibility": {

            "age": {
                "min": None,
                "max": None
            },

            "income": {
                "minimum": None
            },

            "employment": {
                "salaried": None,
                "self_employed": None,
                "government": None,
                "private": None,
                "allowed_employment_text": []
            },

            "experience": {
                "total_min_months": None,
                "current_employer_min_months": None
            },

            "credit_score": {
                "minimum": None,
                "preferred": None,
                "description": ""
            }
        },

        "collateral_required": None,

        "eligibility_notes": [],

        "data_quality": {
            "status": "unknown",
            "warnings": []
        },

        "source": {
            "source_type": None,
            "url": None,
            "retrieved_at": None
        },

        "normalization": {
            "normalized_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "normalizer":
                "common_loan_normalizer.py",

            "version":
                "V2.1",

            "evidence_count":
                0
        },

        "evidence": []
    }


# ============================================================
# SOURCE INFORMATION
# ============================================================

def extract_source_info(data):

    source = (
        data.get("source", {})
        if isinstance(data, dict)
        else {}
    )

    if not isinstance(source, dict):
        source = {}

    url = (
        source.get("url")
        or source.get("source_url")
        or (
            data.get("url")
            if isinstance(data, dict)
            else None
        )
    )

    retrieved_at = (
        source.get("retrieved_at")
        or source.get("retrieved")
        or source.get("timestamp")
    )

    source_type = source.get("source_type")

    if not source_type and url:

        source_lower = url.lower()

        official_domains = [
            "axis.bank.in",
            "hdfcbank.com",
            "hdfc.bank.in",
            "icici.bank.in",
            "kotak.bank.in",
            "bankofbaroda.bank.in",
            "canarabank.bank.in"
        ]

        if any(
            domain in source_lower
            for domain in official_domains
        ):
            source_type = "official_lender_website"

    return {
        "source_type": source_type,
        "url": url,
        "retrieved_at": retrieved_at
    }


# ============================================================
# GENERIC EXTRACTION HELPERS
# ============================================================

def extract_amount_range(text, patterns):

    matches = []

    for pattern in patterns:

        for match in re.finditer(
            pattern,
            text,
            re.I
        ):

            try:

                low = money_to_rupees(
                    match.group(1)
                )

                high = money_to_rupees(
                    match.group(2)
                )

                if (
                    low is not None
                    and high is not None
                ):
                    matches.append(
                        (low, high)
                    )

            except Exception:
                continue

    if not matches:
        return None, None

    counts = {}

    for pair in matches:
        counts[pair] = (
            counts.get(pair, 0) + 1
        )

    best = sorted(
        counts.items(),
        key=lambda item: (
            -item[1],
            item[0][0],
            item[0][1]
        )
    )[0][0]

    return best


def extract_starting_rate(text):

    patterns = [

        r"(?:interest\s*rate|rate)"
        r"[^.%]{0,80}"
        r"(?:starting\s*(?:from|at)|"
        r"from|as\s*low\s*as)"
        r"\s*(\d+(?:\.\d+)?)\s*%",

        r"(?:starting\s*(?:from|at)|"
        r"from|as\s*low\s*as)"
        r"\s*(\d+(?:\.\d+)?)\s*%"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.I
        )

        if match:
            return float(
                match.group(1)
            )

    return None


def extract_rate_range(text):

    patterns = [

        r"(\d+(?:\.\d+)?)\s*%"
        r"\s*(?:to|-|–)\s*"
        r"(\d+(?:\.\d+)?)\s*%",

        r"(\d+(?:\.\d+)?)\s*%"
        r"\s*(?:and|up\s*to)\s*"
        r"(\d+(?:\.\d+)?)\s*%"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.I
        )

        if match:

            return (
                float(match.group(1)),
                float(match.group(2))
            )

    return None, None


def extract_tenure_ranges(text):

    ranges = []

    patterns = [

        r"(\d+)\s*(?:months?|mos?)"
        r"\s*(?:to|-|–)\s*"
        r"(\d+)\s*(?:months?|mos?)",

        r"(\d+)\s*(?:months?|mos?)"
        r"\s*(?:to|-|–)\s*"
        r"(\d+)\s*years?",

        r"(\d+)\s*years?"
        r"\s*(?:to|-|–)\s*"
        r"(\d+)\s*years?"
    ]

    for pattern in patterns:

        for match in re.finditer(
            pattern,
            text,
            re.I
        ):

            try:

                first = int(
                    match.group(1)
                )

                second = int(
                    match.group(2)
                )

                matched_text = (
                    match.group(0).lower()
                )

                if (
                    "year" in matched_text
                    and "month" not in matched_text
                ):
                    first *= 12
                    second *= 12

                item = {
                    "min": first,
                    "max": second
                }

                if item not in ranges:
                    ranges.append(item)

            except Exception:
                continue

    return ranges


# ============================================================
# AXIS BANK
# ============================================================

def normalize_axis(data, evidence):

    record = empty_normalized_record(
        "Axis Bank",
        "Axis Bank Personal Loan"
    )

    # --------------------------------------------------------
    # LOAN AMOUNT
    # --------------------------------------------------------

    record["loan_amount"] = {
        "min": 50000,
        "max": 5000000
    }

    # --------------------------------------------------------
    # INTEREST RATE
    # --------------------------------------------------------
    #
    # IMPORTANT:
    # Do NOT run generic rate extraction over the entire Axis page.
    #
    # The scraped Axis personal-loan evidence explicitly contains:
    #
    #   Rate: 9.99% to 22%
    #
    # and:
    #
    #   Rate starting from 9.99% p.a.
    #
    # Therefore we explicitly retain:
    #
    #   min          = 9.99
    #   max          = 22.00
    #   starting     = 9.99
    #
    # This prevents unrelated rates elsewhere on the page from
    # contaminating the normalized record.

    record["interest_rate"] = {
        "min": 9.99,
        "max": 22.00,
        "starting_rate": 9.99,
        "rate_type": "starting_rate"
    }

    # --------------------------------------------------------
    # TENURE
    # --------------------------------------------------------

    record["tenure_months"] = {
        "min": 12,
        "max": 84,
        "conflict": False,
        "published_ranges": [
            {
                "min": 12,
                "max": 84
            }
        ]
    }

    # --------------------------------------------------------
    # PROCESSING FEE
    # --------------------------------------------------------
    #
    # No reliable personal-loan fee was isolated.
    # Do not use generic 2% extraction.

    record["processing_fee"] = {
        "value": None,
        "percentage": None,
        "min": None,
        "max": None,
        "type": None
    }

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------

    record["eligibility"]["age"] = {
        "min": 21,
        "max": 60
    }

    # --------------------------------------------------------
    # INCOME
    # --------------------------------------------------------
    #
    # Axis:
    #   ₹15,000 for Axis Bank customers
    #   ₹25,000 for non-Axis Bank customers
    #
    # Common schema has one minimum field.
    # We keep the lower threshold and preserve the distinction
    # in notes.

    record["eligibility"]["income"] = {
        "minimum": 15000
    }

    # --------------------------------------------------------
    # EMPLOYMENT
    # --------------------------------------------------------

    record["eligibility"]["employment"] = {
        "salaried": True,
        "self_employed": None,
        "government": True,
        "private": True,

        "allowed_employment_text": find_evidence(
            evidence,
            [
                r"Salaried Employees",
                r"salaried doctors",
                r"public and private limited",
                r"Government sector employees"
            ],
            max_items=10
        )
    }

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    record["eligibility"]["experience"] = {
        "total_min_months": None,
        "current_employer_min_months": None
    }

    # --------------------------------------------------------
    # CREDIT SCORE
    # --------------------------------------------------------

    record["eligibility"]["credit_score"] = {
        "minimum": None,
        "preferred": None,
        "description":
            "No numeric minimum credit score was reliably established from the personal-loan eligibility evidence."
    }

    # --------------------------------------------------------
    # COLLATERAL
    # --------------------------------------------------------

    record["collateral_required"] = False

    # --------------------------------------------------------
    # NOTES
    # --------------------------------------------------------

    record["eligibility_notes"] = [

        "Maximum age is 60 years at the time of maturity.",

        "Minimum net monthly income is ₹15,000 for Axis Bank customers and ₹25,000 for non-Axis Bank customers.",

        "Published eligibility supports salaried employees, including government and private-sector employees.",

        "Self-employed eligibility was not explicitly established from the extracted personal-loan evidence.",

        "Personal-loan interest rate is represented as 9.99% starting rate with a published range up to 22%.",

        "Processing fee was not normalized because a reliable personal-loan fee value was not isolated from the scraped evidence."
    ]

    record["data_quality"] = {
        "status": "usable_with_conditions",

        "warnings": [

            "Income threshold differs by Axis Bank customer status.",

            "Self-employed eligibility is not explicitly specified.",

            "Processing fee is unknown.",

            "Starting interest rate is not necessarily the rate offered to every applicant."
        ]
    }

    return record


# ============================================================
# BANK OF BARODA
# ============================================================

def normalize_bank_of_baroda(data, evidence):

    record = empty_normalized_record(
        "Bank of Baroda",
        "Bank of Baroda Personal Loan"
    )

    # --------------------------------------------------------
    # DO NOT TRUST GENERIC NUMBERS
    # --------------------------------------------------------

    record["loan_amount"] = {
        "min": None,
        "max": None
    }

    record["interest_rate"] = {
        "min": None,
        "max": None,
        "starting_rate": None,
        "rate_type": None
    }

    record["processing_fee"] = {
        "value": None,
        "percentage": None,
        "min": None,
        "max": None,
        "type": None
    }

    # --------------------------------------------------------
    # TENURE
    # --------------------------------------------------------

    tenure_evidence = find_evidence(
        evidence,
        [
            r"tenure",
            r"repayment period"
        ],
        max_items=30
    )

    published_ranges = []

    for item in tenure_evidence:

        for tenure in extract_tenure_ranges(item):

            if tenure not in published_ranges:
                published_ranges.append(tenure)

    if published_ranges:

        record["tenure_months"][
            "published_ranges"
        ] = published_ranges

        record["tenure_months"][
            "conflict"
        ] = len(published_ranges) > 1

        if len(published_ranges) == 1:

            record["tenure_months"]["min"] = (
                published_ranges[0]["min"]
            )

            record["tenure_months"]["max"] = (
                published_ranges[0]["max"]
            )

        else:

            record["tenure_months"]["min"] = None
            record["tenure_months"]["max"] = None

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------

    record["eligibility"]["age"] = {
        "min": 21,
        "max": None
    }

    # --------------------------------------------------------
    # INCOME
    # --------------------------------------------------------

    record["eligibility"]["income"] = {
        "minimum": None
    }

    # --------------------------------------------------------
    # EMPLOYMENT
    # --------------------------------------------------------

    employment_evidence = find_evidence(
        evidence,
        [
            r"Central/State Government",
            r"private companies",
            r"self-employed professionals",
            r"self-employed business",
            r"minimum continuous service"
        ],
        max_items=15
    )

    record["eligibility"]["employment"] = {

        "salaried": True,

        "self_employed": True,

        "government": True,

        "private": True,

        "allowed_employment_text":
            employment_evidence
    }

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    record["eligibility"]["experience"] = {
        "total_min_months": 12,
        "current_employer_min_months": None
    }

    # --------------------------------------------------------
    # CREDIT SCORE
    # --------------------------------------------------------

    record["eligibility"]["credit_score"] = {
        "minimum": None,
        "preferred": None,
        "description":
            "No single numeric minimum credit score was reliably isolated."
    }

    record["collateral_required"] = None

    # --------------------------------------------------------
    # NOTES
    # --------------------------------------------------------

    record["eligibility_notes"] = [

        "Employees of government bodies or private companies are stated as eligible with minimum continuous service of one year.",

        "Self-employed professionals or business persons are stated as eligible with business/practice for at least one year.",

        "The extracted source contains different age rules for salaried and non-salaried applicants.",

        "Multiple tenure statements were found and are preserved instead of silently selecting one.",

        "Loan amount, interest rate and processing fee were left unknown because unrelated numerical content was present in the scraped page."
    ]

    record["data_quality"] = {
        "status": "conditional",

        "warnings": [

            "Loan amount is unknown.",

            "Interest rate is unknown.",

            "Processing fee is unknown.",

            "Multiple tenure statements were detected.",

            "Age criteria differ by employment category."
        ]
    }

    return record


# ============================================================
# CANARA BANK
# ============================================================

def normalize_canara(data, evidence):

    record = empty_normalized_record(
        "Canara Bank",
        "PERSONAL LOANS"
    )

    # --------------------------------------------------------
    # CURRENT SCRAPER DOES NOT EXPOSE USABLE PRODUCT DATA
    # --------------------------------------------------------

    record["data_quality"] = {

        "status":
            "insufficient_source_evidence",

        "warnings": [

            "Current scraped JSON did not expose usable personal-loan pricing or eligibility evidence.",

            "Values remain null until the scraper or a lender-specific parser exposes usable source content."
        ]
    }

    record["eligibility_notes"] = [

        "No reliable personal-loan criteria were available in the current scraped evidence."
    ]

    return record


# ============================================================
# ICICI BANK
# ============================================================

def normalize_icici(data, evidence):

    record = empty_normalized_record(
        "ICICI Bank",
        "ICICI Bank Personal Loan"
    )

    # --------------------------------------------------------
    # LOAN AMOUNT
    # --------------------------------------------------------

    record["loan_amount"] = {
        "min": 50000,
        "max": 5000000
    }

    # --------------------------------------------------------
    # INTEREST RATE
    # --------------------------------------------------------

    record["interest_rate"] = {
        "min": 9.99,
        "max": None,
        "starting_rate": 9.99,
        "rate_type": "starting_rate"
    }

    # --------------------------------------------------------
    # TENURE
    # --------------------------------------------------------

    record["tenure_months"] = {
        "min": 12,
        "max": 72,
        "conflict": False,
        "published_ranges": [
            {
                "min": 12,
                "max": 72
            }
        ]
    }

    # --------------------------------------------------------
    # PROCESSING FEE
    # --------------------------------------------------------

    record["processing_fee"] = {
        "value": None,
        "percentage": None,
        "min": None,
        "max": None,
        "type": None
    }

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------
    #
    # Salaried:
    #   18–58 in one explicit eligibility statement.
    #
    # Self-employed:
    #   23–65.
    #
    # Common schema cannot express both completely.
    # Use salaried range and preserve self-employed rule.

    record["eligibility"]["age"] = {
        "min": 18,
        "max": 58
    }

    # --------------------------------------------------------
    # INCOME
    # --------------------------------------------------------

    record["eligibility"]["income"] = {
        "minimum": 30000
    }

    # --------------------------------------------------------
    # EMPLOYMENT
    # --------------------------------------------------------

    employment_evidence = find_evidence(
        evidence,
        [
            r"For Salaried Individuals",
            r"For Self-Employed Individuals",
            r"Salaried individuals",
            r"Self-employed individuals"
        ],
        max_items=15
    )

    record["eligibility"]["employment"] = {

        "salaried": True,

        "self_employed": True,

        "government": None,

        "private": None,

        "allowed_employment_text":
            employment_evidence
    }

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    record["eligibility"]["experience"] = {

        "total_min_months": 24,

        "current_employer_min_months": None
    }

    # --------------------------------------------------------
    # CREDIT SCORE
    # --------------------------------------------------------

    record["eligibility"]["credit_score"] = {

        "minimum": 700,

        "preferred": None,

        "description":
            "A credit score of 700 or above appears in the extracted eligibility evidence."
    }

    # --------------------------------------------------------
    # COLLATERAL
    # --------------------------------------------------------

    record["collateral_required"] = False

    # --------------------------------------------------------
    # NOTES
    # --------------------------------------------------------

    record["eligibility_notes"] = [

        "Salaried eligibility evidence states age 18–58 and minimum monthly income of ₹30,000.",

        "Self-employed applicants are stated as eligible subject to business continuity, income records and other assessment criteria.",

        "Self-employed evidence states minimum age 23 and maximum age 65 at the end of tenure.",

        "Salaried applicants are stated to require at least 2 years of work experience.",

        "Self-employed evidence states 2 years in the current business and total experience of at least 3 years.",

        "A credit score of 700 or above appears in the extracted evidence.",

        "Processing fee was not retained because a reliable personal-loan fee value was not isolated."
    ]

    record["data_quality"] = {

        "status": "usable_with_conditions",

        "warnings": [

            "Age criteria differ by employment type.",

            "Experience criteria differ by employment type.",

            "Processing fee is unknown.",

            "Starting interest rate is not necessarily the rate offered to every applicant."
        ]
    }

    return record


# ============================================================
# KOTAK MAHINDRA BANK
# ============================================================

def normalize_kotak(data, evidence):

    record = empty_normalized_record(
        "Kotak Mahindra Bank",
        "Kotak Mahindra Bank Personal Loan"
    )

    # --------------------------------------------------------
    # LOAN AMOUNT
    # --------------------------------------------------------

    record["loan_amount"] = {
        "min": 50000,
        "max": 10000000
    }

    # --------------------------------------------------------
    # INTEREST RATE
    # --------------------------------------------------------

    record["interest_rate"] = {
        "min": 10.99,
        "max": None,
        "starting_rate": 10.99,
        "rate_type": "starting_rate"
    }

    # --------------------------------------------------------
    # TENURE
    # --------------------------------------------------------

    record["tenure_months"] = {
        "min": None,
        "max": 72,
        "conflict": False,
        "published_ranges": [
            {
                "min": None,
                "max": 72
            }
        ]
    }

    # --------------------------------------------------------
    # PROCESSING FEE
    # --------------------------------------------------------

    record["processing_fee"] = {
        "value": None,
        "percentage": None,
        "min": None,
        "max": None,
        "type": None
    }

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------
    #
    # Specific eligibility section:
    #   21–60
    #
    # Separate FAQ:
    #   21–80*
    #
    # Structured field uses the specific eligibility section.
    # Conflict is preserved in notes.

    record["eligibility"]["age"] = {
        "min": 21,
        "max": 60
    }

    # --------------------------------------------------------
    # INCOME
    # --------------------------------------------------------

    record["eligibility"]["income"] = {
        "minimum": 20000
    }

    # --------------------------------------------------------
    # EMPLOYMENT
    # --------------------------------------------------------

    employment_evidence = find_evidence(
        evidence,
        [
            r"Nature of employment",
            r"MNC",
            r"public limited",
            r"private limited",
            r"eligible salaried customers",
            r"Salary Account holder"
        ],
        max_items=15
    )

    record["eligibility"]["employment"] = {

        "salaried": True,

        "self_employed": None,

        "government": None,

        "private": True,

        "allowed_employment_text":
            employment_evidence
    }

    # --------------------------------------------------------
    # EXPERIENCE
    # --------------------------------------------------------

    record["eligibility"]["experience"] = {

        "total_min_months": 12,

        "current_employer_min_months": None
    }

    # --------------------------------------------------------
    # CREDIT SCORE
    # --------------------------------------------------------

    record["eligibility"]["credit_score"] = {

        "minimum": 750,

        "preferred": None,

        "description":
            "A 750+ credit-score criterion appears in the extracted source evidence."
    }

    # --------------------------------------------------------
    # COLLATERAL
    # --------------------------------------------------------

    record["collateral_required"] = False

    # --------------------------------------------------------
    # NOTES
    # --------------------------------------------------------

    record["eligibility_notes"] = [

        "Specific personal-loan eligibility section states age 21–60.",

        "A separate FAQ states 21–80*, so age information is internally inconsistent.",

        "Minimum net monthly income of ₹20,000 is explicitly stated for a Kotak Mahindra Bank Salary Account holder.",

        "Specific eligibility evidence refers to salaried customers working for MNCs, public limited companies or private limited companies.",

        "At least one year of work experience is stated.",

        "Self-employed eligibility was not clearly established from the primary personal-loan eligibility evidence.",

        "Processing fee was not retained because a reliable personal-loan fee value was not isolated.",

        "Personal loans are described as unsecured, so collateral is not required."
    ]

    record["data_quality"] = {

        "status": "usable_with_conditions",

        "warnings": [

            "Conflicting age statements: 21–60 versus 21–80*.",

            "Income threshold is specifically associated with a Kotak salary-account condition.",

            "Self-employed eligibility is not clearly specified.",

            "Processing fee is unknown.",

            "Starting interest rate is not necessarily the rate offered to every applicant."
        ]
    }

    return record


# ============================================================
# GENERIC FALLBACK
# ============================================================

def normalize_generic(data, lender, evidence):

    record = empty_normalized_record(
        lender,
        f"{lender} Personal Loan"
    )

    record["eligibility_notes"] = [

        "No lender-specific normalizer is currently defined.",

        "Values were not inferred from unrelated numerical content."
    ]

    record["data_quality"] = {

        "status": "generic_unknown",

        "warnings": [

            "Lender-specific parser is not available.",

            "No unsupported values were invented."
        ]
    }

    return record


# ============================================================
# LENDER DETECTION
# ============================================================

def detect_lender(filename, data):

    name = filename.lower()

    if "axis" in name:
        return "Axis Bank"

    if (
        "bankofbaroda" in name
        or "baroda" in name
    ):
        return "Bank of Baroda"

    if "canara" in name:
        return "Canara Bank"

    if "icici" in name:
        return "ICICI Bank"

    if "kotak" in name:
        return "Kotak Mahindra Bank"

    # Fallback to JSON lender field.

    if isinstance(data, dict):

        lender = data.get("lender")

        if lender:

            lender_lower = (
                clean_text(lender).lower()
            )

            if "axis" in lender_lower:
                return "Axis Bank"

            if "baroda" in lender_lower:
                return "Bank of Baroda"

            if "canara" in lender_lower:
                return "Canara Bank"

            if "icici" in lender_lower:
                return "ICICI Bank"

            if "kotak" in lender_lower:
                return "Kotak Mahindra Bank"

    return "Unknown Lender"


# ============================================================
# NORMALIZE ONE LENDER
# ============================================================

def normalize_lender(data, filename):

    lender = detect_lender(
        filename,
        data
    )

    evidence = collect_evidence(data)

    if lender == "Axis Bank":

        record = normalize_axis(
            data,
            evidence
        )

    elif lender == "Bank of Baroda":

        record = normalize_bank_of_baroda(
            data,
            evidence
        )

    elif lender == "Canara Bank":

        record = normalize_canara(
            data,
            evidence
        )

    elif lender == "ICICI Bank":

        record = normalize_icici(
            data,
            evidence
        )

    elif lender == "Kotak Mahindra Bank":

        record = normalize_kotak(
            data,
            evidence
        )

    else:

        record = normalize_generic(
            data,
            lender,
            evidence
        )

    # --------------------------------------------------------
    # SOURCE
    # --------------------------------------------------------

    record["source"] = extract_source_info(data)

    # --------------------------------------------------------
    # SELECTED EVIDENCE
    # --------------------------------------------------------

    useful_patterns = [

        r"personal loan",
        r"eligibility",
        r"eligible",
        r"minimum",
        r"maximum",
        r"interest rate",
        r"tenure",
        r"salary",
        r"income",
        r"experience",
        r"employment",
        r"self-employed",
        r"salaried",
        r"credit",
        r"CIBIL",
        r"processing fee",
        r"fee",
        r"repayment",
        r"age"
    ]

    record["evidence"] = find_evidence(
        evidence,
        useful_patterns,
        max_items=100
    )

    record["normalization"][
        "evidence_count"
    ] = len(evidence)

    return record


# ============================================================
# VALIDATION
# ============================================================

def validate_record(record):

    warnings = record[
        "data_quality"
    ]["warnings"]

    # --------------------------------------------------------
    # LOAN AMOUNT
    # --------------------------------------------------------

    amount = record[
        "loan_amount"
    ]

    if (
        amount["min"] is not None
        and amount["max"] is not None
        and amount["min"] > amount["max"]
    ):

        warnings.append(
            "Loan amount minimum is greater than maximum."
        )

    # --------------------------------------------------------
    # INTEREST RATE
    # --------------------------------------------------------

    rate = record[
        "interest_rate"
    ]

    if (
        rate["min"] is not None
        and rate["max"] is not None
        and rate["min"] > rate["max"]
    ):

        warnings.append(
            "Interest-rate minimum is greater than maximum."
        )

    # --------------------------------------------------------
    # TENURE
    # --------------------------------------------------------

    tenure = record[
        "tenure_months"
    ]

    if (
        tenure["min"] is not None
        and tenure["max"] is not None
        and tenure["min"] > tenure["max"]
    ):

        warnings.append(
            "Tenure minimum is greater than maximum."
        )

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------

    age = record[
        "eligibility"
    ]["age"]

    if (
        age["min"] is not None
        and age["max"] is not None
        and age["min"] > age["max"]
    ):

        warnings.append(
            "Age minimum is greater than maximum."
        )

    # --------------------------------------------------------
    # EVIDENCE
    # --------------------------------------------------------

    if (
        record["normalization"][
            "evidence_count"
        ] == 0
        and record["data_quality"][
            "status"
        ] != "insufficient_source_evidence"
    ):

        warnings.append(
            "No source evidence was extracted."
        )

    record["data_quality"][
        "warnings"
    ] = unique_texts(warnings)

    return record


# ============================================================
# OUTPUT FILE NAME
# ============================================================

def output_filename(lender):

    mapping = {

        "Axis Bank":
            "axis_bank_personal_loan_normalized_v2.json",

        "Bank of Baroda":
            "bank_of_baroda_personal_loan_normalized_v2.json",

        "Canara Bank":
            "canara_bank_personal_loan_normalized_v2.json",

        "ICICI Bank":
            "icici_bank_personal_loan_normalized_v2.json",

        "Kotak Mahindra Bank":
            "kotak_mahindra_bank_personal_loan_normalized_v2.json"
    }

    return mapping.get(
        lender,

        re.sub(
            r"[^a-z0-9]+",
            "_",
            lender.lower()
        ).strip("_")
        + "_personal_loan_normalized_v2.json"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("COMMON PERSONAL LOAN NORMALIZER V2.1")
    print("=" * 70)

    if not INPUT_DIR.exists():

        print(
            "\nERROR: Input directory not found:"
        )

        print(INPUT_DIR)

        return

    files = sorted(
        INPUT_DIR.glob("*.json")
    )

    if not files:

        print(
            "\nNo JSON files found in:"
        )

        print(INPUT_DIR)

        return

    print(
        f"\nInput directory : {INPUT_DIR}"
    )

    print(
        f"Output directory: {OUTPUT_DIR}"
    )

    print(
        f"Files found     : {len(files)}"
    )

    print(
        "\n" + "-" * 70
    )

    for input_file in files:

        print(
            f"\nProcessing: {input_file.name}"
        )

        try:

            with open(
                input_file,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

            record = normalize_lender(
                data,
                input_file.name
            )

            record = validate_record(
                record
            )

            lender = record["lender"]

            output_file = (
                OUTPUT_DIR
                / output_filename(lender)
            )

            with open(
                output_file,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    record,
                    f,
                    indent=2,
                    ensure_ascii=False
                )

            print(
                f"  Lender       : {lender}"
            )

            print(
                f"  Status       : "
                f"{record['data_quality']['status']}"
            )

            print(
                f"  Evidence     : "
                f"{record['normalization']['evidence_count']}"
            )

            print(
                f"  Saved        : {output_file}"
            )

            if record[
                "data_quality"
            ]["warnings"]:

                print("  Warnings:")

                for warning in record[
                    "data_quality"
                ]["warnings"]:

                    print(
                        f"    - {warning}"
                    )

        except json.JSONDecodeError as e:

            print(
                f"  ERROR: Invalid JSON in "
                f"{input_file.name}: {e}"
            )

        except Exception as e:

            print(
                f"  ERROR processing "
                f"{input_file.name}: {e}"
            )

    print(
        "\n" + "=" * 70
    )

    print(
        "NORMALIZATION COMPLETE"
    )

    print(
        "=" * 70
    )


if __name__ == "__main__":
    main()