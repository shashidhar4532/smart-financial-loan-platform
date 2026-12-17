import json
import re
from pathlib import Path
from datetime import datetime


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_DIR = Path("data/processed/sbi")
OUTPUT_DIR = Path("data/normalized")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# BASIC HELPERS
# ============================================================

def clean_text(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip()

    return str(value).strip()


def to_number(value):
    """
    Convert common Indian financial strings into numbers.

    Examples:
        "₹ 50 lakh" -> 5000000
        "₹25,000"   -> 25000
        "10.5%"     -> 10.5
        "2 years"   -> 2
    """

    if value is None:
        return None

    if isinstance(value, (int, float)):
        return value

    text = clean_text(value).lower()

    if not text:
        return None

    # Remove commas and currency symbols
    text = text.replace(",", "")
    text = text.replace("₹", "")
    text = text.replace("rs.", "")
    text = text.replace("rs", "").strip()

    # lakh
    lakh_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs)", text)
    if lakh_match:
        return float(lakh_match.group(1)) * 100000

    # crore
    crore_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:crore|crores|cr)", text)
    if crore_match:
        return float(crore_match.group(1)) * 10000000

    # percentage / normal number
    number_match = re.search(r"-?\d+(?:\.\d+)?", text)

    if number_match:
        return float(number_match.group(0))

    return None


def normalize_number(value):
    number = to_number(value)

    if number is None:
        return None

    if float(number).is_integer():
        return int(number)

    return number


def get_all_text(data):
    """
    Recursively collect textual values from the raw JSON.
    """

    result = []

    if isinstance(data, dict):
        for key, value in data.items():
            result.append(str(key))
            result.extend(get_all_text(value))

    elif isinstance(data, list):
        for item in data:
            result.extend(get_all_text(item))

    elif isinstance(data, str):
        result.append(data)

    return result


def find_values(data, target_keys):
    """
    Recursively find values for specific keys.
    """

    results = []

    if isinstance(data, dict):

        for key, value in data.items():

            if key.lower() in target_keys:
                results.append(value)

            results.extend(find_values(value, target_keys))

    elif isinstance(data, list):

        for item in data:
            results.extend(find_values(item, target_keys))

    return results


def unique_list(values):
    output = []

    for value in values:
        value = clean_text(value)

        if value and value not in output:
            output.append(value)

    return output


# ============================================================
# SOURCE INFORMATION
# ============================================================

def get_source_url(data):
    possible_keys = {
        "source_url",
        "url",
        "page_url",
        "source",
        "source_page"
    }

    values = find_values(data, possible_keys)

    for value in values:
        if isinstance(value, str) and value.startswith("http"):
            return value

    return None


def get_retrieved_date(data):
    possible_keys = {
        "retrieved_at",
        "retrieved_date",
        "scraped_at",
        "scraped_date",
        "timestamp"
    }

    values = find_values(data, possible_keys)

    for value in values:
        value = clean_text(value)

        if value:
            return value

    return datetime.now().isoformat()


# ============================================================
# LOAN AMOUNT
# ============================================================

