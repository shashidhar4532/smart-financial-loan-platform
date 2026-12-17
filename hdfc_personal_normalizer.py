import json
import re
from pathlib import Path
from datetime import datetime, timezone


# =========================================================
# CONFIGURATION
# =========================================================

INPUT_FILE = Path(
    "data/processed/hdfc_personal_loan_v2.json"
)

OUTPUT_FILE = Path(
    "data/normalized/hdfc_bank_personal_loan_normalized_v2.json"
)


# =========================================================
# GENERAL HELPERS
# =========================================================

def clean_text(value):
    if value is None:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value)
    ).strip()


def parse_number(value):
    if value is None:
        return None

    value = str(value).replace(",", "").strip()

    try:
        return float(value)
    except ValueError:
        return None


# =========================================================
# PAGE TEXT
# =========================================================

def get_page_text(page):

    parts = []

    # -----------------------------------------------------
    # PRIMARY: relevant_text
    # -----------------------------------------------------

    relevant_text = page.get(
        "relevant_text",
        []
    )

    if isinstance(relevant_text, list):

        for item in relevant_text:

            if isinstance(item, str):

                text = clean_text(item)

                if text:
                    parts.append(text)

    elif isinstance(relevant_text, str):

        text = clean_text(
            relevant_text
        )

        if text:
            parts.append(text)

    # -----------------------------------------------------
    # FALLBACK: text
    # -----------------------------------------------------

    if page.get("text"):

        text = clean_text(
            page["text"]
        )

        if text:
            parts.append(text)

    # -----------------------------------------------------
    # FALLBACK: discovery
    # -----------------------------------------------------

    discovery = page.get(
        "discovery",
        {}
    )

    if isinstance(discovery, dict):

        for value in discovery.values():

            if isinstance(value, list):

                for item in value:

                    if isinstance(item, str):

                        text = clean_text(item)

                        if text:
                            parts.append(text)

            elif isinstance(value, str):

                text = clean_text(value)

                if text:
                    parts.append(text)

    # -----------------------------------------------------
    # Remove duplicates
    # -----------------------------------------------------

    unique_parts = []

    seen = set()

    for part in parts:

        if part not in seen:

            seen.add(part)

            unique_parts.append(part)

    return " ".join(unique_parts)


def get_all_pages(data):

    pages = data.get(
        "pages",
        {}
    )

    if isinstance(pages, dict):
        return pages

    return {}


def get_all_page_text(data):

    pages = get_all_pages(
        data
    )

    result = {}

    for page_name, page in pages.items():

        if not isinstance(page, dict):
            continue

        result[page_name] = get_page_text(
            page
        )

    return result


def first_matching_page(
    page_texts,
    page_order,
    patterns
):

    for page_name in page_order:

        text = page_texts.get(
            page_name,
            ""
        )

        if not text:
            continue

        for pattern in patterns:

            match = re.search(
                pattern,
                text,
                re.IGNORECASE
            )

            if match:

                return (
                    page_name,
                    text,
                    match
                )

    return (
        None,
        None,
        None
    )


# =========================================================
# LOAN AMOUNT
# =========================================================

