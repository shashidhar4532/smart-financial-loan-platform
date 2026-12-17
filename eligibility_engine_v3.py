import json
from pathlib import Path
from math import isfinite


# ============================================================
# PERSONAL LOAN ELIGIBILITY ENGINE V3.2
# ============================================================
#
# V1-STYLE HUMAN READABLE ELIGIBILITY ENGINE
#
# Supports:
#   - Common normalized schema
#   - HDFC/SBI product schema
#   - PASS / FAIL / UNKNOWN
#   - Detailed explanations
#   - Employment-specific income
#   - Employment-specific service requirements
#   - Conflicting tenure ranges
#   - Preferred / ideal credit score
#   - Illustrative EMI calculations
#
# IMPORTANT:
#
# A published starting rate is NOT necessarily the rate
# actually offered to the applicant.
#
# Therefore EMI is labelled "Illustrative EMI".
#
# ============================================================


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

NORMALIZED_DIR = (
    BASE_DIR
    / "data"
    / "normalized"
)

FILE_PATTERN = "*_personal_loan_normalized_v2.json"


# ============================================================
# STATUS CONSTANTS
# ============================================================

PASS = "PASS"
FAIL = "FAIL"
UNKNOWN = "UNKNOWN"
INFO = "INFO"

ELIGIBLE = "ELIGIBILITY_CRITERIA_MATCH"
CONDITIONAL = "CONDITIONAL"
NOT_ELIGIBLE = "NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA"
INSUFFICIENT_DATA = "INSUFFICIENT_SOURCE_EVIDENCE"


# ============================================================
# DEFAULT USER PROFILE
# ============================================================

USER_PROFILE = {

    "age": 28,

    "monthly_income": 50000,

    "employment_type": "corporate",

    "total_work_experience_months": 36,

    "current_employer_experience_months": 24,

    "credit_score": 750,

    "loan_amount": 500000,

    "loan_tenure_months": 60,
}


# ============================================================
# BASIC HELPERS
# ============================================================

def safe_float(value):

    if value is None:
        return None

    try:

        result = float(value)

        if not isfinite(result):
            return None

        return result

    except (TypeError, ValueError):

        return None


def money(value):

    if value is None:
        return "UNKNOWN"

    return f"₹{value:,.0f}"


def percent(value):

    if value is None:
        return "UNKNOWN"

    return f"{value:.2f}%"


def normalize_employment_type(value):

    if value is None:
        return None

    value = str(value).strip().lower()

    mapping = {

        "corporate": "corporate",

        "private": "private",

        "private sector": "private",

        "private_sector": "private",

        "government": "government",

        "govt": "government",

        "government employee": "government",

        "government_employee": "government",

        "defence": "government",

        "defense": "government",

        "defence sector": "government",

        "defense sector": "government",

        "salaried": "salaried",

        "self employed": "self_employed",

        "self-employed": "self_employed",

        "self_employed": "self_employed",

        "business": "self_employed",
    }

    return mapping.get(
        value,
        value
    )


# ============================================================
# PATH HELPER
# ============================================================

def get_path(
    data,
    *keys
):

    current = data

    for key in keys:

        if not isinstance(
            current,
            dict
        ):
            return None

        current = current.get(
            key
        )

        if current is None:
            return None

    return current


# ============================================================
# SCHEMA ADAPTER
# ============================================================

def adapt_common_schema(
    loan
):
    """
    Adapt the existing V2.1 common schema.
    """

    return {

        "lender":
            loan.get(
                "lender"
            ),

        "product_name":
            loan.get(
                "product_name"
            ),

        "loan_amount":
            loan.get(
                "loan_amount",
                {}
            ),

        "interest_rate":
            loan.get(
                "interest_rate",
                {}
            ),

        "tenure":
            loan.get(
                "tenure_months",
                {}
            ),

        "processing_fee":
            loan.get(
                "processing_fee",
                {}
            ),

        "eligibility":
            loan.get(
                "eligibility",
                {}
            ),

        "data_quality":
            loan.get(
                "data_quality",
                {}
            ),

        "source":
            loan.get(
                "source",
                {}
            ),

        "warnings":
            loan.get(
                "data_quality",
                {}
            ).get(
                "warnings",
                []
            ),

        "_file":
            None,

        "_schema":
            "common",
    }


