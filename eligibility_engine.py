from typing import Dict, List, Any


# ============================================================
# USER PROFILE
# ============================================================

USER_PROFILE = {
    "age": 28,
    "monthly_income": 50000,
    "employment_type": "corporate",

    # In months
    "total_work_experience_months": 36,
    "current_employer_experience_months": 24,

    "credit_score": 750,

    "loan_amount": 500000,
    "loan_tenure_months": 60
}


# ============================================================
# BANK RULES
#
# IMPORTANT:
# These are based on the information we currently extracted
# from SBI and HDFC.
#
# This is NOT the final database schema.
# ============================================================

BANK_RULES = {

    # --------------------------------------------------------
    # SBI
    # --------------------------------------------------------

    "SBI": {
        "product_name": "SBI Personal Loan",

        "age": {
            "min": 21,
            "max": 60
        },

        "income": {
            "corporate": 25000,
            "government_defence": 20000
        },

        "service_months": {
            "corporate": 12,
            "government_defence": 6
        },

        # SBI does not publish a numeric minimum
        # credit score in the information we extracted.
        "credit_score": {
            "type": "internal_policy"
        }
    },


    # --------------------------------------------------------
    # HDFC
    # --------------------------------------------------------

    "HDFC": {
        "product_name": "HDFC Bank Personal Loan",

        "age": {
            "min": 21,
            "max": 60
        },

        "income": {
            "minimum": 25000
        },

        "total_work_experience_months": {
            "minimum": 24
        },

        "current_employer_experience_months": {
            "minimum": 12
        },

        # IMPORTANT:
        # 720 is treated as an IDEAL level,
        # NOT a minimum eligibility threshold.
        "credit_score": {
            "ideal": 720
        }
    }
}


# ============================================================
# RESULT HELPER
# ============================================================

def create_check(
    condition: str,
    status: str,
    message: str
) -> Dict[str, str]:

    return {
        "condition": condition,
        "status": status,
        "message": message
    }


# ============================================================
# AGE CHECK
# ============================================================

def check_age(
    user: Dict[str, Any],
    rules: Dict[str, Any]
):

    age = user.get("age")

    if age is None:

        return create_check(
            "Age",
            "UNKNOWN",
            "User age was not provided."
        )

    minimum = rules.get("min")
    maximum = rules.get("max")

    # --------------------------------------------------------
    # Minimum + maximum
    # --------------------------------------------------------

    if minimum is not None and maximum is not None:

        if minimum <= age <= maximum:

            return create_check(
                "Age",
                "PASS",
                f"Age {age} is within the published "
                f"range of {minimum}-{maximum} years."
            )

        return create_check(
            "Age",
            "FAIL",
            f"Age {age} is outside the published "
            f"range of {minimum}-{maximum} years."
        )

    # --------------------------------------------------------
    # Minimum only
    # --------------------------------------------------------

    if minimum is not None:

        if age >= minimum:

            return create_check(
                "Age",
                "PASS",
                f"Age {age} meets the published "
                f"minimum age of {minimum} years."
            )

        return create_check(
            "Age",
            "FAIL",
            f"Age {age} is below the published "
            f"minimum age of {minimum} years."
        )

    # --------------------------------------------------------
    # Maximum only
    # --------------------------------------------------------

    if maximum is not None:

        if age <= maximum:

            return create_check(
                "Age",
                "PASS",
                f"Age {age} is within the published "
                f"maximum age of {maximum} years."
            )

        return create_check(
            "Age",
            "FAIL",
            f"Age {age} exceeds the published "
            f"maximum age of {maximum} years."
        )

    return create_check(
        "Age",
        "UNKNOWN",
        "No applicable published age requirement was found."
    )


# ============================================================
# INCOME CHECK
# ============================================================

