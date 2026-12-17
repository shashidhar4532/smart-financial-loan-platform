import json
from pathlib import Path
from typing import Any, Dict, List, Optional


# ============================================================
# CONFIGURATION
# ============================================================

DATA_DIRS = [
    Path("data/normalized")
]

CATEGORY = "Personal Loan"


# ============================================================
# USER PROFILE
# ============================================================

USER_PROFILE = {

    "age": 28,

    "monthly_income": 50000,

    # Supported examples:
    # "corporate"
    # "government_defence"
    # "salaried"
    # "self_employed"
    "employment_type": "self_employed",

    "total_work_experience_months": 36,

    "current_employer_experience_months": 24,

    "credit_score": 750,

    "loan_amount": 5000000,

    "loan_tenure_months": 60
}


# ============================================================
# JSON LOADING
# ============================================================

def find_json_files() -> List[Path]:
    """
    Find JSON files only inside data/normalized/.

    Raw scraper JSON from data/processed/ is deliberately
    ignored by this engine.
    """

    files = []

    for directory in DATA_DIRS:

        if not directory.exists():
            continue

        files.extend(
            directory.rglob("*.json")
        )

    return files


def load_json_file(
    path: Path
) -> Optional[Dict[str, Any]]:
    """
    Safely load one JSON file.
    """

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception as error:

        print(
            f"[WARNING] Could not load {path}: {error}"
        )

        return None


def load_all_loan_data() -> List[Dict[str, Any]]:
    """
    Load all normalized loan JSON files.
    """

    loan_data = []

    files = find_json_files()

    if not files:

        print(
            "[WARNING] No normalized JSON files found."
        )

        return loan_data

    print(
        f"\nFound {len(files)} JSON file(s)."
    )

    for path in files:

        data = load_json_file(path)

        if data is None:
            continue

        # ----------------------------------------------------
        # Category filter
        # ----------------------------------------------------

        category = data.get(
            "category",
            ""
        )

        if category.lower() != CATEGORY.lower():

            print(
                f"[SKIPPED CATEGORY] {path}"
            )

            continue

        # ----------------------------------------------------
        # Make source file available in result
        # ----------------------------------------------------

        data["_json_file"] = str(path)

        loan_data.append(data)

        print(
            f"[LOADED] {path}"
        )

    return loan_data


# ============================================================
# NORMALIZED SCHEMA HELPERS
# ============================================================