def adapt_product_schema(
    loan
):
    """
    Adapt HDFC/SBI-style schema.

    Current examples:

        HDFC:
            product.loan_amount
            product.interest_rate
            product.tenure

        SBI:
            product.loan_amount
            product.interest_rate
            product.tenure

    Eligibility remains under:
        eligibility.*
    """

    product = loan.get(
        "product",
        {}
    )

    eligibility = loan.get(
        "eligibility",
        {}
    )

    # --------------------------------------------------------
    # Loan amount
    # --------------------------------------------------------

    raw_amount = product.get(
        "loan_amount",
        {}
    )

    loan_amount = {

        "min":
            safe_float(
                raw_amount.get(
                    "min"
                )
            ),

        "max":
            safe_float(
                raw_amount.get(
                    "max"
                )
            ),
    }

    # --------------------------------------------------------
    # Interest
    # --------------------------------------------------------

    raw_interest = product.get(
        "interest_rate",
        {}
    )

    interest_rate = {

        "min":
            safe_float(
                raw_interest.get(
                    "starting_rate"
                )
            ),

        "max":
            safe_float(
                raw_interest.get(
                    "maximum_rate"
                )
            ),

        "starting_rate":
            safe_float(
                raw_interest.get(
                    "starting_rate"
                )
            ),

        "rate_type":
            raw_interest.get(
                "rate_type"
            ),
    }

    # --------------------------------------------------------
    # Tenure
    # --------------------------------------------------------

    raw_tenure = product.get(
        "tenure",
        {}
    )

    published_ranges = []

    for item in raw_tenure.get(
        "published_ranges",
        []
    ):

        if not isinstance(
            item,
            dict
        ):
            continue

        minimum = safe_float(
            item.get(
                "min_months"
            )
        )

        maximum = safe_float(
            item.get(
                "max_months"
            )
        )

        if (
            minimum is None
            or maximum is None
        ):
            continue

        published_ranges.append(
            {
                "min": minimum,
                "max": maximum,
                "original_text":
                    item.get(
                        "original_text"
                    ),
            }
        )

    tenure = {

        "min":
            safe_float(
                raw_tenure.get(
                    "min_months"
                )
            ),

        "max":
            safe_float(
                raw_tenure.get(
                    "max_months"
                )
            ),

        "conflict":
            raw_tenure.get(
                "status"
            )
            == "conflicting_source_values",

        "published_ranges":
            published_ranges,
    }

    # --------------------------------------------------------
    # Processing fee
    # --------------------------------------------------------

    raw_fee = product.get(
        "processing_fee",
        {}
    )

    processing_fee = {

        "value": None,

        "percentage":
            safe_float(
                raw_fee.get(
                    "percentage"
                )
            ),

        "min":
            safe_float(
                raw_fee.get(
                    "minimum_amount"
                )
            ),

        "max":
            safe_float(
                raw_fee.get(
                    "maximum_amount"
                )
            ),

        "type": None,
    }

    # --------------------------------------------------------
    # Age
    # --------------------------------------------------------

    raw_age = eligibility.get(
        "age",
        {}
    )

    age = {

        "min":
            safe_float(
                raw_age.get(
                    "min"
                )
            ),

        "max":
            safe_float(
                raw_age.get(
                    "max"
                )
            ),
    }

    # --------------------------------------------------------
    # Income
    # --------------------------------------------------------

    raw_income = eligibility.get(
        "income",
        {}
    )

    income = {

        "minimum":
            safe_float(
                raw_income.get(
                    "general_minimum"
                )
            ),

        "employment_specific":
            raw_income.get(
                "employment_specific",
                {}
            ),
    }

    # --------------------------------------------------------
    # Employment
    # --------------------------------------------------------

    raw_employment = eligibility.get(
        "employment",
        {}
    )

    employment = {

        "salaried":
            raw_employment.get(
                "salaried"
            ),

        "self_employed":
            raw_employment.get(
                "self_employed"
            ),

        "government":
            raw_employment.get(
                "government"
            ),

        "private":
            raw_employment.get(
                "private"
            ),

        "allowed_employment_text":
            raw_employment.get(
                "allowed_employment_text",
                []
            ),
    }

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    raw_experience = eligibility.get(
        "experience",
        {}
    )

    total_experience = (
        safe_float(
            raw_experience.get(
                "total_months_minimum"
            )
        )
    )

    if total_experience is None:

        total_experience = (
            safe_float(
                raw_experience.get(
                    "total_months"
                )
            )
        )

    current_experience = (
        safe_float(
            raw_experience.get(
                "current_employer_months_minimum"
            )
        )
    )

    if current_experience is None:

        current_experience = (
            safe_float(
                raw_experience.get(
                    "current_employer_months"
                )
            )
        )

    experience = {

        "total_min_months":
            total_experience,

        "current_employer_min_months":
            current_experience,

        "employment_specific":
            raw_experience.get(
                "employment_specific",
                {}
            ),
    }

    # --------------------------------------------------------
    # Credit score
    # --------------------------------------------------------

    raw_credit = eligibility.get(
        "credit_score",
        {}
    )

    credit_score = {

        "minimum":
            safe_float(
                raw_credit.get(
                    "minimum"
                )
            ),

        "preferred":
            safe_float(
                raw_credit.get(
                    "preferred"
                )
            ),

        "ideal":
            safe_float(
                raw_credit.get(
                    "ideal"
                )
            ),

        "description":
            raw_credit.get(
                "description",
                ""
            ),

        "type":
            raw_credit.get(
                "type",
                ""
            ),
    }

    # --------------------------------------------------------
    # Data quality
    # --------------------------------------------------------

    validation = loan.get(
        "validation",
        {}
    )

    data_quality = (
        loan.get(
            "data_quality",
            {}
        )
    )

    status = (
        data_quality.get(
            "status"
        )
    )

    warnings = data_quality.get(
        "warnings",
        []
    )

    if status is None:

        if validation.get(
            "valid"
        ) is False:

            status = CONDITIONAL

    # --------------------------------------------------------
    # Source
    # --------------------------------------------------------

    source = loan.get(
        "source",
        {}
    )

    if not source:

        sources = loan.get(
            "sources",
            []
        )

        if sources:

            source = sources[0]

    return {

        "lender":
            loan.get(
                "lender"
            ),

        "product_name":
            loan.get(
                "product_name"
            ),

        "loan_amount":
            loan_amount,

        "interest_rate":
            interest_rate,

        "tenure":
            tenure,

        "processing_fee":
            processing_fee,

        "eligibility": {

            "age":
                age,

            "income":
                income,

            "employment":
                employment,

            "experience":
                experience,

            "credit_score":
                credit_score,
        },

        "data_quality": {

            "status":
                status,

            "warnings":
                warnings,
        },

        "source":
            source,

        "warnings":
            warnings,

        "_file":
            None,

        "_schema":
            "product",
    }