def extract_loan_amount(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        "min": None,

        "max": None,

        "currency": "INR",

        "original_text": None,

        "source_page": None
    }

    page_order = [

        "main_product",

        "salaried",

        "eligibility"
    ]

    patterns = [

        r"₹\s*([\d,]+)"
        r"\s*(?:to|-|–)\s*"
        r"₹?\s*([\d,.]+)\s*"
        r"(lakh|lakhs|crore|crores)",

        r"from\s+₹\s*([\d,]+)"
        r"\s*(?:to|-|–)\s*"
        r"₹?\s*([\d,.]+)\s*"
        r"(lakh|lakhs|crore|crores)"
    ]

    page_name, text, match = first_matching_page(
        page_texts,
        page_order,
        patterns
    )

    if match:

        minimum = parse_number(
            match.group(1)
        )

        maximum = parse_number(
            match.group(2)
        )

        unit = match.group(3).lower()

        if minimum is not None:

            minimum = int(
                minimum
            )

        if maximum is not None:

            if unit in (
                "lakh",
                "lakhs"
            ):

                maximum *= 100000

            elif unit in (
                "crore",
                "crores"
            ):

                maximum *= 10000000

            maximum = int(
                maximum
            )

        result["min"] = minimum

        result["max"] = maximum

        result["original_text"] = (
            match.group(0)
        )

        result["source_page"] = (
            page_name
        )

        return result

    # -----------------------------------------------------
    # Fallback:
    # ₹25,000 to ₹50,00,000
    # -----------------------------------------------------

    for page_name in page_order:

        text = page_texts.get(
            page_name,
            ""
        )

        match = re.search(
            r"₹\s*([\d,]+)"
            r"\s*(?:to|-|–)\s*"
            r"₹\s*([\d,]+)",
            text,
            re.IGNORECASE
        )

        if match:

            return {

                "min": int(
                    match.group(1)
                    .replace(",", "")
                ),

                "max": int(
                    match.group(2)
                    .replace(",", "")
                ),

                "currency": "INR",

                "original_text":
                    match.group(0),

                "source_page":
                    page_name
            }

    return result


# =========================================================
# INTEREST RATE
# =========================================================

def extract_interest_rate(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        "starting_rate": None,

        "maximum_rate": None,

        "rate_type": "unknown",

        "original_text": None,

        "source_page": None
    }

    page_order = [

        "rates_and_fees",

        "main_product",

        "salaried"
    ]

    # -----------------------------------------------------
    # Explicit range
    # -----------------------------------------------------

    range_patterns = [

        r"Rate\s+of\s+Interest"
        r".{0,100}?"
        r"(\d+(?:\.\d+)?)\s*%"
        r"\s*[-–to]+\s*"
        r"(\d+(?:\.\d+)?)\s*%",

        r"Interest\s+Rate"
        r".{0,100}?"
        r"(\d+(?:\.\d+)?)\s*%"
        r"\s*[-–to]+\s*"
        r"(\d+(?:\.\d+)?)\s*%"
    ]

    page_name, text, match = first_matching_page(
        page_texts,
        page_order,
        range_patterns
    )

    if match:

        result["starting_rate"] = float(
            match.group(1)
        )

        result["maximum_rate"] = float(
            match.group(2)
        )

        result["rate_type"] = (
            "published_range"
        )

        result["original_text"] = (
            match.group(0)
        )

        result["source_page"] = (
            page_name
        )

        return result

    # -----------------------------------------------------
    # Starting rate
    # -----------------------------------------------------

    starting_patterns = [

        r"starting\s+at\s+"
        r"(\d+(?:\.\d+)?)\s*%",

        r"starting\s+from\s+"
        r"(\d+(?:\.\d+)?)\s*%",

        r"starting\s+"
        r"from\s+"
        r"(\d+(?:\.\d+)?)\s*%"
    ]

    page_name, text, match = first_matching_page(
        page_texts,
        page_order,
        starting_patterns
    )

    if match:

        result["starting_rate"] = float(
            match.group(1)
        )

        result["rate_type"] = (
            "published_starting_rate"
        )

        result["original_text"] = (
            match.group(0)
        )

        result["source_page"] = (
            page_name
        )

        return result

    return result


# =========================================================
# TENURE
# =========================================================