def get_product_data(
    loan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Get the normalized product section.
    """

    product = loan.get(
        "product"
    )

    if isinstance(product, dict):

        return product

    return {}


def get_eligibility_data(
    loan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Get the normalized eligibility section.
    """

    eligibility = loan.get(
        "eligibility"
    )

    if isinstance(eligibility, dict):

        return eligibility

    return {}


# ============================================================
# GENERIC CHECK RESULT
# ============================================================

def create_check(
    condition: str,
    status: str,
    message: str,
    source: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a standard eligibility check result.

    Possible statuses:

        PASS
        FAIL
        UNKNOWN
        INFO
    """

    result = {
        "condition": condition,
        "status": status,
        "message": message
    }

    if source:
        result["source"] = source

    return result


# ============================================================
# AGE CHECK
# ============================================================

def check_age(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    eligibility = get_eligibility_data(
        loan
    )

    rules = eligibility.get(
        "age"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Age",
            "UNKNOWN",
            "No structured age requirement was found."
        )

    age = user.get(
        "age"
    )

    if age is None:

        return create_check(
            "Age",
            "UNKNOWN",
            "User age was not provided."
        )

    minimum = rules.get(
        "min"
    )

    maximum = rules.get(
        "max"
    )

    if minimum is None and maximum is None:

        return create_check(
            "Age",
            "UNKNOWN",
            "No numeric age limits were published.",
            rules.get("source_page")
        )

    if (
        minimum is not None
        and age < minimum
    ):

        return create_check(
            "Age",
            "FAIL",
            f"Age {age} is below the published "
            f"minimum of {minimum} years.",
            rules.get("source_page")
        )

    if (
        maximum is not None
        and age > maximum
    ):

        return create_check(
            "Age",
            "FAIL",
            f"Age {age} exceeds the published "
            f"maximum of {maximum} years.",
            rules.get("source_page")
        )

    return create_check(
        "Age",
        "PASS",
        f"Age {age} satisfies the published "
        f"age requirement.",
        rules.get("source_page")
    )


# ============================================================
# INCOME CHECK
# ============================================================

def check_income(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    eligibility = get_eligibility_data(
        loan
    )

    rules = eligibility.get(
        "income"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Monthly Income",
            "UNKNOWN",
            "No structured income requirement was found."
        )

    income = user.get(
        "monthly_income"
    )

    if income is None:

        return create_check(
            "Monthly Income",
            "UNKNOWN",
            "User monthly income was not provided."
        )

    # --------------------------------------------------------
    # General minimum
    # --------------------------------------------------------

    general_minimum = rules.get(
        "general_minimum"
    )

    if general_minimum is not None:

        if income < general_minimum:

            return create_check(
                "Monthly Income",
                "FAIL",
                f"Monthly income ₹{income:,} is below "
                f"the published minimum of "
                f"₹{general_minimum:,}.",
                rules.get("source_page")
            )

        return create_check(
            "Monthly Income",
            "PASS",
            f"Monthly income ₹{income:,} meets "
            f"the published minimum of "
            f"₹{general_minimum:,}.",
            rules.get("source_page")
        )

    # --------------------------------------------------------
    # Employment-specific minimum
    # --------------------------------------------------------

    employment_specific = rules.get(
        "employment_specific",
        {}
    )

    if not isinstance(
        employment_specific,
        dict
    ):

        employment_specific = {}

    employment = user.get(
        "employment_type"
    )

    if employment is None:

        return create_check(
            "Monthly Income",
            "UNKNOWN",
            "User employment type was not provided."
        )

    rule = employment_specific.get(
        employment
    )

    # --------------------------------------------------------
    # Special fallback for government
    # --------------------------------------------------------

    if rule is None and employment == "government":

        rule = employment_specific.get(
            "government_defence"
        )

    if isinstance(rule, (int, float)):

        minimum = rule

        if income < minimum:

            return create_check(
                "Monthly Income",
                "FAIL",
                f"Monthly income ₹{income:,} is below "
                f"the published minimum of "
                f"₹{minimum:,}.",
                rules.get("source_page")
            )

        return create_check(
            "Monthly Income",
            "PASS",
            f"Monthly income ₹{income:,} meets "
            f"the published minimum of "
            f"₹{minimum:,}.",
            rules.get("source_page")
        )

    if isinstance(rule, dict):

        minimum = rule.get(
            "minimum_monthly_salary"
        )

        if minimum is not None:

            if income < minimum:

                return create_check(
                    "Monthly Income",
                    "FAIL",
                    f"Monthly income ₹{income:,} is below "
                    f"the published minimum of "
                    f"₹{minimum:,}.",
                    rules.get("source_page")
                )

            return create_check(
                "Monthly Income",
                "PASS",
                f"Monthly income ₹{income:,} meets "
                f"the published minimum of "
                f"₹{minimum:,}.",
                rules.get("source_page")
            )

    return create_check(
        "Monthly Income",
        "UNKNOWN",
        "No applicable income requirement was "
        "published for the user's employment type.",
        rules.get("source_page")
    )


# ============================================================
# LOAN AMOUNT CHECK
# ============================================================

def check_loan_amount(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    product = get_product_data(
        loan
    )

    rules = product.get(
        "loan_amount"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Loan Amount",
            "UNKNOWN",
            "No structured loan amount range was found."
        )

    requested = user.get(
        "loan_amount"
    )

    if requested is None:

        return create_check(
            "Loan Amount",
            "UNKNOWN",
            "Requested loan amount was not provided."
        )

    minimum = rules.get(
        "min"
    )

    maximum = rules.get(
        "max"
    )

    if minimum is None and maximum is None:

        return create_check(
            "Loan Amount",
            "UNKNOWN",
            "No numeric loan amount limits were published."
        )

    if (
        minimum is not None
        and requested < minimum
    ):

        return create_check(
            "Loan Amount",
            "FAIL",
            f"Requested amount ₹{requested:,} is below "
            f"the published minimum of "
            f"₹{minimum:,.0f}.",
            rules.get("source_page")
        )

    if (
        maximum is not None
        and requested > maximum
    ):

        return create_check(
            "Loan Amount",
            "FAIL",
            f"Requested amount ₹{requested:,} exceeds "
            f"the published maximum of "
            f"₹{maximum:,.0f}.",
            rules.get("source_page")
        )

    return create_check(
        "Loan Amount",
        "PASS",
        f"Requested amount ₹{requested:,} falls "
        f"within the published loan amount range.",
        rules.get("source_page")
    )


# ============================================================
# TENURE CHECK
# ============================================================

def check_tenure(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    product = get_product_data(
        loan
    )

    rules = product.get(
        "tenure"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Loan Tenure",
            "UNKNOWN",
            "No structured tenure requirement was found."
        )

    requested = user.get(
        "loan_tenure_months"
    )

    if requested is None:

        return create_check(
            "Loan Tenure",
            "UNKNOWN",
            "Requested loan tenure was not provided."
        )

    # --------------------------------------------------------
    # Multiple published ranges
    # --------------------------------------------------------

    published_ranges = rules.get(
        "published_ranges"
    )

    if isinstance(
        published_ranges,
        list
    ) and published_ranges:

        valid_ranges = []

        for item in published_ranges:

            if not isinstance(item, dict):
                continue

            minimum = item.get(
                "min_months"
            )

            maximum = item.get(
                "max_months"
            )

            if (
                minimum is None
                or maximum is None
            ):
                continue

            valid_ranges.append(
                (minimum, maximum)
            )

        if not valid_ranges:

            return create_check(
                "Loan Tenure",
                "UNKNOWN",
                "Published tenure information exists "
                "but contains no usable numeric range."
            )

        for minimum, maximum in valid_ranges:

            if minimum <= requested <= maximum:

                return create_check(
                    "Loan Tenure",
                    "PASS",
                    f"Requested tenure of {requested} months "
                    f"falls within a published tenure range "
                    f"of {minimum}-{maximum} months."
                )

        return create_check(
            "Loan Tenure",
            "FAIL",
            f"Requested tenure of {requested} months "
            f"does not fall within any published "
            f"tenure range."
        )

    # --------------------------------------------------------
    # Single range
    # --------------------------------------------------------

    minimum = rules.get(
        "min_months"
    )

    maximum = rules.get(
        "max_months"
    )

    if minimum is None and maximum is None:

        return create_check(
            "Loan Tenure",
            "UNKNOWN",
            "No numeric tenure limits were published."
        )

    if (
        minimum is not None
        and requested < minimum
    ):

        return create_check(
            "Loan Tenure",
            "FAIL",
            f"Requested tenure of {requested} months "
            f"is below the published minimum of "
            f"{minimum} months."
        )

    if (
        maximum is not None
        and requested > maximum
    ):

        return create_check(
            "Loan Tenure",
            "FAIL",
            f"Requested tenure of {requested} months "
            f"exceeds the published maximum of "
            f"{maximum} months."
        )

    return create_check(
        "Loan Tenure",
        "PASS",
        f"Requested tenure of {requested} months "
        f"falls within the published tenure range."
    )


# ============================================================
# EMPLOYMENT CHECK
# ============================================================

def check_employment(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    eligibility = get_eligibility_data(
        loan
    )

    rules = eligibility.get(
        "employment"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Employment",
            "UNKNOWN",
            "No structured employment eligibility "
            "information was found."
        )

    employment = user.get(
        "employment_type"
    )

    if employment is None:

        return create_check(
            "Employment",
            "UNKNOWN",
            "User employment type was not provided."
        )

    # --------------------------------------------------------
    # Salaried
    # --------------------------------------------------------

    if employment == "salaried":

        allowed = rules.get(
            "salaried"
        )

        if allowed is True:

            return create_check(
                "Employment",
                "PASS",
                "Salaried employment is listed as eligible."
            )

        if allowed is False:

            return create_check(
                "Employment",
                "FAIL",
                "Salaried employment is not listed as eligible."
            )

    # --------------------------------------------------------
    # Self employed
    # --------------------------------------------------------

    if employment == "self_employed":

        allowed = rules.get(
            "self_employed"
        )

        if allowed is True:

            return create_check(
                "Employment",
                "PASS",
                "Self-employed applicants are listed as eligible."
            )

        if allowed is False:

            return create_check(
                "Employment",
                "FAIL",
                "Self-employed applicants are not listed as eligible."
            )

    # --------------------------------------------------------
    # Corporate / government
    # --------------------------------------------------------

    allowed_text = rules.get(
        "allowed_employment_text",
        []
    )

    if not isinstance(
        allowed_text,
        list
    ):

        allowed_text = []

    combined = " ".join(
        str(value).lower()
        for value in allowed_text
    )

    if employment == "corporate":

        if (
            "private limited" in combined
            or "private company" in combined
            or "corporate" in combined
        ):

            return create_check(
                "Employment",
                "PASS",
                "Published employment criteria include "
                "private/corporate employment."
            )

    if employment in (
        "government",
        "government_defence"
    ):

        if (
            "public sector" in combined
            or "government" in combined
            or "defence" in combined
        ):

            return create_check(
                "Employment",
                "PASS",
                "Published employment criteria include "
                "government/public-sector employment."
            )

    # --------------------------------------------------------
    # No confident match
    # --------------------------------------------------------

    return create_check(
        "Employment",
        "UNKNOWN",
        "The user's employment type could not be "
        "matched confidently to the published criteria."
    )


# ============================================================
# EXPERIENCE CHECK
# ============================================================

def check_experience(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    eligibility = get_eligibility_data(
        loan
    )

    rules = eligibility.get(
        "experience"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Work Experience",
            "UNKNOWN",
            "No structured work-experience requirement "
            "was found."
        )

    total_experience = user.get(
        "total_work_experience_months"
    )

    current_experience = user.get(
        "current_employer_experience_months"
    )

    total_minimum = rules.get(
        "total_months_minimum"
    )

    current_minimum = rules.get(
        "current_employer_months_minimum"
    )

    employment_specific = rules.get(
        "employment_specific",
        {}
    )

    employment = user.get(
        "employment_type"
    )

    # --------------------------------------------------------
    # Employment-specific experience
    # --------------------------------------------------------

    if (
        total_minimum is None
        and current_minimum is None
        and isinstance(
            employment_specific,
            dict
        )
    ):

        specific_minimum = employment_specific.get(
            employment
        )

        if (
            specific_minimum is None
            and employment == "government"
        ):

            specific_minimum = employment_specific.get(
                "government_defence"
            )

        if specific_minimum is not None:

            if total_experience is None:

                return create_check(
                    "Work Experience",
                    "UNKNOWN",
                    "Total work experience was not provided."
                )

            if total_experience < specific_minimum:

                return create_check(
                    "Work Experience",
                    "FAIL",
                    f"Total work experience of "
                    f"{total_experience} months is below "
                    f"the published minimum of "
                    f"{specific_minimum} months."
                )

            return create_check(
                "Work Experience",
                "PASS",
                f"Total work experience of "
                f"{total_experience} months meets "
                f"the published minimum of "
                f"{specific_minimum} months."
            )

    # --------------------------------------------------------
    # No numeric experience rule
    # --------------------------------------------------------

    if (
        total_minimum is None
        and current_minimum is None
    ):

        return create_check(
            "Work Experience",
            "UNKNOWN",
            "No applicable numeric work-experience "
            "requirement was published."
        )

    # --------------------------------------------------------
    # Total experience
    # --------------------------------------------------------

    if (
        total_minimum is not None
        and total_experience is None
    ):

        return create_check(
            "Work Experience",
            "UNKNOWN",
            "Total work experience was not provided."
        )

    if (
        total_minimum is not None
        and total_experience < total_minimum
    ):

        return create_check(
            "Work Experience",
            "FAIL",
            f"Total work experience of "
            f"{total_experience} months is below "
            f"the published minimum of "
            f"{total_minimum} months."
        )

    # --------------------------------------------------------
    # Current employer experience
    # --------------------------------------------------------

    if (
        current_minimum is not None
        and current_experience is None
    ):

        return create_check(
            "Work Experience",
            "UNKNOWN",
            "Current-employer experience was not provided."
        )

    if (
        current_minimum is not None
        and current_experience < current_minimum
    ):

        return create_check(
            "Work Experience",
            "FAIL",
            f"Current-employer experience of "
            f"{current_experience} months is below "
            f"the published minimum of "
            f"{current_minimum} months."
        )

    return create_check(
        "Work Experience",
        "PASS",
        "User work experience satisfies the "
        "published experience requirements."
    )


# ============================================================
# CREDIT SCORE CHECK
# ============================================================

def check_credit_score(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:

    eligibility = get_eligibility_data(
        loan
    )

    rules = eligibility.get(
        "credit_score"
    )

    if not isinstance(rules, dict):

        return create_check(
            "Credit Score",
            "UNKNOWN",
            "No structured credit-score requirement "
            "was found."
        )

    score = user.get(
        "credit_score"
    )

    if score is None:

        return create_check(
            "Credit Score",
            "UNKNOWN",
            "Credit score was not provided."
        )

    minimum = rules.get(
        "minimum"
    )

    ideal = rules.get(
        "ideal"
    )

    requirement_type = rules.get(
        "type"
    )

    # --------------------------------------------------------
    # Published minimum
    # --------------------------------------------------------

    if minimum is not None:

        if score < minimum:

            return create_check(
                "Credit Score",
                "FAIL",
                f"Credit score {score} is below "
                f"the published minimum of {minimum}.",
                rules.get("source_page")
            )

        return create_check(
            "Credit Score",
            "PASS",
            f"Credit score {score} meets "
            f"the published minimum of {minimum}.",
            rules.get("source_page")
        )

    # --------------------------------------------------------
    # Ideal score
    #
    # IMPORTANT:
    # An ideal score is NOT treated as a minimum.
    # --------------------------------------------------------

    if ideal is not None:

        if score >= ideal:

            return create_check(
                "Credit Score",
                "INFO",
                f"Credit score {score} meets or exceeds "
                f"the lender's ideal score of {ideal}.",
                rules.get("source_page")
            )

        return create_check(
            "Credit Score",
            "INFO",
            f"Credit score {score} is below the lender's "
            f"ideal score of {ideal}, but this does not "
            f"establish ineligibility.",
            rules.get("source_page")
        )

    # --------------------------------------------------------
    # Internal policy
    # --------------------------------------------------------

    if requirement_type == "internal_policy":

        return create_check(
            "Credit Score",
            "UNKNOWN",
            "The lender refers to internal credit policy "
            "without publishing a numeric minimum.",
            rules.get("source_page")
        )

    # --------------------------------------------------------
    # Unknown
    # --------------------------------------------------------

    return create_check(
        "Credit Score",
        "UNKNOWN",
        "No clearly interpretable credit-score "
        "requirement was published."
    )


# ============================================================
# OVERALL ELIGIBILITY STATUS
# ============================================================

def determine_overall_status(
    checks: List[Dict[str, Any]]
) -> str:
    """
    Determine overall eligibility.

    FAIL    -> Not eligible based on published criteria
    UNKNOWN -> Conditional
    INFO    -> Does not affect eligibility
    PASS    -> Criteria satisfied
    """

    statuses = [
        check["status"]
        for check in checks
    ]

    # Explicit failure always takes priority.

    if "FAIL" in statuses:

        return (
            "NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA"
        )

    # Missing information makes the result conditional.

    if "UNKNOWN" in statuses:

        return "CONDITIONAL"

    # INFO does not count as failure.

    return "ELIGIBILITY_CRITERIA_MATCH"


# ============================================================
# INTEREST RATE
# ============================================================

def get_interest_rate(
    loan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Read interest rate directly from normalized product data.
    """

    product = get_product_data(
        loan
    )

    rate = product.get(
        "interest_rate"
    )

    if not isinstance(rate, dict):

        return {
            "rate": None,
            "type": "unknown",
            "original_text": None
        }

    starting_rate = rate.get(
        "starting_rate"
    )

    if starting_rate is None:

        return {
            "rate": None,
            "type": rate.get(
                "rate_type",
                "unknown"
            ),
            "original_text":
                rate.get("original_text")
        }

    return {
        "rate": float(starting_rate),
        "type": rate.get(
            "rate_type",
            "published_rate"
        ),
        "original_text":
            rate.get("original_text")
    }


# ============================================================
# EVALUATE ONE LOAN
# ============================================================

def evaluate_loan(
    user: Dict[str, Any],
    loan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Evaluate one normalized loan product.
    """

    checks = []

    product = get_product_data(
        loan
    )

    eligibility = get_eligibility_data(
        loan
    )

    # --------------------------------------------------------
    # Age
    # --------------------------------------------------------

    if "age" in eligibility:

        checks.append(
            check_age(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Income
    # --------------------------------------------------------

    if "income" in eligibility:

        checks.append(
            check_income(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Loan amount
    # --------------------------------------------------------

    if "loan_amount" in product:

        checks.append(
            check_loan_amount(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Tenure
    # --------------------------------------------------------

    if "tenure" in product:

        checks.append(
            check_tenure(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Employment
    # --------------------------------------------------------

    if "employment" in eligibility:

        checks.append(
            check_employment(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    if "experience" in eligibility:

        checks.append(
            check_experience(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Credit score
    # --------------------------------------------------------

    if "credit_score" in eligibility:

        checks.append(
            check_credit_score(
                user,
                loan
            )
        )

    # --------------------------------------------------------
    # Overall status
    # --------------------------------------------------------

    overall_status = determine_overall_status(
        checks
    )

    # --------------------------------------------------------
    # Interest rate
    # --------------------------------------------------------

    interest = get_interest_rate(
        loan
    )

    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    return {

        "lender": loan.get(
            "lender"
        ),

        "product_name": loan.get(
            "product_name"
        ),

        "eligibility_status":
            overall_status,

        "interest_rate":
            interest,

        "checks":
            checks,

        "source_file":
            loan.get(
                "_json_file"
            )
    }


# ============================================================
# RANKING
# ============================================================

def rank_loans(
    results: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Rank loans by lowest published starting interest rate.

    Products with explicit eligibility failure are excluded.

    Products with unknown interest rates are placed after
    products with known rates.
    """

    eligible = [

        result

        for result in results

        if result[
            "eligibility_status"
        ]
        != "NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA"
    ]

    known_rates = [

        result

        for result in eligible

        if result[
            "interest_rate"
        ]["rate"] is not None
    ]

    unknown_rates = [

        result

        for result in eligible

        if result[
            "interest_rate"
        ]["rate"] is None
    ]

    # Lowest published starting rate first.

    known_rates.sort(
        key=lambda result:
            result[
                "interest_rate"
            ]["rate"]
    )

    return (
        known_rates
        +
        unknown_rates
    )


# ============================================================
# DISPLAY
# ============================================================

def print_result(
    result: Dict[str, Any],
    rank: Optional[int] = None
):

    print(
        "\n----------------------------------------"
    )

    if rank is not None:

        print(
            f"RANK #{rank}"
        )

    print(
        f"Lender: {result['lender']}"
    )

    print(
        f"Product: {result['product_name']}"
    )

    print(
        f"Eligibility: "
        f"{result['eligibility_status']}"
    )

    # --------------------------------------------------------
    # Interest rate
    # --------------------------------------------------------

    rate = result[
        "interest_rate"
    ]["rate"]

    rate_type = result[
        "interest_rate"
    ]["type"]

    original_text = result[
        "interest_rate"
    ]["original_text"]

    if rate is not None:

        print(
            f"Published Rate: {rate}%"
        )

        print(
            f"Rate Type: {rate_type}"
        )

        if original_text:

            print(
                f"Rate Source Text: "
                f"{original_text}"
            )

    else:

        print(
            "Published Rate: UNKNOWN"
        )

    # --------------------------------------------------------
    # Eligibility checks
    # --------------------------------------------------------

    print(
        "\nChecks:"
    )

    if not result["checks"]:

        print(
            "  No eligibility checks available."
        )

    for check in result["checks"]:

        print(
            f"  [{check['status']}] "
            f"{check['condition']}"
        )

        print(
            f"      {check['message']}"
        )

        if check.get("source"):

            print(
                f"      Source: "
                f"{check['source']}"
            )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "\n========================================"
    )

    print(
        "LOAN ELIGIBILITY + RANKING ENGINE V3"
    )

    print(
        "========================================"
    )

    # --------------------------------------------------------
    # Load normalized data only
    # --------------------------------------------------------

    loan_data = load_all_loan_data()

    if not loan_data:

        print(
            "\nNo normalized loan data available."
        )

        return

    print(
        f"\nLoaded {len(loan_data)} "
        f"Personal Loan product(s)."
    )

    # --------------------------------------------------------
    # Display user profile
    # --------------------------------------------------------

    print(
        "\n========================================"
    )

    print(
        "USER PROFILE"
    )

    print(
        "========================================"
    )

    print(
        f"Age: "
        f"{USER_PROFILE['age']}"
    )

    print(
        f"Monthly Income: "
        f"₹{USER_PROFILE['monthly_income']:,}"
    )

    print(
        f"Employment Type: "
        f"{USER_PROFILE['employment_type']}"
    )

    print(
        f"Total Experience: "
        f"{USER_PROFILE['total_work_experience_months']} months"
    )

    print(
        f"Current Employer Experience: "
        f"{USER_PROFILE['current_employer_experience_months']} months"
    )

    print(
        f"Credit Score: "
        f"{USER_PROFILE['credit_score']}"
    )

    print(
        f"Loan Amount: "
        f"₹{USER_PROFILE['loan_amount']:,}"
    )

    print(
        f"Loan Tenure: "
        f"{USER_PROFILE['loan_tenure_months']} months"
    )

    # --------------------------------------------------------
    # Evaluate all loans
    # --------------------------------------------------------

    results = []

    for loan in loan_data:

        result = evaluate_loan(
            USER_PROFILE,
            loan
        )

        results.append(
            result
        )

    # --------------------------------------------------------
    # Rank
    # --------------------------------------------------------

    ranked_results = rank_loans(
        results
    )

    # --------------------------------------------------------
    # Ranked results
    # --------------------------------------------------------

    print(
        "\n========================================"
    )

    print(
        "RANKED LOAN RESULTS"
    )

    print(
        "========================================"
    )

    for index, result in enumerate(
        ranked_results,
        start=1
    ):

        print_result(
            result,
            rank=index
        )

    # --------------------------------------------------------
    # Failed products
    # --------------------------------------------------------

    failed = [

        result

        for result in results

        if result[
            "eligibility_status"
        ]
        ==
        "NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA"
    ]

    if failed:

        print(
            "\n========================================"
        )

        print(
            "NOT ELIGIBLE BASED ON PUBLISHED CRITERIA"
        )

        print(
            "========================================"
        )

        for result in failed:

            print(
                f"\n{result['lender']} "
                f"- {result['product_name']}"
            )

            for check in result["checks"]:

                if check["status"] == "FAIL":

                    print(
                        f"  [FAIL] "
                        f"{check['condition']}: "
                        f"{check['message']}"
                    )

    # --------------------------------------------------------
    # Complete
    # --------------------------------------------------------

    print(
        "\n========================================"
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