def adapt_loan(
    loan
):

    if isinstance(
        loan.get(
            "product"
        ),
        dict
    ):

        return adapt_product_schema(
            loan
        )

    return adapt_common_schema(
        loan
    )


# ============================================================
# LOAD DATA
# ============================================================

def load_loans():

    files = sorted(
        NORMALIZED_DIR.glob(
            FILE_PATTERN
        )
    )

    loans = []

    for file_path in files:

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as file:

                raw = json.load(
                    file
                )

            loan = adapt_loan(
                raw
            )

            loan["_file"] = (
                file_path.name
            )

            loans.append(
                loan
            )

        except Exception as exc:

            print(
                f"[WARNING] Could not load "
                f"{file_path.name}: {exc}"
            )

    return loans


# ============================================================
# EMPLOYMENT-SPECIFIC INCOME
# ============================================================

def get_specific_income(
    user,
    loan
):

    employment = normalize_employment_type(
        user.get(
            "employment_type"
        )
    )

    specific = (
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "income",
            {}
        )
        .get(
            "employment_specific",
            {}
        )
    )

    if not isinstance(
        specific,
        dict
    ):
        return None

    candidates = []

    if employment == "corporate":

        candidates = [
            "corporate",
            "private",
            "private_sector",
        ]

    elif employment == "private":

        candidates = [
            "private",
            "corporate",
        ]

    elif employment == "government":

        candidates = [
            "government",
            "government_defence",
            "government_defense",
            "defence",
            "defense",
        ]

    elif employment == "salaried":

        candidates = [
            "salaried"
        ]

    elif employment == "self_employed":

        candidates = [
            "self_employed",
            "self-employed",
        ]

    for key in candidates:

        value = safe_float(
            specific.get(
                key
            )
        )

        if value is not None:

            return value

    return None


# ============================================================
# EMPLOYMENT-SPECIFIC EXPERIENCE
# ============================================================

def get_specific_experience(
    user,
    loan,
    experience_type
):

    employment = normalize_employment_type(
        user.get(
            "employment_type"
        )
    )

    specific = (
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "experience",
            {}
        )
        .get(
            "employment_specific",
            {}
        )
    )

    if not isinstance(
        specific,
        dict
    ):
        return None

    if employment == "corporate":

        candidates = [
            "corporate",
            "private",
        ]

    elif employment == "private":

        candidates = [
            "private",
            "corporate",
        ]

    elif employment == "government":

        candidates = [
            "government",
            "government_defence",
            "government_defense",
            "defence",
            "defense",
        ]

    elif employment == "salaried":

        candidates = [
            "salaried"
        ]

    elif employment == "self_employed":

        candidates = [
            "self_employed",
            "self-employed",
        ]

    else:

        return None

    for key in candidates:

        value = specific.get(
            key
        )

        # ----------------------------------------------------
        # Structured form
        # ----------------------------------------------------

        if isinstance(
            value,
            dict
        ):

            if experience_type == "total":

                candidate = (
                    value.get(
                        "total_months"
                    )
                    or value.get(
                        "total_min_months"
                    )
                )

            else:

                candidate = (
                    value.get(
                        "current_employer_months"
                    )
                    or value.get(
                        "current_months"
                    )
                    or value.get(
                        "current_min_months"
                    )
                )

            candidate = safe_float(
                candidate
            )

            if candidate is not None:

                return candidate

        # ----------------------------------------------------
        # Simple form
        #
        # Example SBI:
        #
        # government_defence: 6
        # corporate: 12
        #
        # These represent published service
        # requirements.
        # ----------------------------------------------------

        else:

            candidate = safe_float(
                value
            )

            if candidate is not None:

                return candidate

    return None


# ============================================================
# AGE CHECK
# ============================================================