def extract_tenure(data):

    page_texts = get_all_page_text(
        data
    )

    ranges = []

    for page_name, text in page_texts.items():

        if not text:
            continue

        patterns = [

            r"(\d+)\s*Months?"
            r"\s*(?:to|-|–)\s*"
            r"(\d+)\s*Months?",

            r"(\d+)\s*[-–]\s*"
            r"(\d+)\s*Months?",

            r"(\d+)\s*[-–]\s*"
            r"(\d+)\s*Years?",

            r"(\d+)\s*Years?"
            r"\s*to\s*"
            r"(\d+)\s*Years?"
        ]

        for pattern in patterns:

            matches = re.finditer(
                pattern,
                text,
                re.IGNORECASE
            )

            for match in matches:

                minimum = int(
                    match.group(1)
                )

                maximum = int(
                    match.group(2)
                )

                # Convert years to months
                if (
                    "year"
                    in match.group(0).lower()
                ):

                    minimum *= 12

                    maximum *= 12

                # Sanity check
                if (
                    minimum > 0
                    and maximum >= minimum
                    and maximum <= 120
                ):

                    ranges.append({

                        "min_months":
                            minimum,

                        "max_months":
                            maximum,

                        "original_text":
                            match.group(0),

                        "source_page":
                            page_name
                    })

    # -----------------------------------------------------
    # Remove duplicates
    # -----------------------------------------------------

    unique = []

    seen = set()

    for item in ranges:

        key = (

            item["min_months"],

            item["max_months"],

            item["source_page"]
        )

        if key not in seen:

            seen.add(key)

            unique.append(item)

    # -----------------------------------------------------
    # Nothing found
    # -----------------------------------------------------

    if not unique:

        return {

            "min_months": None,

            "max_months": None,

            "original_text": [],

            "source_page": None,

            "published_ranges": [],

            "status": "unknown"
        }

    # -----------------------------------------------------
    # Detect conflicting ranges
    # -----------------------------------------------------

    distinct_ranges = set(

        (
            item["min_months"],
            item["max_months"]
        )

        for item in unique
    )

    if len(distinct_ranges) > 1:

        status = (
            "conflicting_source_values"
        )

    else:

        status = "consistent"

    primary = unique[0]

    return {

        "min_months":
            primary["min_months"],

        "max_months":
            primary["max_months"],

        "original_text": [

            item["original_text"]

            for item in unique
        ],

        "source_page":
            primary["source_page"],

        "published_ranges":
            unique,

        "status":
            status
    }


# =========================================================
# PROCESSING FEE
# =========================================================

def extract_processing_fee(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        "original_text": None,

        "percentage": None,

        "fixed_amount": None,

        "minimum_amount": None,

        "maximum_amount": None,

        "source_page": None
    }

    page_order = [

        "rates_and_fees",

        "main_product",

        "salaried"
    ]

    for page_name in page_order:

        text = page_texts.get(
            page_name,
            ""
        )

        if not text:
            continue

        # -------------------------------------------------
        # Percentage
        # -------------------------------------------------

        percentage_match = re.search(

            r"processing\s+fee"
            r".{0,100}?"
            r"(\d+(?:\.\d+)?)\s*%",

            text,

            re.IGNORECASE
        )

        # -------------------------------------------------
        # Maximum fixed fee
        # -------------------------------------------------

        fixed_match = re.search(

            r"processing\s+"
            r"(?:charges?|fee)"
            r".{0,100}?"
            r"(?:up\s+to|maximum\s+of)"
            r"\s*₹\s*([\d,]+)",

            text,

            re.IGNORECASE
        )

        if (
            percentage_match
            or fixed_match
        ):

            if percentage_match:

                result[
                    "original_text"
                ] = (
                    percentage_match.group(0)
                )

                result[
                    "percentage"
                ] = float(
                    percentage_match.group(1)
                )

            if fixed_match:

                result[
                    "original_text"
                ] = (
                    fixed_match.group(0)
                )

                result[
                    "maximum_amount"
                ] = int(
                    fixed_match.group(1)
                    .replace(",", "")
                )

            result[
                "source_page"
            ] = page_name

            return result

    return result


# =========================================================
# AGE
# =========================================================

def extract_age(data):

    page_texts = get_all_page_text(
        data
    )

    patterns = [

        r"Age\s*:\s*"
        r"(\d+)\s*(?:to|-|–)\s*"
        r"(\d+)\s*years?",

        r"aged\s+"
        r"(\d+)\s*(?:to|-|–)\s*"
        r"(\d+)\s*years?"
    ]

    page_name, text, match = first_matching_page(

        page_texts,

        [
            "eligibility",
            "main_product",
            "salaried"
        ],

        patterns
    )

    if match:

        return {

            "min":
                int(match.group(1)),

            "max":
                int(match.group(2)),

            "original_text":
                match.group(0),

            "source_page":
                page_name
        }

    return {

        "min": None,

        "max": None,

        "original_text": None,

        "source_page": None
    }