def normalize_loan_amount(data):

    minimum = None
    maximum = None
    original_text = []

    values = find_values(
        data,
        {
            "loan_amount",
            "loan_amount_range",
            "amount",
            "loan_range",
            "loan_amounts"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                if "min" in key_lower:
                    parsed = to_number(val)

                    if parsed is not None:
                        minimum = parsed

                elif "max" in key_lower:
                    parsed = to_number(val)

                    if parsed is not None:
                        maximum = parsed

                elif isinstance(val, str):
                    original_text.append(val)

        elif isinstance(value, str):

            text = clean_text(value)

            if text:
                original_text.append(text)

            # ₹25,000 to ₹50 lakh
            matches = re.findall(
                r"(?:₹|rs\.?|inr)?\s*([\d,.]+)\s*(lakh|lac|crore|cr)?",
                text.lower()
            )

            numbers = []

            for number, unit in matches:

                try:
                    value_num = float(number.replace(",", ""))

                    if unit in ("lakh", "lac"):
                        value_num *= 100000

                    elif unit in ("crore", "cr"):
                        value_num *= 10000000

                    numbers.append(value_num)

                except ValueError:
                    pass

            if len(numbers) >= 2:

                if minimum is None:
                    minimum = numbers[0]

                if maximum is None:
                    maximum = numbers[-1]

    return {
        "min": normalize_number(minimum),
        "max": normalize_number(maximum),
        "currency": "INR",
        "original_text": unique_list(original_text)
    }


# ============================================================
# INTEREST RATE
# ============================================================

def normalize_interest_rate(data):

    starting_rate = None
    maximum_rate = None
    rate_type = "unknown"
    original_text = []

    values = find_values(
        data,
        {
            "interest_rate",
            "interest_rates",
            "rate",
            "rates"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                parsed = to_number(val)

                if parsed is None:
                    continue

                if "start" in key_lower or "min" in key_lower:
                    starting_rate = parsed

                elif "max" in key_lower:
                    maximum_rate = parsed

                elif "rate" in key_lower and starting_rate is None:
                    starting_rate = parsed

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            numbers = [
                float(x)
                for x in re.findall(
                    r"\d+(?:\.\d+)?",
                    text
                )
            ]

            if not numbers:
                continue

            if "starting" in lower or "from" in lower:

                starting_rate = numbers[0]
                rate_type = "starting_rate"

            elif "-" in text or "to" in lower:

                starting_rate = numbers[0]

                if len(numbers) > 1:
                    maximum_rate = numbers[1]

                rate_type = "published_range"

            else:

                if starting_rate is None:
                    starting_rate = numbers[0]

    return {
        "starting_rate": starting_rate,
        "maximum_rate": maximum_rate,
        "rate_type": rate_type,
        "original_text": unique_list(original_text)
    }


# ============================================================
# TENURE
# ============================================================

def normalize_tenure(data):

    minimum = None
    maximum = None
    original_text = []
    values_found = []

    values = find_values(
        data,
        {
            "tenure",
            "loan_tenure",
            "repayment_tenure",
            "repayment_period",
            "loan_period"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                parsed = to_number(val)

                if parsed is None:
                    continue

                if "min" in key_lower:
                    minimum = int(parsed)

                elif "max" in key_lower:
                    maximum = int(parsed)

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            numbers = [
                int(float(x))
                for x in re.findall(
                    r"\d+(?:\.\d+)?",
                    text
                )
            ]

            if "month" in lower:

                if len(numbers) >= 2:

                    values_found.extend(numbers[:2])

            elif "year" in lower:

                converted = [
                    int(x * 12)
                    for x in numbers
                ]

                values_found.extend(converted)

    if values_found:

        if minimum is None:
            minimum = min(values_found)

        if maximum is None:
            maximum = max(values_found)

    return {
        "min_months": minimum,
        "max_months": maximum,
        "original_text": unique_list(original_text)
    }


# ============================================================
# PROCESSING FEE
# ============================================================

def normalize_processing_fee(data):

    percentage = None
    minimum = None
    maximum = None
    original_text = []

    values = find_values(
        data,
        {
            "processing_fee",
            "processing_fees",
            "processing_charge",
            "processing_charges"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                parsed = to_number(val)

                if parsed is None:
                    continue

                if "%" in str(val) or "percent" in key_lower:
                    percentage = parsed

                elif "min" in key_lower:
                    minimum = parsed

                elif "max" in key_lower:
                    maximum = parsed

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            percentage_match = re.search(
                r"(\d+(?:\.\d+)?)\s*%",
                text
            )

            if percentage_match:

                percentage = float(
                    percentage_match.group(1)
                )

            amounts = re.findall(
                r"(?:₹|rs\.?|inr)?\s*([\d,]+)",
                text,
                flags=re.I
            )

            numbers = []

            for amount in amounts:

                try:
                    numbers.append(
                        float(amount.replace(",", ""))
                    )
                except ValueError:
                    pass

            if numbers:

                if "up to" in lower:

                    maximum = numbers[-1]

                elif len(numbers) >= 2:

                    minimum = numbers[0]
                    maximum = numbers[-1]

    return {
        "percentage": percentage,
        "min": normalize_number(minimum),
        "max": normalize_number(maximum),
        "currency": "INR",
        "original_text": unique_list(original_text)
    }


# ============================================================
# AGE ELIGIBILITY
# ============================================================

def normalize_age(data):

    minimum = None
    maximum = None
    original_text = []

    values = find_values(
        data,
        {
            "age",
            "age_eligibility",
            "eligibility_age"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                parsed = to_number(val)

                if parsed is None:
                    continue

                if "min" in key_lower:
                    minimum = int(parsed)

                elif "max" in key_lower:
                    maximum = int(parsed)

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            numbers = [
                int(float(x))
                for x in re.findall(
                    r"\d+(?:\.\d+)?",
                    text
                )
            ]

            lower = text.lower()

            if len(numbers) >= 2:

                if "between" in lower or "-" in text or "to" in lower:

                    minimum = numbers[0]
                    maximum = numbers[1]

    # Fallback: scan complete page text
    if minimum is None or maximum is None:

        all_text = " ".join(get_all_text(data))

        age_matches = re.findall(
            r"(\d{2})\s*(?:to|-)\s*(\d{2})\s*(?:years?|yrs?)?",
            all_text.lower()
        )

        for a, b in age_matches:

            minimum = minimum if minimum is not None else int(a)
            maximum = maximum if maximum is not None else int(b)

    return {
        "min": minimum,
        "max": maximum,
        "original_text": unique_list(original_text)
    }


# ============================================================
# INCOME ELIGIBILITY
# ============================================================

def normalize_income(data):

    general_minimum = None
    employment_specific = {}
    original_text = []

    # --------------------------------------------------------
    # Structured income fields
    # --------------------------------------------------------

    values = find_values(
        data,
        {
            "minimum_income",
            "min_income",
            "minimum_salary",
            "minimum_monthly_income",
            "salary",
            "income"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                parsed = to_number(val)

                if parsed is None:
                    continue

                key_lower = key.lower()

                if (
                    "government" in key_lower
                    or "defence" in key_lower
                    or "defense" in key_lower
                ):
                    employment_specific[
                        "government_defence"
                    ] = parsed

                elif (
                    "corporate" in key_lower
                    or "private" in key_lower
                    or "private_sector" in key_lower
                ):
                    employment_specific[
                        "corporate"
                    ] = parsed

                elif "min" in key_lower:

                    if general_minimum is None:
                        general_minimum = parsed

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            amount_match = re.search(
                r"(?:₹|rs\.?|inr)?\s*([\d,]+)",
                text,
                flags=re.I
            )

            if not amount_match:
                continue

            amount = float(
                amount_match.group(1).replace(",", "")
            )

            if (
                "government" in lower
                or "defence" in lower
                or "defense" in lower
            ):
                employment_specific[
                    "government_defence"
                ] = amount

            elif (
                "corporate" in lower
                or "private" in lower
            ):
                employment_specific[
                    "corporate"
                ] = amount

            elif (
                "minimum income" in lower
                or "minimum salary" in lower
                or "monthly income" in lower
            ):
                if general_minimum is None:
                    general_minimum = amount

    return {
        "general_minimum": normalize_number(general_minimum),
        "currency": "INR",
        "employment_specific": employment_specific,
        "original_text": unique_list(original_text)
    }


# ============================================================
# EXPERIENCE ELIGIBILITY
# ============================================================

def normalize_experience(data):

    total_months = None
    current_employer_months = None
    employment_specific = {}
    original_text = []

    values = find_values(
        data,
        {
            "minimum_service_period",
            "minimum_experience",
            "experience",
            "work_experience",
            "employment_experience"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                key_lower = key.lower()

                parsed = to_number(val)

                if parsed is None:
                    continue

                # Government / defence
                if (
                    "government" in key_lower
                    or "defence" in key_lower
                    or "defense" in key_lower
                ):
                    employment_specific[
                        "government_defence"
                    ] = int(parsed)

                # Corporate / private
                elif (
                    "corporate" in key_lower
                    or "private" in key_lower
                ):
                    employment_specific[
                        "corporate"
                    ] = int(parsed)

                elif "current" in key_lower:
                    current_employer_months = int(parsed)

                elif (
                    "total" in key_lower
                    or "minimum" in key_lower
                ):
                    total_months = int(parsed)

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            numbers = [
                float(x)
                for x in re.findall(
                    r"\d+(?:\.\d+)?",
                    text
                )
            ]

            if not numbers:
                continue

            number = numbers[0]

            # Convert years to months
            if "year" in lower:

                number_months = int(number * 12)

            else:

                number_months = int(number)

            if (
                "government" in lower
                or "defence" in lower
                or "defense" in lower
            ):

                employment_specific[
                    "government_defence"
                ] = number_months

            elif (
                "corporate" in lower
                or "private" in lower
            ):

                employment_specific[
                    "corporate"
                ] = number_months

            elif "current employer" in lower:

                current_employer_months = number_months

            elif "experience" in lower:

                total_months = number_months

    return {
        "total_months": total_months,
        "current_employer_months": current_employer_months,
        "employment_specific": employment_specific,
        "original_text": unique_list(original_text)
    }


# ============================================================
# CREDIT SCORE
# ============================================================

def normalize_credit_score(data):

    minimum = None
    ideal = None
    score_type = "unknown"
    original_text = []

    values = find_values(
        data,
        {
            "credit_score",
            "minimum_credit_score",
            "credit_score_requirement",
            "cibil_score"
        }
    )

    for value in values:

        if isinstance(value, dict):

            for key, val in value.items():

                parsed = to_number(val)

                if parsed is None:
                    continue

                key_lower = key.lower()

                if "minimum" in key_lower or "min" in key_lower:

                    minimum = int(parsed)
                    score_type = "minimum"

                elif "ideal" in key_lower:

                    ideal = int(parsed)

        elif isinstance(value, str):

            text = clean_text(value)

            if not text:
                continue

            original_text.append(text)

            lower = text.lower()

            numbers = [
                int(float(x))
                for x in re.findall(
                    r"\d{3}",
                    text
                )
            ]

            if not numbers:
                continue

            if "minimum" in lower:

                minimum = numbers[0]
                score_type = "minimum"

            elif "ideal" in lower or "above" in lower:

                ideal = numbers[0]

            elif "decent credit score" in lower:

                score_type = "internal_policy"

    # Fallback: inspect complete source text
    if minimum is None and ideal is None:

        all_text = " ".join(
            get_all_text(data)
        )

        lower = all_text.lower()

        if "decent credit score" in lower:

            score_type = "internal_policy"

            original_text.append(
                "Employee should have a decent Credit score, "
                "as per Bank’s internal policy"
            )

    return {
        "minimum": minimum,
        "ideal": ideal,
        "type": score_type,
        "original_text": unique_list(original_text)
    }


# ============================================================
# EMPLOYMENT ELIGIBILITY
# ============================================================

def normalize_employment(data):

    """
    Extract employment rules.

    IMPORTANT:
    SBI stores employment-specific rules in structured
    fields such as:

        minimum_salary
        minimum_service_period

    Therefore we inspect structured values FIRST and page text
    SECOND.
    """

    salaried = None
    self_employed = None

    allowed_employment_text = []
    source_pages = []

    # --------------------------------------------------------
    # 1. STRUCTURED MINIMUM SALARY
    # --------------------------------------------------------

    salary_values = find_values(
        data,
        {
            "minimum_salary",
            "minimum_income",
            "min_income",
            "minimum_monthly_income"
        }
    )

    for value in salary_values:

        if not isinstance(value, dict):
            continue

        for key, val in value.items():

            key_lower = key.lower()

            if isinstance(val, (int, float, str)):

                if (
                    "corporate" in key_lower
                    or "private" in key_lower
                    or "private_sector" in key_lower
                ):
                    allowed_employment_text.append(
                        "corporate sector employees"
                    )

                elif (
                    "government" in key_lower
                    or "defence" in key_lower
                    or "defense" in key_lower
                ):
                    allowed_employment_text.append(
                        "government/defence sector employees"
                    )

    # --------------------------------------------------------
    # 2. STRUCTURED SERVICE PERIOD
    # --------------------------------------------------------

    service_values = find_values(
        data,
        {
            "minimum_service_period",
            "minimum_experience",
            "employment_experience"
        }
    )

    for value in service_values:

        if not isinstance(value, dict):
            continue

        for key in value.keys():

            key_lower = key.lower()

            if (
                "corporate" in key_lower
                or "private" in key_lower
                or "private_sector" in key_lower
            ):
                allowed_employment_text.append(
                    "corporate sector employees"
                )

            elif (
                "government" in key_lower
                or "defence" in key_lower
                or "defense" in key_lower
            ):
                allowed_employment_text.append(
                    "government/defence sector employees"
                )

    # --------------------------------------------------------
    # 3. SCAN ALL SOURCE TEXT
    # --------------------------------------------------------

    all_text = get_all_text(data)

    for raw_text in all_text:

        text = clean_text(raw_text)

        if not text:
            continue

        lower = text.lower()

        # Government / Defence
        if (
            "government" in lower
            or "defence" in lower
            or "defense" in lower
        ):

            allowed_employment_text.append(text)

        # Corporate / Private
        if (
            "corporate" in lower
            or "private sector" in lower
            or "private company" in lower
            or "private limited" in lower
        ):

            allowed_employment_text.append(text)

        # Self-employed
        if "self-employed" in lower or "self employed" in lower:

            self_employed = True

            allowed_employment_text.append(text)

        # Salaried
        if "salaried" in lower:

            salaried = True

            allowed_employment_text.append(text)

    # --------------------------------------------------------
    # 4. REMOVE DUPLICATES
    # --------------------------------------------------------

    allowed_employment_text = unique_list(
        allowed_employment_text
    )

    # --------------------------------------------------------
    # 5. SOURCE PAGES
    # --------------------------------------------------------

    if isinstance(data, dict):

        pages = data.get("pages")

        if isinstance(pages, list):

            for page in pages:

                if not isinstance(page, dict):
                    continue

                page_text = " ".join(
                    get_all_text(page)
                ).lower()

                if any(
                    keyword in page_text
                    for keyword in [
                        "government",
                        "defence",
                        "defense",
                        "corporate",
                        "private sector",
                        "private limited",
                        "salaried",
                        "self-employed",
                        "self employed"
                    ]
                ):

                    url = (
                        page.get("url")
                        or page.get("source_url")
                        or page.get("page_url")
                    )

                    if url:
                        source_pages.append(url)

    return {
        "salaried": salaried,
        "self_employed": self_employed,
        "allowed_employment_text": allowed_employment_text,
        "source_pages": unique_list(source_pages)
    }


# ============================================================
# DOCUMENTS
# ============================================================

def normalize_documents(data):

    documents = []
    original_text = []

    values = find_values(
        data,
        {
            "documents",
            "required_documents",
            "document_required",
            "documentation"
        }
    )

    for value in values:

        if isinstance(value, list):

            for item in value:

                if isinstance(item, str):

                    text = clean_text(item)

                    if text:
                        documents.append(text)

        elif isinstance(value, str):

            text = clean_text(value)

            if text:
                documents.append(text)
                original_text.append(text)

    return {
        "required": unique_list(documents),
        "original_text": unique_list(original_text)
    }


# ============================================================
# LENDER / PRODUCT INFORMATION
# ============================================================

def normalize_lender(data):

    possible_keys = {
        "lender",
        "bank",
        "bank_name",
        "lender_name"
    }

    values = find_values(
        data,
        possible_keys
    )

    for value in values:

        value = clean_text(value)

        if value:
            return value

    return "Unknown Lender"


def normalize_category(data):

    possible_keys = {
        "category",
        "loan_category",
        "loan_type"
    }

    values = find_values(
        data,
        possible_keys
    )

    for value in values:

        value = clean_text(value)

        if value:
            return value

    return "Personal Loan"


def normalize_product_name(data, lender):

    possible_keys = {
        "product_name",
        "loan_name",
        "product",
        "scheme_name"
    }

    values = find_values(
        data,
        possible_keys
    )

    for value in values:

        value = clean_text(value)

        if value:
            return value

    return f"{lender} Personal Loan"


# ============================================================
# NORMALIZE COMPLETE FILE
# ============================================================

def normalize_file(input_path):

    with open(
        input_path,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    lender = normalize_lender(data)

    category = normalize_category(data)

    product_name = normalize_product_name(
        data,
        lender
    )

    normalized = {

        "schema_version": "2.0",

        "lender": lender,

        "category": category,

        "product_name": product_name,

        "product": {

            "loan_amount": normalize_loan_amount(data),

            "interest_rate": normalize_interest_rate(data),

            "tenure": normalize_tenure(data),

            "processing_fee": normalize_processing_fee(data)

        },

        "eligibility": {

            "age": normalize_age(data),

            "income": normalize_income(data),

            "experience": normalize_experience(data),

            "credit_score": normalize_credit_score(data),

            "employment": normalize_employment(data)

        },

        "documents": normalize_documents(data),

        "source": {

            "url": get_source_url(data),

            "retrieved_at": get_retrieved_date(data),

            "source_type": "web_scraped",

            "verification_status": "raw_source"

        }

    }

    return normalized


# ============================================================
# OUTPUT FILE NAME
# ============================================================

def make_output_filename(
    lender,
    category,
    input_path
):

    lender_clean = re.sub(
        r"[^a-z0-9]+",
        "_",
        lender.lower()
    ).strip("_")

    category_clean = re.sub(
        r"[^a-z0-9]+",
        "_",
        category.lower()
    ).strip("_")

    return (
        f"{lender_clean}_"
        f"{category_clean}_"
        f"normalized_v2.json"
    )


# ============================================================
# VALIDATION
# ============================================================

def validate_normalized(data):

    warnings = []

    # --------------------------------------------------------
    # Loan amount
    # --------------------------------------------------------

    loan_amount = data["product"]["loan_amount"]

    if (
        loan_amount["min"] is None
        and loan_amount["max"] is None
    ):
        warnings.append(
            "Loan amount range not found"
        )

    # --------------------------------------------------------
    # Interest
    # --------------------------------------------------------

    interest = data["product"]["interest_rate"]

    if interest["starting_rate"] is None:

        warnings.append(
            "Interest rate not found"
        )

    # --------------------------------------------------------
    # Tenure
    # --------------------------------------------------------

    tenure = data["product"]["tenure"]

    if (
        tenure["min_months"] is None
        and tenure["max_months"] is None
    ):

        warnings.append(
            "Tenure range not found"
        )

    # --------------------------------------------------------
    # Age
    # --------------------------------------------------------

    age = data["eligibility"]["age"]

    if (
        age["min"] is None
        and age["max"] is None
    ):

        warnings.append(
            "Age eligibility not found"
        )

    # --------------------------------------------------------
    # Employment
    # --------------------------------------------------------

    employment = data[
        "eligibility"
    ]["employment"]

    if (
        employment["salaried"] is None
        and employment["self_employed"] is None
        and not employment["allowed_employment_text"]
    ):

        warnings.append(
            "Employment eligibility not found"
        )

    return warnings


# ============================================================
# PROCESS ALL JSON FILES
# ============================================================

def main():

    print("=" * 60)
    print("LOAN DATA NORMALIZER V2")
    print("=" * 60)

    if not INPUT_DIR.exists():

        print(
            f"[ERROR] Input directory not found: "
            f"{INPUT_DIR}"
        )

        return

    json_files = list(
        INPUT_DIR.rglob("*.json")
    )

    if not json_files:

        print(
            "[ERROR] No JSON files found."
        )

        return

    print(
        f"Found {len(json_files)} JSON file(s)."
    )

    processed_count = 0

    for input_path in json_files:

        print()
        print(
            f"Processing: {input_path}"
        )

        try:

            normalized = normalize_file(
                input_path
            )

            lender = normalized["lender"]

            category = normalized["category"]

            output_filename = make_output_filename(
                lender,
                category,
                input_path
            )

            output_path = (
                OUTPUT_DIR /
                output_filename
            )

            with open(
                output_path,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    normalized,
                    f,
                    indent=2,
                    ensure_ascii=False
                )

            warnings = validate_normalized(
                normalized
            )

            print(
                f"[SAVED] {output_path}"
            )

            print(
                f"  Lender: {lender}"
            )

            print(
                f"  Category: {category}"
            )

            print(
                "  Employment:",
                normalized[
                    "eligibility"
                ]["employment"]
            )

            print(
                "  Income:",
                normalized[
                    "eligibility"
                ]["income"]
            )

            print(
                "  Experience:",
                normalized[
                    "eligibility"
                ]["experience"]
            )

            if warnings:

                print("  Warnings:")

                for warning in warnings:

                    print(
                        f"    - {warning}"
                    )

            else:

                print(
                    "  Validation: OK"
                )

            processed_count += 1

        except Exception as e:

            print(
                f"[ERROR] Failed to process "
                f"{input_path}"
            )

            print(
                f"        {type(e).__name__}: {e}"
            )

    print()
    print("=" * 60)
    print("NORMALIZATION COMPLETE")
    print("=" * 60)

    print(
        f"Files processed: {processed_count}"
    )

    print(
        f"Output: {OUTPUT_DIR}"
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()