def check_age(
    user,
    loan
):

    age = safe_float(
        user.get(
            "age"
        )
    )

    age_data = (
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "age",
            {}
        )
    )

    minimum = safe_float(
        age_data.get(
            "min"
        )
    )

    maximum = safe_float(
        age_data.get(
            "max"
        )
    )

    if age is None:

        return (
            UNKNOWN,
            "Applicant age was not provided."
        )

    if (
        minimum is not None
        and age < minimum
    ):

        return (
            FAIL,
            f"Age {age:.0f} is below "
            f"the published minimum of "
            f"{minimum:.0f} years."
        )

    if (
        maximum is not None
        and age > maximum
    ):

        return (
            FAIL,
            f"Age {age:.0f} exceeds "
            f"the published maximum of "
            f"{maximum:.0f} years."
        )

    if (
        minimum is not None
        and maximum is not None
    ):

        return (
            PASS,
            f"Age {age:.0f} is within "
            f"the published range of "
            f"{minimum:.0f}-{maximum:.0f} years."
        )

    if minimum is not None:

        return (
            PASS,
            f"Age {age:.0f} meets the "
            f"published minimum of "
            f"{minimum:.0f} years. "
            f"No published maximum age "
            f"was available."
        )

    if maximum is not None:

        return (
            PASS,
            f"Age {age:.0f} is below the "
            f"published maximum of "
            f"{maximum:.0f} years. "
            f"No published minimum age "
            f"was available."
        )

    return (
        UNKNOWN,
        "The lender does not publish "
        "a sufficiently specific age "
        "requirement in the available data."
    )


# ============================================================
# INCOME CHECK
# ============================================================

def check_income(
    user,
    loan
):

    income = safe_float(
        user.get(
            "monthly_income"
        )
    )

    if income is None:

        return (
            UNKNOWN,
            "Monthly income was not provided."
        )

    specific = get_specific_income(
        user,
        loan
    )

    if specific is not None:

        if income < specific:

            return (
                FAIL,
                f"Monthly income {money(income)} "
                f"is below the published minimum "
                f"of {money(specific)} for "
                f"{normalize_employment_type(user.get('employment_type'))} "
                f"employees."
            )

        return (
            PASS,
            f"Monthly income {money(income)} "
            f"meets the published minimum of "
            f"{money(specific)} for "
            f"{normalize_employment_type(user.get('employment_type'))} "
            f"employees."
        )

    minimum = safe_float(
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "income",
            {}
        )
        .get(
            "minimum"
        )
    )

    if minimum is None:

        return (
            UNKNOWN,
            f"Monthly income {money(income)} "
            f"was provided, but the lender does "
            f"not publish a numeric minimum "
            f"in the available data."
        )

    if income < minimum:

        return (
            FAIL,
            f"Monthly income {money(income)} "
            f"is below the published minimum "
            f"of {money(minimum)}."
        )

    return (
        PASS,
        f"Monthly income {money(income)} "
        f"meets the published minimum of "
        f"{money(minimum)}."
    )


# ============================================================
# EMPLOYMENT CHECK
# ============================================================

def check_employment(
    user,
    loan
):

    employment_type = normalize_employment_type(
        user.get(
            "employment_type"
        )
    )

    employment = (
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "employment",
            {}
        )
    )

    if employment_type is None:

        return (
            UNKNOWN,
            "Employment type was not provided."
        )

    if employment_type == "corporate":

        private = employment.get(
            "private"
        )

        salaried = employment.get(
            "salaried"
        )

        if private is True:

            return (
                PASS,
                "Corporate/private-sector "
                "employment is included in "
                "the lender's published "
                "employment criteria."
            )

        if salaried is True:

            return (
                PASS,
                "The lender accepts salaried "
                "employees, which is compatible "
                "with the applicant's corporate "
                "employment type."
            )

        if private is False:

            return (
                FAIL,
                "The lender does not list "
                "private-sector employment "
                "as an accepted category."
            )

        allowed = employment.get(
            "allowed_employment_text",
            []
        )

        text = " ".join(
            str(x).lower()
            for x in allowed
        )

        if (
            "corporate" in text
            or "private" in text
        ):

            return (
                PASS,
                "Corporate/private-sector "
                "employment is mentioned in "
                "the lender's published "
                "employment information."
            )

        return (
            UNKNOWN,
            "The lender does not publish "
            "sufficient information to "
            "confirm eligibility for "
            "corporate employment."
        )

    if employment_type == "private":

        private = employment.get(
            "private"
        )

        if private is True:

            return (
                PASS,
                "Private-sector employment "
                "is accepted according to "
                "the published criteria."
            )

        if private is False:

            return (
                FAIL,
                "Private-sector employment "
                "is not accepted according "
                "to the published criteria."
            )

        salaried = employment.get(
            "salaried"
        )

        if salaried is True:

            return (
                PASS,
                "The lender accepts salaried "
                "employees."
            )

        return (
            UNKNOWN,
            "The lender does not publish "
            "sufficient employment information "
            "for private-sector applicants."
        )

    if employment_type == "government":

        government = employment.get(
            "government"
        )

        if government is True:

            return (
                PASS,
                "Government employment is "
                "included in the lender's "
                "published employment criteria."
            )

        if government is False:

            return (
                FAIL,
                "Government employment is "
                "not included in the lender's "
                "published employment criteria."
            )

        allowed = employment.get(
            "allowed_employment_text",
            []
        )

        text = " ".join(
            str(x).lower()
            for x in allowed
        )

        if (
            "government" in text
            or "defence" in text
            or "defense" in text
        ):

            return (
                PASS,
                "Government/defence employment "
                "is mentioned in the lender's "
                "published employment information."
            )

        return (
            UNKNOWN,
            "The lender does not publish "
            "sufficient information to confirm "
            "government-employment eligibility."
        )

    if employment_type == "salaried":

        salaried = employment.get(
            "salaried"
        )

        if salaried is True:

            return (
                PASS,
                "Salaried employment is "
                "accepted according to "
                "the published criteria."
            )

        if salaried is False:

            return (
                FAIL,
                "Salaried employment is "
                "not accepted according to "
                "the published criteria."
            )

        return (
            UNKNOWN,
            "The lender does not publish "
            "sufficient information about "
            "salaried employment."
        )

    if employment_type == "self_employed":

        self_employed = employment.get(
            "self_employed"
        )

        if self_employed is True:

            return (
                PASS,
                "Self-employed applicants "
                "are included in the "
                "published criteria."
            )

        if self_employed is False:

            return (
                FAIL,
                "Self-employed applicants "
                "are not included in the "
                "published criteria."
            )

        return (
            UNKNOWN,
            "The lender does not publish "
            "sufficient information to "
            "confirm self-employed eligibility."
        )

    return (
        UNKNOWN,
        "The applicant's employment type "
        "could not be matched to the "
        "lender's published categories."
    )