# =========================================================
# INCOME
# =========================================================

def extract_income(data):

    page_texts = get_all_page_text(
        data
    )

    patterns = [

        r"minimum\s+monthly\s+net\s+income"
        r".{0,50}?₹\s*([\d,]+)",

        r"minimum\s+net\s+monthly\s+income"
        r".{0,50}?₹\s*([\d,]+)",

        r"minimum\s+salary"
        r".{0,50}?₹\s*([\d,]+)",

        r"Salary\s*:\s*[≥>=]*\s*"
        r"₹\s*([\d,]+)",

        r"net\s+income\s+of"
        r"\s*₹\s*([\d,]+)"
    ]

    page_name, text, match = first_matching_page(

        page_texts,

        [
            "eligibility",
            "main_product",
            "salaried"
        ],

        patterns
    )

    if match:

        amount = int(
            match.group(1)
            .replace(",", "")
        )

        return {

            "general_minimum":
                amount,

            "employment_specific": {},

            "original_text": [
                match.group(0)
            ],

            "source_page":
                page_name
        }

    return {

        "general_minimum": None,

        "employment_specific": {},

        "original_text": [],

        "source_page": None
    }


# =========================================================
# EXPERIENCE
# =========================================================

def extract_experience(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        "total_months_minimum":
            None,

        "current_employer_months_minimum":
            None,

        "employment_specific": {},

        "original_text": [],

        "source_page": None
    }

    page_order = [

        "eligibility",

        "main_product",

        "salaried"
    ]

    for page_name in page_order:

        text = page_texts.get(
            page_name,
            ""
        )

        if not text:
            continue

        # -------------------------------------------------
        # Total experience
        # -------------------------------------------------

        total_patterns = [

            r"minimum\s+of\s+"
            r"(\d+)\s*years?"
            r".{0,100}?"
            r"total\s*work\s*experience",

            r"(\d+)\s*years?"
            r".{0,80}?"
            r"total\s*work\s*experience",

            r"employed\s+for\s+at\s+least\s+"
            r"(\d+)\s*years?"
        ]

        for pattern in total_patterns:

            match = re.search(

                pattern,

                text,

                re.IGNORECASE
            )

            if match:

                result[
                    "total_months_minimum"
                ] = (
                    int(match.group(1))
                    * 12
                )

                result[
                    "original_text"
                ].append(
                    match.group(0)
                )

                result[
                    "source_page"
                ] = page_name

                break

        # -------------------------------------------------
        # Current employer
        # -------------------------------------------------

        current_patterns = [

            r"at\s+least\s+"
            r"(\d+)\s*years?"
            r".{0,80}?"
            r"current\s+"
            r"(?:employer|organisation|organization)",

            r"minimum\s+of\s+"
            r"(\d+)\s*years?"
            r".{0,80}?"
            r"current\s+"
            r"(?:employer|organisation|organization)"
        ]

        for pattern in current_patterns:

            match = re.search(

                pattern,

                text,

                re.IGNORECASE
            )

            if match:

                result[
                    "current_employer_months_minimum"
                ] = (
                    int(match.group(1))
                    * 12
                )

                result[
                    "original_text"
                ].append(
                    match.group(0)
                )

                result[
                    "source_page"
                ] = page_name

                break

        if (
            result[
                "total_months_minimum"
            ] is not None
            and
            result[
                "current_employer_months_minimum"
            ] is not None
        ):

            return result

    return result


# =========================================================
# CREDIT SCORE
# =========================================================