def check_income(
    user: Dict[str, Any],
    income_rules: Dict[str, Any]
):

    income = user.get("monthly_income")

    if income is None:

        return create_check(
            "Monthly Income",
            "UNKNOWN",
            "Monthly income was not provided."
        )

    employment = user.get(
        "employment_type"
    )

    # --------------------------------------------------------
    # Employment-specific minimum
    # Example:
    #
    # corporate: 25000
    # government_defence: 20000
    # --------------------------------------------------------

    if employment in income_rules:

        minimum = income_rules[employment]

        if income >= minimum:

            return create_check(
                "Monthly Income",
                "PASS",
                f"Monthly income ₹{income:,} meets the "
                f"published minimum of ₹{minimum:,} "
                f"for {employment.replace('_', ' ')} employees."
            )

        return create_check(
            "Monthly Income",
            "FAIL",
            f"Monthly income ₹{income:,} is below the "
            f"published minimum of ₹{minimum:,} "
            f"for {employment.replace('_', ' ')} employees."
        )

    # --------------------------------------------------------
    # General minimum
    # Example:
    #
    # minimum: 25000
    # --------------------------------------------------------

    if "minimum" in income_rules:

        minimum = income_rules["minimum"]

        if income >= minimum:

            return create_check(
                "Monthly Income",
                "PASS",
                f"Monthly income ₹{income:,} meets the "
                f"published minimum of ₹{minimum:,}."
            )

        return create_check(
            "Monthly Income",
            "FAIL",
            f"Monthly income ₹{income:,} is below the "
            f"published minimum of ₹{minimum:,}."
        )

    return create_check(
        "Monthly Income",
        "UNKNOWN",
        "No applicable published income rule "
        "was found for this employment type."
    )


# ============================================================
# WORK EXPERIENCE CHECK
# ============================================================

def check_experience(
    user: Dict[str, Any],
    rules: Dict[str, Any]
):

    results = []


    # ========================================================
    # TOTAL WORK EXPERIENCE
    # ========================================================

    if "total_work_experience_months" in rules:

        value = user.get(
            "total_work_experience_months"
        )

        if value is None:

            results.append(
                create_check(
                    "Total Work Experience",
                    "UNKNOWN",
                    "Total work experience was not provided."
                )
            )

        else:

            minimum = rules[
                "total_work_experience_months"
            ]["minimum"]

            if value >= minimum:

                results.append(
                    create_check(
                        "Total Work Experience",
                        "PASS",
                        f"Total work experience of {value} months "
                        f"meets the published minimum of "
                        f"{minimum} months."
                    )
                )

            else:

                results.append(
                    create_check(
                        "Total Work Experience",
                        "FAIL",
                        f"Total work experience of {value} months "
                        f"is below the published minimum of "
                        f"{minimum} months."
                    )
                )


    # ========================================================
    # CURRENT EMPLOYER EXPERIENCE
    # ========================================================

    if "current_employer_experience_months" in rules:

        value = user.get(
            "current_employer_experience_months"
        )

        if value is None:

            results.append(
                create_check(
                    "Current Employer Experience",
                    "UNKNOWN",
                    "Current employer experience "
                    "was not provided."
                )
            )

        else:

            minimum = rules[
                "current_employer_experience_months"
            ]["minimum"]

            if value >= minimum:

                results.append(
                    create_check(
                        "Current Employer Experience",
                        "PASS",
                        f"Current employer experience of "
                        f"{value} months meets the published "
                        f"minimum of {minimum} months."
                    )
                )

            else:

                results.append(
                    create_check(
                        "Current Employer Experience",
                        "FAIL",
                        f"Current employer experience of "
                        f"{value} months is below the "
                        f"published minimum of {minimum} months."
                    )
                )


    # ========================================================
    # SBI EMPLOYMENT-SPECIFIC SERVICE REQUIREMENT
    # ========================================================

    if "service_months" in rules:

        employment = user.get(
            "employment_type"
        )

        value = user.get(
            "current_employer_experience_months"
        )

        service_rules = rules[
            "service_months"
        ]

        if employment not in service_rules:

            results.append(
                create_check(
                    "Employment Service Requirement",
                    "UNKNOWN",
                    "No published service requirement "
                    "was found for this employment type."
                )
            )

        elif value is None:

            results.append(
                create_check(
                    "Employment Service Requirement",
                    "UNKNOWN",
                    "Current service period was not provided."
                )
            )

        else:

            minimum = service_rules[
                employment
            ]

            if value >= minimum:

                results.append(
                    create_check(
                        "Employment Service Requirement",
                        "PASS",
                        f"Service period of {value} months "
                        f"meets the published minimum of "
                        f"{minimum} months."
                    )
                )

            else:

                results.append(
                    create_check(
                        "Employment Service Requirement",
                        "FAIL",
                        f"Service period of {value} months "
                        f"is below the published minimum "
                        f"of {minimum} months."
                    )
                )


    return results


# ============================================================
# CREDIT SCORE CHECK
# ============================================================