# ============================================================
# TOTAL EXPERIENCE CHECK
# ============================================================

def check_total_experience(
    user,
    loan
):

    experience = safe_float(
        user.get(
            "total_work_experience_months"
        )
    )

    if experience is None:

        return (
            UNKNOWN,
            "Total work experience was not provided."
        )

    specific = get_specific_experience(
        user,
        loan,
        "total"
    )

    if specific is not None:

        if experience < specific:

            return (
                FAIL,
                f"Total work experience of "
                f"{experience:.0f} months is below "
                f"the published minimum of "
                f"{specific:.0f} months."
            )

        return (
            PASS,
            f"Total work experience of "
            f"{experience:.0f} months meets the "
            f"published minimum of "
            f"{specific:.0f} months."
        )

    required = safe_float(
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "experience",
            {}
        )
        .get(
            "total_min_months"
        )
    )

    if required is None:

        return (
            None,
            None
        )

    if experience < required:

        return (
            FAIL,
            f"Total work experience of "
            f"{experience:.0f} months is below "
            f"the published minimum of "
            f"{required:.0f} months."
        )

    return (
        PASS,
        f"Total work experience of "
        f"{experience:.0f} months meets the "
        f"published minimum of "
        f"{required:.0f} months."
    )


# ============================================================
# CURRENT EMPLOYER EXPERIENCE
# ============================================================

def check_current_experience(
    user,
    loan
):

    experience = safe_float(
        user.get(
            "current_employer_experience_months"
        )
    )

    if experience is None:

        return (
            UNKNOWN,
            "Current-employer experience "
            "was not provided."
        )

    specific = get_specific_experience(
        user,
        loan,
        "current"
    )

    if specific is not None:

        if experience < specific:

            return (
                FAIL,
                f"Current employer experience "
                f"of {experience:.0f} months is below "
                f"the published minimum of "
                f"{specific:.0f} months."
            )

        return (
            PASS,
            f"Current employer experience "
            f"of {experience:.0f} months meets "
            f"the published minimum of "
            f"{specific:.0f} months."
        )

    required = safe_float(
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "experience",
            {}
        )
        .get(
            "current_employer_min_months"
        )
    )

    if required is None:

        return (
            None,
            None
        )

    if experience < required:

        return (
            FAIL,
            f"Current employer experience "
            f"of {experience:.0f} months is below "
            f"the published minimum of "
            f"{required:.0f} months."
        )

    return (
        PASS,
        f"Current employer experience "
        f"of {experience:.0f} months meets "
        f"the published minimum of "
        f"{required:.0f} months."
    )


# ============================================================
# CREDIT SCORE CHECK
# ============================================================

def check_credit_score(
    user,
    loan
):

    score = safe_float(
        user.get(
            "credit_score"
        )
    )

    if score is None:

        return (
            UNKNOWN,
            "Credit score was not provided."
        )

    credit = (
        loan.get(
            "eligibility",
            {}
        )
        .get(
            "credit_score",
            {}
        )
    )

    minimum = safe_float(
        credit.get(
            "minimum"
        )
    )

    preferred = safe_float(
        credit.get(
            "preferred"
        )
    )

    if preferred is None:

        preferred = safe_float(
            credit.get(
                "ideal"
            )
        )

    # --------------------------------------------------------
    # Mandatory minimum
    # --------------------------------------------------------

    if minimum is not None:

        if score < minimum:

            return (
                FAIL,
                f"Credit score {score:.0f} is below "
                f"the lender's published minimum "
                f"of {minimum:.0f}."
            )

        return (
            PASS,
            f"Credit score {score:.0f} meets or "
            f"exceeds the lender's published "
            f"minimum of {minimum:.0f}."
        )

    # --------------------------------------------------------
    # Preferred / ideal level
    # --------------------------------------------------------

    if preferred is not None:

        if score >= preferred:

            return (
                PASS,
                f"Credit score {score:.0f} meets or "
                f"exceeds the lender's published "
                f"ideal level of {preferred:.0f}."
            )

        return (
            UNKNOWN,
            f"Credit score {score:.0f} is below the "
            f"lender's published ideal level of "
            f"{preferred:.0f}, but the lender does "
            f"not publish this as a mandatory minimum."
        )

    # --------------------------------------------------------
    # No numeric requirement
    # --------------------------------------------------------

    description = str(
        credit.get(
            "description",
            ""
        )
    ).strip()

    if description:

        return (
            UNKNOWN,
            f"Credit score {score:.0f} was provided, "
            f"but the lender does not publish a "
            f"numeric minimum. {description}"
        )

    return (
        UNKNOWN,
        f"Credit score {score:.0f} was provided, "
        f"but the lender does not publish a "
        f"numeric minimum in the available data."
    )