def extract_credit_score(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        "minimum": None,

        "ideal": None,

        "type": "unknown",

        "original_text": None,

        "source_page": None
    }

    # -----------------------------------------------------
    # IDEAL SCORE
    # -----------------------------------------------------

    for page_name in [

        "eligibility",

        "main_product",

        "salaried"
    ]:

        text = page_texts.get(
            page_name,
            ""
        )

        if not text:
            continue

        ideal_patterns = [

            r"(?:above\s+)?"
            r"(\d{3})"
            r".{0,40}?"
            r"ideal",

            r"credit\s+score"
            r".{0,60}?"
            r"(\d{3})"
            r".{0,20}?"
            r"ideal"
        ]

        for pattern in ideal_patterns:

            match = re.search(

                pattern,

                text,

                re.IGNORECASE
            )

            if match:

                result[
                    "ideal"
                ] = int(
                    match.group(1)
                )

                result[
                    "type"
                ] = "ideal"

                result[
                    "original_text"
                ] = match.group(0)

                result[
                    "source_page"
                ] = page_name

                return result

    # -----------------------------------------------------
    # EXPLICIT MINIMUM
    # -----------------------------------------------------

    for page_name in [

        "eligibility",

        "main_product",

        "salaried"
    ]:

        text = page_texts.get(
            page_name,
            ""
        )

        minimum_patterns = [

            r"minimum\s+credit\s+score"
            r".{0,50}?"
            r"(\d{3})",

            r"minimum\s+score"
            r".{0,50}?"
            r"(\d{3})"
        ]

        for pattern in minimum_patterns:

            match = re.search(

                pattern,

                text,

                re.IGNORECASE
            )

            if match:

                result[
                    "minimum"
                ] = int(
                    match.group(1)
                )

                result[
                    "type"
                ] = "minimum"

                result[
                    "original_text"
                ] = match.group(0)

                result[
                    "source_page"
                ] = page_name

                return result

    return result


# =========================================================
# EMPLOYMENT
# =========================================================

def extract_employment(data):

    page_texts = get_all_page_text(
        data
    )

    result = {

        # None = not specified
        # True = explicitly eligible
        # False = explicitly not eligible

        "salaried": None,

        "self_employed": None,

        "allowed_employment_text": [],

        "source_pages": []
    }

    page_order = [

        "eligibility",

        "main_product",

        "salaried"
    ]

    # -----------------------------------------------------
    # CHECK EACH PAGE
    # -----------------------------------------------------

    for page_name in page_order:

        text = page_texts.get(
            page_name,
            ""
        )

        if not text:
            continue

        lower = text.lower()

        # =================================================
        # SALARIED
        # =================================================

        salaried_patterns = [

            "salaried individuals",

            "salaried individual",

            "salaried employees",

            "salaried applicant",

            "salaried applicants",

            "salaried person"
        ]

        if any(
            pattern in lower
            for pattern in salaried_patterns
        ):

            result[
                "salaried"
            ] = True

            if page_name not in result[
                "source_pages"
            ]:

                result[
                    "source_pages"
                ].append(
                    page_name
                )

        # =================================================
        # SELF-EMPLOYED — EXPLICITLY NOT ELIGIBLE
        # =================================================

        self_employed_not_eligible_patterns = [

            "self-employed individuals are not eligible",

            "self employed individuals are not eligible",

            "self-employed individuals not eligible",

            "self employed individuals not eligible",

            "self-employed are not eligible",

            "self employed are not eligible",

            "self-employed applicants are not eligible",

            "self employed applicants are not eligible",

            "self-employed applicants not eligible",

            "self employed applicants not eligible",

            "self-employed not eligible",

            "self employed not eligible",

            "not eligible for self-employed",

            "not eligible for self employed",

            "not eligible to self-employed",

            "not eligible to self employed",

            "self-employed persons are not eligible",

            "self employed persons are not eligible",

            "self-employed customers are not eligible",

            "self employed customers are not eligible"
        ]

        if any(
            pattern in lower
            for pattern in
            self_employed_not_eligible_patterns
        ):

            result[
                "self_employed"
            ] = False

            if page_name not in result[
                "source_pages"
            ]:

                result[
                    "source_pages"
                ].append(
                    page_name
                )

        # =================================================
        # SELF-EMPLOYED — EXPLICITLY ELIGIBLE
        # =================================================

        self_employed_eligible_patterns = [

            "self-employed individuals are eligible",

            "self employed individuals are eligible",

            "self-employed applicants are eligible",

            "self employed applicants are eligible",

            "self-employed are eligible",

            "self employed are eligible",

            "eligible self-employed",

            "eligible self employed"
        ]

        if any(
            pattern in lower
            for pattern in
            self_employed_eligible_patterns
        ):

            result[
                "self_employed"
            ] = True

            if page_name not in result[
                "source_pages"
            ]:

                result[
                    "source_pages"
                ].append(
                    page_name
                )

        # =================================================
        # PRIVATE LIMITED
        # =================================================

        if (
            "private limited companies"
            in lower
        ):

            statement = (
                "Employees of private "
                "limited companies"
            )

            if statement not in result[
                "allowed_employment_text"
            ]:

                result[
                    "allowed_employment_text"
                ].append(
                    statement
                )

            if page_name not in result[
                "source_pages"
            ]:

                result[
                    "source_pages"
                ].append(
                    page_name
                )

        # =================================================
        # PUBLIC SECTOR
        # =================================================

        if (
            "public sector undertakings"
            in lower
        ):

            statement = (
                "Employees of public "
                "sector undertakings"
            )

            if statement not in result[
                "allowed_employment_text"
            ]:

                result[
                    "allowed_employment_text"
                ].append(
                    statement
                )

            if page_name not in result[
                "source_pages"
            ]:

                result[
                    "source_pages"
                ].append(
                    page_name
                )

    return result