def check_credit_score(
    user: Dict[str, Any],
    rules: Dict[str, Any]
):

    score = user.get(
        "credit_score"
    )


    # ========================================================
    # NO CREDIT SCORE PROVIDED
    # ========================================================

    if score is None:

        return create_check(
            "Credit Score",
            "UNKNOWN",
            "Credit score was not provided."
        )


    # ========================================================
    # INTERNAL POLICY
    # ========================================================

    if rules.get("type") == "internal_policy":

        return create_check(
            "Credit Score",
            "UNKNOWN",
            f"Credit score {score} was provided, but the "
            f"lender does not publish a numeric minimum. "
            f"The lender states that credit score is "
            f"considered according to internal policy."
        )


    # ========================================================
    # IDEAL CREDIT SCORE
    #
    # IMPORTANT:
    # Being below the ideal score does NOT mean FAIL.
    # ========================================================

    if "ideal" in rules:

        ideal = rules["ideal"]

        if score >= ideal:

            return create_check(
                "Credit Score",
                "PASS",
                f"Credit score {score} meets or exceeds "
                f"the lender's published ideal level "
                f"of {ideal}."
            )

        return create_check(
            "Credit Score",
            "INFO",
            f"Credit score {score} is below the lender's "
            f"published ideal level of {ideal}. This does "
            f"not by itself establish ineligibility."
        )


    # ========================================================
    # TRUE NUMERIC MINIMUM
    #
    # Only use FAIL when the source explicitly says
    # the value is a minimum requirement.
    # ========================================================

    if "minimum" in rules:

        minimum = rules["minimum"]

        if score >= minimum:

            return create_check(
                "Credit Score",
                "PASS",
                f"Credit score {score} meets the "
                f"published minimum of {minimum}."
            )

        return create_check(
            "Credit Score",
            "FAIL",
            f"Credit score {score} is below the "
            f"published minimum of {minimum}."
        )


    # ========================================================
    # NO USABLE RULE
    # ========================================================

    return create_check(
        "Credit Score",
        "UNKNOWN",
        "No numeric credit score requirement "
        "was published."
    )


# ============================================================
# OVERALL STATUS
# ============================================================

def calculate_overall_status(
    checks: List[Dict[str, str]]
):

    statuses = [
        check["status"]
        for check in checks
    ]


    # --------------------------------------------------------
    # Any explicit failure
    # --------------------------------------------------------

    if "FAIL" in statuses:

        return "NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA"


    # --------------------------------------------------------
    # Unknown information
    # --------------------------------------------------------

    if "UNKNOWN" in statuses:

        return "CONDITIONAL"


    # --------------------------------------------------------
    # No failures and no unknowns
    #
    # INFO does not count as a failure.
    # --------------------------------------------------------

    return "ELIGIBILITY_CRITERIA_MATCH"


# ============================================================
# MAIN ELIGIBILITY ENGINE
# ============================================================

def check_eligibility(
    user: Dict[str, Any],
    bank_name: str
):

    if bank_name not in BANK_RULES:

        raise ValueError(
            f"Bank '{bank_name}' is not configured."
        )


    rules = BANK_RULES[
        bank_name
    ]


    checks = []


    # ========================================================
    # AGE
    # ========================================================

    if "age" in rules:

        checks.append(
            check_age(
                user,
                rules["age"]
            )
        )


    # ========================================================
    # INCOME
    # ========================================================

    if "income" in rules:

        checks.append(
            check_income(
                user,
                rules["income"]
            )
        )


    # ========================================================
    # EXPERIENCE
    # ========================================================

    checks.extend(
        check_experience(
            user,
            rules
        )
    )


    # ========================================================
    # CREDIT SCORE
    # ========================================================

    if "credit_score" in rules:

        checks.append(
            check_credit_score(
                user,
                rules["credit_score"]
            )
        )


    # ========================================================
    # OVERALL RESULT
    # ========================================================

    overall_status = calculate_overall_status(
        checks
    )


    return {
        "lender": bank_name,
        "product_name": rules["product_name"],
        "overall_status": overall_status,
        "checks": checks
    }


# ============================================================
# PRINT RESULT
# ============================================================

def print_result(
    result: Dict[str, Any]
):

    print("\n========================================")
    print(result["lender"])
    print(result["product_name"])
    print("========================================")

    print(
        f"\nOverall Status: "
        f"{result['overall_status']}"
    )

    print("\nEligibility Checks:")

    for check in result["checks"]:

        print(
            f"\n[{check['status']}] "
            f"{check['condition']}"
        )

        print(
            f"    {check['message']}"
        )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("\n========================================")
    print("PERSONAL LOAN ELIGIBILITY ENGINE V1")
    print("========================================")

    print("\nUser Profile:")

    for key, value in USER_PROFILE.items():

        print(
            f"  {key}: {value}"
        )


    # --------------------------------------------------------
    # Test every configured bank
    # --------------------------------------------------------

    for bank_name in BANK_RULES:

        result = check_eligibility(
            USER_PROFILE,
            bank_name
        )

        print_result(
            result
        )