# ============================================================
# LOAN AMOUNT CHECK
# ============================================================

def check_loan_amount(
    user,
    loan
):

    amount = safe_float(
        user.get(
            "loan_amount"
        )
    )

    if amount is None:

        return (
            UNKNOWN,
            "Requested loan amount was not provided."
        )

    data = loan.get(
        "loan_amount",
        {}
    )

    minimum = safe_float(
        data.get(
            "min"
        )
    )

    maximum = safe_float(
        data.get(
            "max"
        )
    )

    if (
        minimum is None
        and maximum is None
    ):

        return (
            None,
            None
        )

    if (
        minimum is not None
        and amount < minimum
    ):

        return (
            FAIL,
            f"Requested loan amount {money(amount)} "
            f"is below the published minimum of "
            f"{money(minimum)}."
        )

    if (
        maximum is not None
        and amount > maximum
    ):

        return (
            FAIL,
            f"Requested loan amount {money(amount)} "
            f"exceeds the published maximum of "
            f"{money(maximum)}."
        )

    if (
        minimum is not None
        and maximum is not None
    ):

        return (
            PASS,
            f"Requested loan amount {money(amount)} "
            f"is within the published range of "
            f"{money(minimum)} to {money(maximum)}."
        )

    if minimum is not None:

        return (
            PASS,
            f"Requested loan amount {money(amount)} "
            f"meets the published minimum of "
            f"{money(minimum)}. No published maximum "
            f"was available."
        )

    return (
        PASS,
        f"Requested loan amount {money(amount)} "
        f"is below the published maximum of "
        f"{money(maximum)}. No published minimum "
        f"was available."
    )


# ============================================================
# TENURE CHECK
# ============================================================

def check_tenure(
    user,
    loan
):

    requested = safe_float(
        user.get(
            "loan_tenure_months"
        )
    )

    if requested is None:

        return (
            UNKNOWN,
            "Requested loan tenure was not provided."
        )

    tenure = loan.get(
        "tenure",
        {}
    )

    ranges = tenure.get(
        "published_ranges",
        []
    )

    # --------------------------------------------------------
    # Conflicting published ranges
    # --------------------------------------------------------

    if (
        tenure.get(
            "conflict"
        )
        and ranges
    ):

        matches = []

        for item in ranges:

            minimum = safe_float(
                item.get(
                    "min"
                )
            )

            maximum = safe_float(
                item.get(
                    "max"
                )
            )

            if (
                minimum is None
                or maximum is None
            ):
                continue

            matches.append(
                minimum
                <= requested
                <= maximum
            )

        if not matches:

            return (
                UNKNOWN,
                f"Requested tenure of "
                f"{requested:.0f} months could not "
                f"be evaluated because the published "
                f"tenure ranges are incomplete."
            )

        if all(matches):

            return (
                PASS,
                f"Requested tenure of "
                f"{requested:.0f} months falls within "
                f"all currently published tenure ranges."
            )

        if not any(matches):

            return (
                FAIL,
                f"Requested tenure of "
                f"{requested:.0f} months does not fall "
                f"within any of the lender's published "
                f"tenure ranges."
            )

        return (
            UNKNOWN,
            f"Requested tenure of "
            f"{requested:.0f} months appears in some "
            f"published tenure ranges but not others, "
            f"so the conflicting lender information "
            f"cannot establish eligibility with certainty."
        )

    # --------------------------------------------------------
    # Normal range
    # --------------------------------------------------------

    minimum = safe_float(
        tenure.get(
            "min"
        )
    )

    maximum = safe_float(
        tenure.get(
            "max"
        )
    )

    if (
        minimum is None
        and maximum is None
    ):

        return (
            None,
            None
        )

    if (
        minimum is not None
        and requested < minimum
    ):

        return (
            FAIL,
            f"Requested tenure of "
            f"{requested:.0f} months is below "
            f"the published minimum of "
            f"{minimum:.0f} months."
        )

    if (
        maximum is not None
        and requested > maximum
    ):

        return (
            FAIL,
            f"Requested tenure of "
            f"{requested:.0f} months exceeds "
            f"the published maximum of "
            f"{maximum:.0f} months."
        )

    if (
        minimum is not None
        and maximum is not None
    ):

        return (
            PASS,
            f"Requested tenure of "
            f"{requested:.0f} months falls within "
            f"the published range of "
            f"{minimum:.0f}-{maximum:.0f} months."
        )

    if minimum is not None:

        return (
            PASS,
            f"Requested tenure of "
            f"{requested:.0f} months meets the "
            f"published minimum of "
            f"{minimum:.0f} months. No published "
            f"maximum was available."
        )

    return (
        PASS,
        f"Requested tenure of "
        f"{requested:.0f} months is below the "
        f"published maximum of "
        f"{maximum:.0f} months. No published "
        f"minimum was available."
    )