# =========================================================
# SOURCES
# =========================================================

def extract_sources(data):

    sources = []

    pages = get_all_pages(
        data
    )

    for page_name, page in pages.items():

        if not isinstance(page, dict):
            continue

        sources.append({

            "page":
                page_name,

            "url":
                page.get("url"),

            "status_code":
                page.get("status_code"),

            "success":
                page.get("success"),

            "retrieved_at_utc":
                page.get(
                    "retrieved_at_utc"
                ),

            "title":
                page.get(
                    "page_title"
                )
        })

    return sources


# =========================================================
# VALIDATION
# =========================================================

def validate_normalized_record(record):

    warnings = []

    product = record.get(
        "product",
        {}
    )

    eligibility = record.get(
        "eligibility",
        {}
    )

    loan_amount = product.get(
        "loan_amount",
        {}
    )

    interest_rate = product.get(
        "interest_rate",
        {}
    )

    tenure = product.get(
        "tenure",
        {}
    )

    # -----------------------------------------------------
    # Loan amount
    # -----------------------------------------------------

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
            "Loan amount minimum is greater "
            "than maximum."
        )

    # -----------------------------------------------------
    # Interest rate
    # -----------------------------------------------------

    starting = interest_rate.get(
        "starting_rate"
    )

    maximum_rate = interest_rate.get(
        "maximum_rate"
    )

    if (
        starting is not None
        and maximum_rate is not None
        and starting > maximum_rate
    ):

        warnings.append(
            "Interest starting rate is greater "
            "than maximum rate."
        )

    # -----------------------------------------------------
    # Age
    # -----------------------------------------------------

    age = eligibility.get(
        "age",
        {}
    )

    age_min = age.get(
        "min"
    )

    age_max = age.get(
        "max"
    )

    if (
        age_min is not None
        and age_max is not None
        and age_min > age_max
    ):

        warnings.append(
            "Age minimum is greater than maximum."
        )

    # -----------------------------------------------------
    # Tenure conflict
    # -----------------------------------------------------

    if (
        tenure.get("status")
        ==
        "conflicting_source_values"
    ):

        warnings.append(
            "Multiple published tenure ranges "
            "were found on HDFC pages."
        )

    return warnings


# =========================================================
# BUILD NORMALIZED RECORD
# =========================================================

def normalize_hdfc(data):

    record = {

        "lender":
            "HDFC Bank",

        "category":
            "Personal Loan",

        "product_name":
            "HDFC Bank Personal Loan",

        "product": {

            "loan_amount":
                extract_loan_amount(data),

            "interest_rate":
                extract_interest_rate(data),

            "tenure":
                extract_tenure(data),

            "processing_fee":
                extract_processing_fee(data)
        },

        "eligibility": {

            "age":
                extract_age(data),

            "income":
                extract_income(data),

            "experience":
                extract_experience(data),

            "credit_score":
                extract_credit_score(data),

            "employment":
                extract_employment(data)
        },

        "sources":
            extract_sources(data),

        "normalized_at_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "scraped_json_file":
            str(INPUT_FILE)
    }

    warnings = validate_normalized_record(
        record
    )

    record["validation"] = {

        "valid":
            len(warnings) == 0,

        "warnings":
            warnings
    }

    return record


# =========================================================
# MAIN
# =========================================================

def main():

    print("=" * 60)

    print(
        "HDFC PERSONAL LOAN NORMALIZER V2"
    )

    print("=" * 60)

    print(
        f"\nReading:\n{INPUT_FILE}"
    )

    print(
        f"\nOutput:\n{OUTPUT_FILE}"
    )

    # -----------------------------------------------------
    # Verify input
    # -----------------------------------------------------

    if not INPUT_FILE.exists():

        raise FileNotFoundError(

            f"Input file not found:\n"
            f"{INPUT_FILE}"
        )

    # -----------------------------------------------------
    # Load raw scraper JSON
    # -----------------------------------------------------

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    pages = data.get(
        "pages",
        {}
    )

    print(
        f"\nFound {len(pages)} pages."
    )

    # -----------------------------------------------------
    # Normalize
    # -----------------------------------------------------

    normalized = normalize_hdfc(
        data
    )

    # -----------------------------------------------------
    # Create output directory
    # -----------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # -----------------------------------------------------
    # Save normalized JSON
    # -----------------------------------------------------

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            normalized,
            file,
            indent=2,
            ensure_ascii=False
        )

    # -----------------------------------------------------
    # Verify output
    # -----------------------------------------------------

    if not OUTPUT_FILE.exists():

        raise RuntimeError(
            "ERROR: Normalized JSON file "
            "was not created."
        )

    with open(
        OUTPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        saved_data = json.load(file)

    print(
        "\n[VERIFIED] Normalized JSON "
        "was successfully written."
    )

    print(
        f"[FILE] {OUTPUT_FILE}"
    )

    # -----------------------------------------------------
    # Summary
    # -----------------------------------------------------

    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)

    print("\nLoan Amount:")

    print(
        saved_data[
            "product"
        ][
            "loan_amount"
        ]
    )

    print("\nInterest Rate:")

    print(
        saved_data[
            "product"
        ][
            "interest_rate"
        ]
    )

    print("\nTenure:")

    print(
        saved_data[
            "product"
        ][
            "tenure"
        ]
    )

    print("\nProcessing Fee:")

    print(
        saved_data[
            "product"
        ][
            "processing_fee"
        ]
    )

    print("\nAge:")

    print(
        saved_data[
            "eligibility"
        ][
            "age"
        ]
    )

    print("\nIncome:")

    print(
        saved_data[
            "eligibility"
        ][
            "income"
        ]
    )

    print("\nExperience:")

    print(
        saved_data[
            "eligibility"
        ][
            "experience"
        ]
    )

    print("\nCredit Score:")

    print(
        saved_data[
            "eligibility"
        ][
            "credit_score"
        ]
    )

    print("\nEmployment:")

    print(
        saved_data[
            "eligibility"
        ][
            "employment"
        ]
    )

    print("\nValidation:")

    print(
        saved_data[
            "validation"
        ]
    )

    print("\n" + "=" * 60)
    print("DONE")
    print("=" * 60)


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":

    main()