# ============================================================
# EMI
# ============================================================

def calculate_emi(
    principal,
    annual_rate,
    months
):

    principal = safe_float(
        principal
    )

    annual_rate = safe_float(
        annual_rate
    )

    months = safe_float(
        months
    )

    if (
        principal is None
        or annual_rate is None
        or months is None
    ):

        return None

    if (
        principal <= 0
        or months <= 0
        or annual_rate < 0
    ):

        return None

    if annual_rate == 0:

        return (
            principal
            / months
        )

    monthly_rate = (
        annual_rate
        / 12
        / 100
    )

    factor = (
        1
        + monthly_rate
    ) ** months

    emi = (
        principal
        * monthly_rate
        * factor
        / (
            factor
            - 1
        )
    )

    return emi


# ============================================================
# FINANCIAL INFORMATION
# ============================================================

def calculate_financials(
    user,
    loan
):

    amount = safe_float(
        user.get(
            "loan_amount"
        )
    )

    months = safe_float(
        user.get(
            "loan_tenure_months"
        )
    )

    interest = loan.get(
        "interest_rate",
        {}
    )

    starting_rate = safe_float(
        interest.get(
            "starting_rate"
        )
    )

    if starting_rate is None:

        starting_rate = safe_float(
            interest.get(
                "min"
            )
        )

    maximum_rate = safe_float(
        interest.get(
            "max"
        )
    )

    # --------------------------------------------------------
    # No rate
    # --------------------------------------------------------

    if starting_rate is None:

        return {

            "available": False,

            "starting_rate": None,

            "maximum_rate": None,

            "emi_at_start": None,

            "emi_at_max": None,

            "total_at_start": None,

            "total_at_max": None,

            "reason":
                "No usable published interest "
                "rate was available.",
        }

    # --------------------------------------------------------
    # Starting rate EMI
    # --------------------------------------------------------

    emi_start = calculate_emi(
        amount,
        starting_rate,
        months
    )

    total_start = None

    if emi_start is not None:

        total_start = (
            emi_start
            * months
        )

    # --------------------------------------------------------
    # Maximum rate EMI
    # --------------------------------------------------------

    emi_max = None

    total_max = None

    if (
        maximum_rate is not None
        and maximum_rate >= starting_rate
    ):

        emi_max = calculate_emi(
            amount,
            maximum_rate,
            months
        )

        if emi_max is not None:

            total_max = (
                emi_max
                * months
            )

    return {

        "available": True,

        "starting_rate":
            starting_rate,

        "maximum_rate":
            maximum_rate,

        "emi_at_start":
            emi_start,

        "emi_at_max":
            emi_max,

        "total_at_start":
            total_start,

        "total_at_max":
            total_max,

        "reason":
            "Illustrative calculation based "
            "on published lender rate information.",
    }


# ============================================================
# DETERMINE OVERALL STATUS
# ============================================================

def determine_status(
    checks,
    loan
):

    data_quality = loan.get(
        "data_quality",
        {}
    )

    data_status = str(
        data_quality.get(
            "status",
            ""
        )
    ).lower()

    if data_status in {
        "insufficient_source_evidence",
        "insufficient",
    }:

        return INSUFFICIENT_DATA

    statuses = [
        item["status"]
        for item in checks
        if item["status"] is not None
    ]

    if FAIL in statuses:

        return NOT_ELIGIBLE

    if UNKNOWN in statuses:

        return CONDITIONAL

    return ELIGIBLE


# ============================================================
# ADD CHECK
# ============================================================

def add_check(
    checks,
    name,
    result
):

    status, explanation = result

    # --------------------------------------------------------
    # None means the lender did not publish this criterion.
    #
    # We intentionally do NOT print it.
    # This is the major V1-style improvement.
    # --------------------------------------------------------

    if status is None:

        return

    checks.append(
        {
            "name":
                name,

            "status":
                status,

            "explanation":
                explanation,
        }
    )


# ============================================================
# EVALUATE ONE BANK
# ============================================================

def evaluate_bank(
    user,
    loan
):

    checks = []

    # --------------------------------------------------------
    # Meaningful checks only
    # --------------------------------------------------------

    add_check(
        checks,
        "Age",
        check_age(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Monthly Income",
        check_income(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Employment",
        check_employment(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Loan Amount",
        check_loan_amount(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Total Work Experience",
        check_total_experience(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Current Employer Experience",
        check_current_experience(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Credit Score",
        check_credit_score(
            user,
            loan
        )
    )

    add_check(
        checks,
        "Loan Tenure",
        check_tenure(
            user,
            loan
        )
    )

    overall_status = determine_status(
        checks,
        loan
    )

    financials = calculate_financials(
        user,
        loan
    )

    return {

        "lender":
            loan.get(
                "lender"
            ),

        "product_name":
            loan.get(
                "product_name"
            ),

        "overall_status":
            overall_status,

        "checks":
            checks,

        "financials":
            financials,

        "warnings":
            loan.get(
                "warnings",
                []
            ),

        "source":
            loan.get(
                "source",
                {}
            ),

        "_file":
            loan.get(
                "_file"
            ),
    }


# ============================================================
# PRINT USER PROFILE
# ============================================================

def print_user_profile(
    user
):

    print(
        "User Profile:"
    )

    print(
        f"  age: "
        f"{user.get('age')}"
    )

    print(
        f"  monthly_income: "
        f"{user.get('monthly_income')}"
    )

    print(
        f"  employment_type: "
        f"{user.get('employment_type')}"
    )

    print(
        f"  total_work_experience_months: "
        f"{user.get('total_work_experience_months')}"
    )

    print(
        f"  current_employer_experience_months: "
        f"{user.get('current_employer_experience_months')}"
    )

    print(
        f"  credit_score: "
        f"{user.get('credit_score')}"
    )

    print(
        f"  loan_amount: "
        f"{user.get('loan_amount')}"
    )

    print(
        f"  loan_tenure_months: "
        f"{user.get('loan_tenure_months')}"
    )


# ============================================================
# PRINT ONE BANK
# ============================================================

def print_bank_result(
    result
):

    print()
    print(
        "========================================"
    )

    print(
        result["lender"]
    )

    print(
        result["product_name"]
    )

    print(
        "========================================"
    )

    print()

    print(
        f"Overall Status: "
        f"{result['overall_status']}"
    )

    # --------------------------------------------------------
    # Insufficient source evidence
    # --------------------------------------------------------

    if result["overall_status"] == INSUFFICIENT_DATA:

        print()

        print(
            "Eligibility Checks:"
        )

        print()

        print(
            "[UNKNOWN] Source Data"
        )

        print(
            "    The available source data does not "
            "contain enough usable personal-loan "
            "information to evaluate this lender."
        )

        print()

        print(
            "    The lender should not be treated as "
            "eligible or ineligible until usable "
            "source information is available."
        )

        return

    # --------------------------------------------------------
    # Eligibility checks
    # --------------------------------------------------------

    print()

    print(
        "Eligibility Checks:"
    )

    print()

    for check in result["checks"]:

        print(
            f"[{check['status']}] "
            f"{check['name']}"
        )

        print(
            f"    {check['explanation']}"
        )

        print()

    # --------------------------------------------------------
    # Financial information
    # --------------------------------------------------------

    financials = result[
        "financials"
    ]

    print(
        "Financial Information:"
    )

    print()

    if not financials["available"]:

        print(
            "    Published interest rate: "
            "NOT AVAILABLE"
        )

        print(
            "    Illustrative EMI: "
            "NOT AVAILABLE"
        )

        print(
            "    EMI cannot be calculated "
            "without a usable published rate."
        )

    else:

        starting = financials[
            "starting_rate"
        ]

        maximum = financials[
            "maximum_rate"
        ]

        if maximum is not None:

            print(
                f"    Published Rate Range: "
                f"{percent(starting)} - "
                f"{percent(maximum)}"
            )

            if financials[
                "emi_at_start"
            ] is not None:

                print(
                    f"    Illustrative EMI at "
                    f"{percent(starting)}: "
                    f"{money(financials['emi_at_start'])}"
                    f"/month"
                )

            if financials[
                "emi_at_max"
            ] is not None:

                print(
                    f"    Illustrative EMI at "
                    f"{percent(maximum)}: "
                    f"{money(financials['emi_at_max'])}"
                    f"/month"
                )

            print()

            print(
                "    Note: EMI values are illustrative "
                "calculations based on published rate "
                "information. The actual rate offered "
                "to an applicant may differ."
            )

        else:

            print(
                f"    Published Starting Rate: "
                f"{percent(starting)}"
            )

            if financials[
                "emi_at_start"
            ] is not None:

                print(
                    f"    Illustrative EMI: "
                    f"{money(financials['emi_at_start'])}"
                    f"/month"
                )

            print()

            print(
                "    Note: EMI is calculated using the "
                "published starting rate. The actual "
                "rate offered to an applicant may differ."
            )

    # --------------------------------------------------------
    # Warnings
    # --------------------------------------------------------

    warnings = result.get(
        "warnings",
        []
    )

    if warnings:

        print()

        print(
            "Data Notes:"
        )

        for warning in warnings:

            print(
                f"    - {warning}"
            )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "========================================"
    )

    print(
        "PERSONAL LOAN ELIGIBILITY ENGINE V3.2"
    )

    print(
        "========================================"
    )

    print()

    print_user_profile(
        USER_PROFILE
    )

    print()

    loans = load_loans()

    print(
        f"\nBanks loaded: {len(loans)}"
    )

    if not loans:

        print()

        print(
            "ERROR: No normalized loan files found."
        )

        print(
            f"Expected directory: "
            f"{NORMALIZED_DIR}"
        )

        print(
            f"Expected pattern: "
            f"{FILE_PATTERN}"
        )

        return

    results = []

    for loan in loans:

        result = evaluate_bank(
            USER_PROFILE,
            loan
        )

        results.append(
            result
        )

    # --------------------------------------------------------
    # Print results
    # --------------------------------------------------------

    for result in results:

        print_bank_result(
            result
        )

    print()

    print(
        "========================================"
    )

    print(
        "ENGINE COMPLETE"
    )

    print(
        "========================================"
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()