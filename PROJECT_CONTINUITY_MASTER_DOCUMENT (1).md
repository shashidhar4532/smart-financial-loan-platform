# PROJECT CONTINUITY MASTER DOCUMENT
## Smart Financial Loan Comparison and Recommendation Platform

> **Purpose of this file:** This is the master context-recovery document for continuing the project in a completely new ChatGPT conversation. It is intentionally detailed. If the previous conversation is lost, upload this file first and tell the new chat: **"Read this continuity document first and continue from the current state. Do not restart or redesign anything unless necessary."**

---

# 0. HOW TO USE THIS DOCUMENT IN A NEW CHAT

When starting a new chat:

1. Upload this file.
2. If possible, also upload the current project ZIP/folder or the relevant Python/JSON files.
3. Tell ChatGPT:
   - Read the continuity document first.
   - Treat it as the project state.
   - Inspect the actual current files before changing code.
   - Do not recreate already-completed work.
   - Do not give a huge roadmap unless asked.
   - Work one technical factor at a time.
   - When code is requested, provide complete replacement files when appropriate, not isolated fragments.
   - Preserve working behavior and make the smallest necessary change.
4. Continue from the **"CURRENT IMMEDIATE TASK"** section at the bottom.

### Important
This document records the project state based on the work completed in the previous conversation. The actual source files remain authoritative if they differ from this document. When the actual files are available, inspect them before modifying them.

---

# 1. PROJECT IDENTITY

## Project title

**Smart Financial Loan Comparison and Recommendation Platform**

## Project type

Final-year AI / Data Science project.

## Main objective

Build a platform that:
- collects loan-product information from credible sources,
- stores and normalizes it,
- checks a user's financial/profile information against published loan eligibility criteria,
- calculates loan costs such as EMI,
- compares loan products,
- ranks/recommends suitable products,
- and eventually provides the same functionality through web/mobile UI and a multilingual chatbot.

The project is intended to be explainable rather than a black-box "AI says this is best" system.

---

# 2. ORIGINAL REPORT / SOURCE CONTEXT

The original uploaded project report is titled:

**Smart Financial Loan Comparison and Recommendation Platform**

The report's abstract and architecture describe a centralized platform for:
- loan comparison,
- personalized recommendations,
- EMI calculation,
- interest-rate comparison,
- tenure comparison,
- processing-fee comparison,
- eligibility checking.

The report describes:
- ReactJS frontend,
- Node.js/Express backend,
- MongoDB database.

The report's workflow is approximately:

1. User enters financial information.
2. EMI is calculated.
3. Loan data is retrieved.
4. Loan products are compared.
5. Recommendation is generated.
6. Results are displayed.

The report's EMI formula uses:
- `P` = principal
- `r` = monthly interest rate
- `n` = number of monthly installments

The report's functional requirements include:
- user input,
- EMI calculation,
- loan data retrieval,
- comparison,
- recommendation,
- displaying results,
- modifying inputs.

The report's modules include:
- UI module,
- backend module,
- database module,
- recommendation module.

The report says recommendation may use predefined rules or algorithms.

---

# 3. IMPORTANT REPORT INCONSISTENCY

The report contains an inconsistency between sections.

The architecture and Appendix C indicate:

- ReactJS
- Node.js / Express
- MongoDB

However, Table 4.1 lists technologies including:
- Python
- Kotlin/Java Android
- Flask
- Firebase/SQLite
- scikit-learn
- Pandas/NumPy
- content-based/collaborative/hybrid recommendation
- REST
- Firebase

Do not silently "fix" this source inconsistency when writing the academic report.

For the implementation currently being developed, the practical direction is:
- Python for data processing / eligibility / recommendation experimentation,
- ReactJS for frontend,
- Node.js/Express as application/API layer,
- MongoDB as intended application database.

The Python scripts currently under development are being used as the data-normalization and eligibility/ranking layer.

---

# 4. PRODUCT VISION

The final application should have three ways for a user to interact.

## Mode A — Search

User searches/filter loan products.

Example:
- "Personal loans under ₹5 lakh"
- "Loans for salaried employees"
- "Personal loan below 12% starting rate"

The search should return relevant normalized products.

## Mode B — Click/Form

User selects a category/product and enters information.

The form should be dynamic where possible.

Do NOT create one enormous form asking every possible question for every loan category.

The questions should be driven by the eligibility requirements relevant to the selected products/category.

## Mode C — Chatbot

A multilingual chatbot asks the user questions conversationally.

Example flow:
- User: "I need a personal loan."
- Bot asks loan amount.
- Bot asks income.
- Bot asks employment type.
- Bot asks tenure.
- Bot asks other relevant criteria only if required.
- Backend checks products.
- Bot explains results.

The chatbot is a user interface to the same backend engine, not a separate recommendation system.

---

# 5. SHARED BACKEND PRINCIPLE

The three interaction modes should ultimately share the same business logic:

```text
Search UI
     \
Form UI ----> Shared Eligibility / Comparison / Recommendation Engine
     /
Chatbot
```

All should use the same:
- normalized loan data,
- eligibility rules,
- financial calculations,
- ranking/recommendation logic,
- source/provenance information.

This prevents different answers being produced by the chatbot and the normal UI.

---

# 6. TARGET PLATFORMS

Desired:
- Web
- Mobile

The exact mobile implementation has not yet been finalized.

The chatbot should eventually support:
- multilingual text,
- speech input,
- speech output.

---

# 7. INITIAL LANGUAGES

Earlier discussion suggested:
- English
- Hindi
- Kannada

This is not necessarily permanently locked; treat it as the current intended starting set unless later changed.

---

# 8. INITIAL LOAN CATEGORIES

The initial categories are:

1. Personal Loan
2. Home Loan
3. Education Loan
4. Vehicle Loan
5. Gold Loan

Current technical work is focused on:

**Personal Loans**

Do not prematurely implement all five categories before the Personal Loan data/eligibility pipeline is stable.

---

# 9. DATA ACQUISITION STRATEGY

Loan data will be obtained through a combination of sources, including web scraping.

## Preferred source hierarchy

### Primary
Official lender/bank websites.

### Regulatory/contextual
RBI and government/regulatory sources.

### Secondary
Reputable financial aggregators and comparison sites.

If sources conflict:
- preserve the conflict,
- preserve provenance,
- prefer official lender information where appropriate,
- do not silently delete conflicting values.

---

# 10. SCRAPING APPROACH

Different websites may be:
- static HTML,
- JavaScript-rendered,
- dynamically loaded,
- structured differently,
- changed over time.

Potential tools:

### Static pages
- requests
- BeautifulSoup
- Scrapy

### JavaScript-heavy pages
- Playwright

Do not bypass:
- CAPTCHA,
- authentication,
- access controls.

The scraper should collect:
- source URL,
- retrieval timestamp,
- relevant page text/data,
- original wording,
- structured fields where possible.

A useful raw-data strategy is to preserve both:
1. raw source representation,
2. standardized/normalized representation.

---

# 11. DATA UPDATE STRATEGY

Desired behavior:
- daily data updates,
- on-demand refresh.

The system should eventually be able to refresh lender data without manually rewriting the application.

Because websites can change:
- extraction should be robust,
- source text should be retained,
- parser failures should be visible,
- normalized data should not silently become incorrect.

---

# 12. DATA MODELING PRINCIPLE

There are two major data groups.

## A. User profile/input data

Potential fields include:
- age
- monthly income
- employment type
- total work experience
- current employer experience
- credit score
- requested loan amount
- requested tenure

These should be requested only when relevant.

## B. Loan product data

Potential fields:
- lender
- category
- product name
- loan amount min/max
- interest rate
- interest-rate type
- tenure min/max
- processing fee
- age eligibility
- income eligibility
- employment eligibility
- work-experience requirements
- credit-score requirement
- documents
- source URL
- source type
- retrieval date
- verification status
- original source text

---

# 13. FLEXIBLE LOAN SCHEMA

Different loan categories can have different eligibility criteria.

Therefore, the normalized schema must be flexible.

Examples:
- Personal loan may need salary/employment rules.
- Home loan may have property-related fields.
- Education loan may need student/course/institution information.
- Vehicle loan may need vehicle-related fields.
- Gold loan may need collateral information.

Do not make every field mandatory for every category.

---

# 14. VERY IMPORTANT ELIGIBILITY SEMANTICS

The engine deliberately uses four statuses:

```text
PASS
FAIL
UNKNOWN
INFO
```

## PASS

The user's value satisfies a published lender criterion.

Example:

```text
Published minimum income = ₹25,000
User income = ₹50,000
=> PASS
```

## FAIL

The user's value conflicts with an explicitly published criterion.

Example:

```text
Published minimum income = ₹25,000
User income = ₹20,000
=> FAIL
```

## UNKNOWN

The lender has not publicly specified enough information to determine the result.

This is critical.

**UNKNOWN must NOT automatically become FAIL.**

Example:

If SBI does not publish a self-employed income rule, then:
- do not assume self-employed is rejected,
- return UNKNOWN.

## INFO

Non-blocking information.

---

# 15. OVERALL ELIGIBILITY STATUS

Current engine logic:

```text
IF any criterion is FAIL:
    overall = NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA

ELSE IF any relevant criterion is UNKNOWN:
    overall = CONDITIONAL

ELSE:
    overall = ELIGIBILITY_CRITERIA_MATCH
```

INFO does not create failure.

This logic is intentional.

---

# 16. CREDIBILITY / LANGUAGE RULE

The platform must not promise loan approval.

Use wording such as:

- "Matches published criteria."
- "Appears compatible based on available published criteria."
- "Eligibility is conditional because some criteria are not publicly specified."
- "This result is based on the lender's currently available published information."

Do NOT say:

- "The bank will approve your loan."
- "Guaranteed approval."
- "You will get this loan."

The engine is an eligibility-screening/recommendation tool, not an underwriting decision.

---

# 17. CURRENT PROJECT FILE STRUCTURE

Relevant current files:

```text
data/
├── processed/
│   ├── sbi/
│   │   └── sbi_personal_loan.json
│   └── hdfc_personal_loan_v2.json
│
└── normalized/
    ├── state_bank_of_india_personal_loan_normalized_v2.json
    └── hdfc_bank_personal_loan_normalized_v2.json

loan_data_normalizer.py
hdfc_personal_normalizer.py
eligibility_engine_v2.py
```

GitHub repository mentioned in the original report:

```text
https://github.com/vinod-Yarashi/loan-recommendation-system
```

---

# 18. CURRENT BANK: SBI

## Raw file

```text
data\processed\sbi\sbi_personal_loan.json
```

## Normalized file

```text
data\normalized\state_bank_of_india_personal_loan_normalized_v2.json
```

## Current normalized product

Lender:
```text
State Bank of India
```

Category:
```text
Personal Loan
```

Product:
```text
SBI Personal Loan
```

---

# 19. SBI LOAN AMOUNT

Current published data:

```text
Minimum: ₹1 lakh
Maximum: ₹50 lakh
```

Original wording also says:

```text
subject to EMI/NMI Ratio upto 65% & 30-times NMI, whichever is lower
```

This means:
- ₹50 lakh should not be interpreted as an unconditional guaranteed maximum for every user.
- EMI/NMI and NMI-related constraints matter.

This is an example of why source wording and conditional rules must be retained.

---

# 20. SBI INTEREST RATE

Current published information:

```text
Starting from 10.00%
```

Current normalized starting rate:

```text
10.0
```

The normalized data/engine currently has an issue where the displayed rate type may still appear as:

```text
unknown
```

even though the source clearly indicates a starting rate.

This is a known cleanup item.

---

# 21. SBI TENURE

Current problem:

The normalizer has not extracted a reliable tenure range.

Current warning:

```text
tenure range not found
```

Therefore the engine currently treats SBI tenure as UNKNOWN.

Do not invent a tenure range.

The next data task should be to inspect the raw SBI source and improve tenure extraction only if the source supports it.

---

# 22. SBI PROCESSING FEE

Current normalized information:

```text
percentage = 1.5%
minimum = ₹1,000
maximum = ₹15,000
```

There are source-specific waiver conditions.

Do not assume the waiver applies universally.

---

# 23. SBI AGE

Current normalized information:

```text
minimum age = 21
maximum age = 60
```

Source also contains a special case where government/defence applicants above 60 may be considered case-by-case.

Do not turn the case-by-case statement into an unconditional rule.

---

# 24. SBI INCOME

General minimum income:

```text
null
```

Employment-specific published values:

```text
government/defence = ₹20,000
corporate = ₹25,000
```

This means the engine can evaluate these employment types but should not invent a general income threshold.

---

# 25. SBI WORK EXPERIENCE

General total experience:

```text
null
```

Employment-specific values:

```text
government/defence = 6 months
corporate = 12 months
```

---

# 26. SBI CREDIT SCORE

No numerical minimum or ideal score has been extracted.

Current representation:

```text
minimum = null
ideal = null
type = internal_policy
```

The source indicates a decent credit score according to internal bank policy.

Therefore:
- do not create an invented score such as 700/750,
- keep this criterion UNKNOWN when the user provides a numeric score unless the source supports a numeric comparison.

---

# 27. SBI EMPLOYMENT

Current normalized output recognizes:

```text
government/defence sector employees
corporate sector employees
```

The normalizer also retains source wording.

Important:
SBI does not currently have an explicit self-employed-specific rule in the extracted data.

Therefore:

```text
self-employed + SBI
=> Employment UNKNOWN
```

not FAIL.

---

# 28. SBI OTHER CONDITIONS

Source contains conditions such as:
- salary package account,
- Indian national,
- internal credit policy.

These should be treated carefully.

Do not turn every descriptive condition into a hard automated rejection unless the source clearly supports that interpretation and the application has the necessary user field.

---

# 29. SBI NORMALIZER

File:

```text
loan_data_normalizer.py
```

The normalizer was rebuilt to recursively scan:

```text
data/processed
```

and generate normalized output.

Current behavior:
- successfully finds SBI JSON,
- extracts structured loan fields,
- saves normalized output.

Employment normalization was improved to read structured fields such as:
- minimum salary,
- minimum service period,

and map:
- corporate/private,
- government/defence.

It also uses page/source text as fallback.

Current output recognizes the important employment-specific values.

There is some noisy source text in `allowed_employment_text`, but the main structured fields are working.

Current known warning:

```text
tenure range not found
```

---

# 30. CURRENT BANK: HDFC

## Raw file

```text
data/processed/hdfc_personal_loan_v2.json
```

## Normalizer

```text
hdfc_personal_normalizer.py
```

## Normalized file

```text
data/normalized/hdfc_bank_personal_loan_normalized_v2.json
```

---

# 31. HDFC LOAN AMOUNT

Current normalized values:

```text
minimum = ₹25,000
maximum = ₹50,00,000
```

Source wording:

```text
₹25,000 to ₹50 lakh
```

---

# 32. HDFC INTEREST RATE

Current published range:

```text
9.99% - 24.00%
```

Current normalized values:

```text
starting/minimum = 9.99%
maximum = 24.00%
rate_type = published_range
```

Important:
The eligibility engine may still display `rate_type = unknown` even though the normalized data contains `published_range`.

This is a later bug to fix.

---

# 33. HDFC TENURE CONFLICT

This is currently the most important unresolved issue.

The source currently contains two tenure ranges:

```text
3 months to 72 months
```

and

```text
12 months to 60 months
```

The normalizer deliberately preserves both.

Current validation reports a conflict because multiple published ranges exist.

Current normalized state effectively contains:
- one range 3–72
- another range 12–60
- conflict status such as `conflicting_source_values`
- original source text for both.

DO NOT silently delete one range.

DO NOT arbitrarily decide that 3–72 or 12–60 is the truth without source/context evidence.

The eligibility engine currently uses the first range in some calculations, meaning a 60-month request can currently PASS.

That behavior is temporary and must be revisited.

---

# 34. HDFC PROCESSING FEE

Current normalized information:

```text
maximum processing fee = ₹6,500
```

Do not invent a percentage if the normalized source does not provide one.

---

# 35. HDFC AGE

Current normalized information:

```text
minimum = 21
maximum = 60
```

---

# 36. HDFC INCOME

Current normalized minimum:

```text
₹25,000
```

---

# 37. HDFC WORK EXPERIENCE

Current normalized values:

```text
total experience = 24 months
current employer experience = 12 months
```

---

# 38. HDFC CREDIT SCORE

Current normalized information:

```text
ideal = 720
minimum = not specified
```

Therefore:
- a score below 720 should not automatically be treated as FAIL unless the source defines 720 as a minimum,
- 720 is currently an "ideal" threshold, not a hard minimum.

---

# 39. HDFC EMPLOYMENT

Current normalized representation:

```python
{
    "salaried": True,
    "self_employed": False,
    "allowed_employment_text": [
        "Employees of private limited companies",
        "Employees of public sector undertakings"
    ],
    "source_pages": [
        "eligibility",
        "main_product",
        "salaried"
    ]
}
```

The normalizer intentionally uses tri-state semantics:

```text
None = not specified
True = explicitly eligible
False = explicitly not eligible
```

HDFC currently has:
- salaried = explicitly eligible
- self-employed = explicitly ineligible

Therefore:

```text
self-employed + HDFC
=> FAIL
```

This has already been tested successfully.

---

# 40. HDFC NORMALIZER CHANGES

File:

```text
hdfc_personal_normalizer.py
```

A complete replacement was created and successfully run.

The important function is:

```text
extract_employment()
```

It detects:
- explicitly ineligible self-employed language,
- explicitly eligible self-employed language,
- salaried patterns,
- private limited companies,
- public sector undertakings.

The key principle is:

```text
not mentioned != not eligible
```

Only explicit restrictions become FAIL.

---

# 41. ELIGIBILITY ENGINE

File:

```text
eligibility_engine_v2.py
```

The file banner currently says:

```text
LOAN ELIGIBILITY + RANKING ENGINE V3
```

It reads:

```text
data/normalized
```

and currently loads:
- HDFC
- SBI

---

# 42. CURRENT TEST PROFILE

Standard test profile used:

```python
age = 28
monthly_income = 50000
employment_type = "corporate"
total_work_experience_months = 36
current_employer_experience_months = 24
credit_score = 750
loan_amount = 500000
loan_tenure_months = 60
```

Equivalent user profile:

- Age: 28
- Monthly income: ₹50,000
- Employment: corporate
- Total work experience: 36 months
- Current employer experience: 24 months
- Credit score: 750
- Requested amount: ₹5,00,000
- Requested tenure: 60 months

---

# 43. TESTS COMPLETED

## Test 1 — Normal corporate profile

Inputs:
- income ₹50,000
- loan amount ₹5 lakh
- tenure 60 months
- corporate
- age 28
- credit score 750

Observed:
- HDFC = CONDITIONAL
- SBI = CONDITIONAL

Known reason:
- most available criteria PASS,
- some criteria remain UNKNOWN because lender data is incomplete/conditional.

---

## Test 2 — Low income

Monthly income changed to:

```text
₹20,000
```

Observed:
- HDFC FAIL on minimum income.
- SBI FAIL on corporate income requirement.

This confirmed income checking works.

---

## Test 3 — Loan amount above limit

There was a number clarification during testing:

```text
600,000 = ₹6 lakh
```

not ₹60 lakh.

The actual ₹60 lakh test used:

```text
6,000,000
```

Observed:
- HDFC FAIL loan amount.
- SBI FAIL loan amount.

This confirmed loan amount checking.

---

## Test 4 — Age below minimum

Age changed to:

```text
20
```

while loan amount remained above maximum.

Observed:
- HDFC FAIL age.
- SBI FAIL age.
- Both also FAIL loan amount.

This confirmed multiple failure reasons can be returned.

---

## Test 5 — Self-employed

Employment changed to:

```text
self_employed
```

Loan amount restored to:

```text
₹5 lakh
```

### HDFC

Observed:

```text
NOT ELIGIBLE
[FAIL] Employment: Self-employed applicants are not listed as eligible.
```

This is correct based on the normalized explicit restriction.

### SBI

Observed:

```text
CONDITIONAL
```

with employment:

```text
UNKNOWN
```

and other unknowns where SBI does not publish self-employed-specific rules.

This is correct.

---

# 44. KEY DEVELOPMENT LESSON FROM TESTING

This is one of the most important design decisions in the whole project:

```text
Explicit restriction
        ↓
      FAIL

Explicit eligibility
        ↓
      PASS

No published rule / insufficient information
        ↓
     UNKNOWN
```

Never implement:

```text
not found => FAIL
```

That would create false rejections.

---

# 45. CURRENT RANKING LOGIC

The current ranking implementation is basic.

It currently prioritizes:
- eligible/conditional products,
- then sorts largely by starting interest rate.

This is NOT the final recommendation system.

It does not yet fully model:
- EMI,
- total interest,
- processing fee impact,
- conflicting tenure rules,
- eligibility certainty,
- other product costs.

Do not treat the current ranking as the final platform recommendation logic.

---

# 46. FUTURE COMPARISON / RANKING REQUIREMENTS

The eventual comparison engine should calculate, where source data supports it:

### EMI

For principal `P`, monthly rate `r`, and number of months `n`:

```text
EMI = P × r × (1+r)^n / ((1+r)^n - 1)
```

If annual interest rate is `R`:

```text
r = R / (12 × 100)
```

if `R` is represented as a percentage.

### Total payment

```text
Total Payment = EMI × n
```

### Total interest

```text
Total Interest = Total Payment - Principal
```

### Processing fee

Use the published fee rule.

For example, if a product has:
- percentage fee,
- minimum,
- maximum,

the calculation should respect the source rule rather than blindly multiplying by the percentage.

Waivers/conditional fees need their own logic when enough user/product information exists.

---

# 47. IMPORTANT INTEREST-RATE CAVEAT

Published rates are not necessarily the rate the individual user will receive.

For example:
- "starting from 10%" is a starting rate, not a guaranteed personalized rate.
- A range such as 9.99%–24% is not enough to know the user's exact offered rate.

Therefore the comparison should label rates accurately:
- starting rate,
- published range,
- representative rate,
- exact rate if available.

Do not calculate a guaranteed personalized EMI using a rate that the bank has not actually offered.

If the user asks for an estimate, label it as an estimate and explain the assumption.

---

# 48. IMPORTANT TENURE CONFLICT PRINCIPLE

HDFC currently has:

```text
3–72 months
```

and

```text
12–60 months
```

Possible future handling should preserve:
- both values,
- source text,
- source page,
- retrieval time,
- conditions if available.

Potential approaches can be discussed later, but the implementation should not silently throw away one value.

If the source context cannot determine which range applies:
- represent tenure as ambiguous/conditional,
- do not make an overconfident PASS/FAIL.

---

# 49. KNOWN ISSUE LIST

## Issue A — HDFC tenure conflict
Current source values:
- 3–72
- 12–60

Need a deliberate conflict-handling design.

## Issue B — SBI tenure extraction
Current:
```text
tenure range not found
```

Need source inspection and improved extraction if supported.

## Issue C — Interest-rate type display
HDFC normalized:
```text
published_range
```

SBI:
```text
starting from 10%
```

Engine may still show:
```text
unknown
```

Need to fix mapping/display.

## Issue D — Ranking too basic
Current ranking is rate-oriented.

Need eventual financial comparison using:
- EMI,
- total interest,
- processing fee,
- tenure,
- eligibility state,
- source certainty.

## Issue E — SBI allowed-employment text is somewhat noisy
The structured employment fields work, but `allowed_employment_text` contains some source-text noise.

This is a cleanup item, not a blocker.

---

# 50. TEAMMATE WORK DIVISION

A teammate is scraping different banks in parallel.

Current division:

## Teammate
Responsible for:
- scraping additional banks/lenders,
- collecting raw/processed data,
- preserving source information.

## Current implementation track
Responsible for:
- normalization,
- schema,
- eligibility engine,
- comparison,
- ranking/recommendation,
- eventual integration.

When teammate provides a new lender:
1. inspect raw data,
2. do not assume its structure matches SBI/HDFC,
3. normalize into the common schema,
4. preserve source wording,
5. preserve missing/ambiguous values,
6. add lender-specific rules only when supported.

---

# 51. RECOMMENDED DATA PIPELINE

Current conceptual pipeline:

```text
Official / Secondary Sources
          |
          v
      Scrapers
          |
          v
   data/processed/
          |
          v
      Normalizers
          |
          v
   data/normalized/
          |
          v
 Eligibility Engine
          |
          +------> PASS / FAIL / UNKNOWN / INFO
          |
          v
 Financial Comparison
          |
          v
 Ranking / Recommendation
          |
          v
 React / Mobile / Chatbot
```

---

# 52. SOURCE PROVENANCE

For every normalized field where practical, retain:
- original source text,
- source URL,
- source page/section,
- retrieval timestamp,
- parsed value,
- parsing status.

Example concept:

```json
{
  "value": 9.99,
  "source_url": "...",
  "source_page": "salaried",
  "original_text": "Interest Rate Salaried: 9.99% - 24.00%",
  "retrieved_at": "..."
}
```

Exact implementation can vary.

---

# 53. DO NOT OVER-NORMALIZE AMBIGUOUS LANGUAGE

Examples:

```text
10.5% onwards
```

should not become:

```text
interest_rate = 10.5
```

without preserving the fact that it is a starting rate.

Similarly:

```text
up to ₹50 lakh
```

should retain "up to" semantics.

Similarly:

```text
case-by-case
```

should not become a hard PASS/FAIL rule.

Similarly:

```text
decent credit score as per internal policy
```

should not become a guessed numerical threshold.

---

# 54. RECOMMENDATION PHILOSOPHY

The recommendation should eventually be explainable.

A result should be able to show:

```text
Why this product appears in the results:
- Loan amount matches published range.
- Employment criterion is explicitly satisfied / not specified.
- Income criterion is satisfied.
- Published starting rate is X%.
- Estimated EMI at assumed rate is ₹Y.
- Processing fee is approximately ₹Z.
- Some lender criteria are not publicly specified.
```

Do not create an opaque score without explanation.

Machine learning can be added later, but the rule/data foundation should remain understandable.

---

# 55. FUTURE CHATBOT DESIGN

The chatbot should not contain a separate hardcoded recommendation engine.

Instead:

```text
User message
   ↓
Language understanding / intent extraction
   ↓
Structured user profile
   ↓
Shared eligibility engine
   ↓
Comparison / recommendation
   ↓
Natural-language response
```

For multilingual support, the chatbot should eventually map different-language responses to the same internal structured fields.

Example internal representation:

```json
{
  "loan_category": "personal",
  "loan_amount": 500000,
  "tenure_months": 60,
  "monthly_income": 50000,
  "employment_type": "corporate",
  "age": 28
}
```

The language layer should not alter eligibility rules.

---

# 56. SPEECH SUPPORT

Desired eventually:
- speech-to-text input,
- text response,
- text-to-speech output.

Speech should be treated as another interface to the same chatbot/business logic.

Do not build separate eligibility logic for speech.

---

# 57. DATABASE DIRECTION

The original report specifies MongoDB.

The normalized JSON files currently serve as the development data layer.

Eventually, normalized products can be stored in MongoDB with:
- product fields,
- eligibility rules,
- provenance,
- source history,
- retrieval timestamps,
- update status.

The exact database schema has not yet been finalized.

Do not jump into database implementation until the normalized schema is stable enough.

---

# 58. FRONTEND DIRECTION

Original report:
- ReactJS.

Potential UI eventually needs:
- loan category selection,
- search/filter,
- dynamic form,
- EMI calculator,
- comparison cards/table,
- eligibility explanation,
- recommendation explanation,
- source links,
- refresh/update information,
- chatbot interface,
- language selector,
- speech controls.

Current work has not yet reached the final frontend integration stage.

---

# 59. TESTING STRATEGY

Testing should include normal and edge cases.

Already tested:
- valid corporate profile,
- low income,
- amount above maximum,
- age below minimum,
- self-employed.

Future tests should include:
- amount exactly at minimum,
- amount exactly at maximum,
- amount one unit below minimum,
- amount one unit above maximum,
- age exactly at minimum,
- age exactly at maximum,
- age one below minimum,
- age one above maximum,
- tenure exactly at boundary,
- conflicting tenure,
- missing income,
- missing employment,
- missing credit score,
- lender with no public credit threshold,
- lender with no public income threshold,
- explicit employment restriction,
- unknown employment type,
- processing-fee boundary,
- multiple simultaneous failures.

---

# 60. EDGE CASE: BOUNDARIES

For numeric ranges, decide consistently whether the source wording implies inclusive boundaries.

For example:

```text
Age 21 to 60
```

normally means:
- 21 = potentially PASS
- 60 = potentially PASS

But the final implementation should preserve the source wording and use a consistent comparison convention.

Do not accidentally use `<` where `<=` is intended.

---

# 61. EDGE CASE: MISSING USER INPUT

If a criterion is required to evaluate a published rule but the user has not provided the value:

```text
do not treat missing input as FAIL
```

Instead:
- request it in interactive UI/chatbot when necessary,
- or represent the result as UNKNOWN/needs information.

---

# 62. EDGE CASE: MULTIPLE FAILURES

The engine should be able to return all relevant failure reasons, not only the first.

Example:

```text
FAIL:
- Age below minimum.
- Loan amount above maximum.
- Income below minimum.
```

This helps users understand what needs to change.

---

# 63. EDGE CASE: CONDITIONAL RESULTS

If:
- no known rule is violated,
- but one or more relevant criteria are UNKNOWN,

the overall status should be:

```text
CONDITIONAL
```

The UI/chatbot should explain exactly which criteria are unknown.

---

# 64. EDGE CASE: UNKNOWN VS INFO

Use:

```text
UNKNOWN
```

for missing/undisclosed decision criteria.

Use:

```text
INFO
```

for useful descriptive information that is not itself a pass/fail decision.

---

# 65. CURRENT COMMANDS

SBI normalizer:

```bash
python loan_data_normalizer.py
```

HDFC normalizer:

```bash
python hdfc_personal_normalizer.py
```

Eligibility engine:

```bash
python eligibility_engine_v2.py
```

These have been run successfully during development.

---

# 66. CURRENT WORKING STATE

At this point:

### Working
- SBI raw → normalized pipeline
- HDFC raw → normalized pipeline
- loan amount eligibility
- age eligibility
- income eligibility where source gives a threshold
- employment tri-state semantics
- self-employed HDFC explicit FAIL
- self-employed SBI UNKNOWN
- multiple failure reasons
- overall PASS/FAIL/CONDITIONAL/INFO concept

### Partially working
- tenure extraction
- interest-rate type mapping
- ranking

### Not yet completed
- final conflict-resolution strategy
- complete financial comparison
- production-grade recommendation
- frontend integration
- chatbot integration
- speech
- multilingual interface
- database production integration
- daily/on-demand scraping orchestration
- additional loan categories

---

# 67. CURRENT IMMEDIATE TASK

## Highest-priority unresolved task

**Resolve HDFC conflicting tenure ranges.**

Current data:

```text
3–72 months
12–60 months
```

The previous discussion concluded that this should be addressed before relying heavily on ranking.

The implementation should:
1. preserve both published ranges,
2. preserve source/provenance,
3. avoid silently choosing one,
4. avoid false PASS/FAIL,
5. produce a defensible status such as conditional/ambiguous when the source cannot establish which range applies.

After that:
1. improve SBI tenure extraction,
2. fix rate-type mapping,
3. improve financial comparison,
4. then improve ranking/recommendation.

---

# 68. WHEN ASKING FOR CODE

The user prefers step-by-step development.

If the user asks:
> "Give full code"

Then provide the **complete relevant file**, not only a tiny snippet, especially if the requested change affects an existing script.

When changing a working script:
- preserve existing working behavior,
- make the smallest necessary changes,
- do not rewrite unrelated modules,
- explain exactly what changed,
- provide the command to run,
- state expected output,
- then wait for the user's test result before moving to the next issue.

---

# 69. WHEN THE USER REPORTS AN ERROR

Do not immediately redesign the entire system.

Instead:
1. identify the exact error,
2. identify which file produced it,
3. inspect the current code/data,
4. determine whether the error is parsing, schema, logic, or display,
5. make the smallest fix,
6. rerun the relevant command,
7. compare expected vs actual output.

---

# 70. IMPORTANT NUMERIC CLARIFICATION

During testing:

```text
₹600,000 = ₹6 lakh
₹6,000,000 = ₹60 lakh
```

This distinction was explicitly corrected during testing.

---

# 71. ORIGINAL REPORT'S EMI CONCEPT

The report uses the standard EMI calculation:

```text
EMI = P × r × (1+r)^n / ((1+r)^n - 1)
```

where:
- `P` = principal
- `r` = monthly interest rate
- `n` = number of months.

For example, if annual percentage is supplied, the monthly rate is derived from the annual rate.

Do not confuse:
- percentage notation such as `10%`
with
- decimal monthly rate such as `0.008333...`.

---

# 72. DATA NORMALIZATION OBJECTIVE

The normalizer's job is NOT to decide whether a user is eligible.

It should primarily transform:

```text
messy source data
```

into:

```text
structured product data
```

while preserving:
- ambiguity,
- source wording,
- provenance,
- conditions.

The eligibility engine then evaluates the user against the normalized rules.

This separation is important.

---

# 73. RESPONSIBILITY SEPARATION

```text
SCRAPER
  |
  | collects source information
  v
RAW / PROCESSED DATA
  |
  | parses/normalizes
  v
NORMALIZER
  |
  | creates common schema
  v
NORMALIZED PRODUCT
  |
  | evaluates user
  v
ELIGIBILITY ENGINE
  |
  | financial calculations
  v
COMPARISON ENGINE
  |
  | explainable ranking
  v
RECOMMENDATION
  |
  +--> Search UI
  +--> Form UI
  +--> Chatbot
```

---

# 74. DO NOT CONFUSE NORMALIZATION WITH RECOMMENDATION

Example:

Source says:

```text
Interest rates starting from 10%
```

Normalizer should represent:

```text
starting_rate = 10
rate_type = starting_rate
```

Recommendation engine should understand:
- 10% is a published starting point,
- not necessarily the user's offered rate.

Similarly:

Source says:

```text
credit score according to internal policy
```

Normalizer should preserve that.

Eligibility engine should return UNKNOWN for numeric comparison unless a numeric rule exists.

---

# 75. FUTURE EXPLAINABILITY REQUIREMENT

Every recommendation should ideally be traceable to:

```text
User input
+
Published product criteria
+
Financial calculation assumptions
+
Source provenance
```

The system should be able to answer:

> "Why did this loan appear?"

and:

> "Why was this loan not eligible?"

---

# 76. FUTURE AUDITABILITY

Because lender information changes, the project should eventually support:
- retrieval timestamps,
- source history,
- normalized-data versioning,
- possibly product snapshots,
- parser status,
- stale-data warnings.

A user should be able to see when information was retrieved.

---

# 77. DATA FRESHNESS

Desired eventual behavior:
- daily update,
- manual/on-demand refresh.

A future production pipeline could conceptually be:

```text
Scheduled refresh
      ↓
Scrape
      ↓
Validate
      ↓
Normalize
      ↓
Compare with previous snapshot
      ↓
Store update/history
      ↓
Expose latest verified data
```

This has not yet been implemented.

---

# 78. SECURITY / SCRAPING SAFETY

The scraper should not attempt to bypass:
- CAPTCHA,
- login,
- authentication,
- anti-access controls.

If a source cannot be scraped reliably:
- record the source,
- consider a permitted alternative,
- preserve provenance,
- do not fabricate missing values.

---

# 79. FUTURE MACHINE LEARNING

The original report mentions ML/recommendation algorithms.

ML should be considered after the deterministic data/eligibility pipeline is stable.

Potential future ML uses:
- ranking personalization,
- user-product similarity,
- recommendation learning,
- conversational intent classification.

However:
- ML should not invent eligibility criteria,
- published eligibility rules should remain explicit,
- recommendation explanations should remain available.

---

# 80. FUTURE RECOMMENDATION FEATURES

Possible inputs:
- user profile,
- loan amount,
- tenure,
- estimated affordability,
- published rate,
- processing fee,
- eligibility certainty,
- lender/product preferences.

Potential output:

```text
Product A
- Published rate: X
- Estimated EMI: ₹Y
- Processing fee: ₹Z
- Eligibility: Conditional
- Reason: ...
- Source: ...
```

Do not call an estimated calculation an exact offer.

---

# 81. FINAL-YEAR PROJECT DEMONSTRATION VALUE

The implementation should eventually demonstrate a complete data-to-decision pipeline:

```text
Real-world bank data
        ↓
Web scraping
        ↓
Data cleaning
        ↓
Normalization
        ↓
Eligibility rule extraction
        ↓
User profile
        ↓
Eligibility evaluation
        ↓
EMI / cost calculation
        ↓
Comparison
        ↓
Explainable recommendation
        ↓
Web/mobile/chatbot interface
```

This is the main technical story of the project.

---

# 82. CURRENT STATUS SNAPSHOT

```text
PROJECT
Smart Financial Loan Comparison and Recommendation Platform

CATEGORY
Personal Loans

BANKS CURRENTLY IN NORMALIZED DATA
SBI
HDFC

RAW DATA
SBI available
HDFC available

NORMALIZATION
SBI: working
HDFC: working

ELIGIBILITY ENGINE
Working basic version

STATUS TYPES
PASS
FAIL
UNKNOWN
INFO

OVERALL STATUS
FAIL present -> NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA
otherwise UNKNOWN present -> CONDITIONAL
otherwise -> ELIGIBILITY_CRITERIA_MATCH

TESTS
Normal profile -> completed
Low income -> completed
High loan amount -> completed
Low age -> completed
Self-employed -> completed

SELF-EMPLOYED TEST
HDFC -> FAIL
SBI -> UNKNOWN / CONDITIONAL

CURRENT BLOCKER
HDFC tenure conflict:
3–72 months
12–60 months

KNOWN SECONDARY ISSUES
SBI tenure not extracted
Rate type display needs fixing
Ranking is currently basic
SBI employment text has some noise

NEXT DEVELOPMENT
1. Resolve HDFC tenure conflict
2. Improve SBI tenure extraction
3. Fix interest-rate type mapping
4. Build complete EMI/interest/fee comparison
5. Improve ranking/recommendation
6. Add more lenders
7. Integrate backend/API
8. Build UI
9. Add chatbot
10. Add multilingual + speech
11. Add update/refresh pipeline
12. Expand categories
```

---

# 83. PROJECT RULES FOR FUTURE CHATGPT

When continuing this project:

### Rule 1
Do not restart from zero.

### Rule 2
Do not replace working code unnecessarily.

### Rule 3
Treat actual current project files as authoritative when available.

### Rule 4
Do not invent lender criteria.

### Rule 5
Preserve ambiguous source values.

### Rule 6
Unknown is not failure.

### Rule 7
Explicit restriction can be failure.

### Rule 8
Do not claim guaranteed loan approval.

### Rule 9
Do not treat starting interest rates as guaranteed personalized offers.

### Rule 10
Do not silently resolve conflicting lender data.

### Rule 11
Keep scraping, normalization, eligibility, comparison, and UI responsibilities separate.

### Rule 12
Prefer one change + one test at a time.

### Rule 13
The user prefers concise, practical, iterative guidance rather than a giant plan unless they explicitly ask for a complete plan.

### Rule 14
When providing a modified existing Python file, provide the complete relevant file if the user asks for full code.

### Rule 15
After giving code, tell the user exactly which command to run and what output to look for.

---

# 84. QUICK CONTEXT PROMPT FOR A NEW CHAT

If a new chat needs a short instruction after uploading this document, use:

> Read `PROJECT_CONTINUITY_MASTER_DOCUMENT.md` completely before responding. This is the current state of my final-year project, "Smart Financial Loan Comparison and Recommendation Platform." Do not restart the project or give me a generic roadmap. Inspect the actual files I upload and continue from the documented state. We already have SBI and HDFC personal-loan raw/normalized data and a working eligibility engine with PASS/FAIL/UNKNOWN/INFO semantics. HDFC explicitly fails self-employed applicants, while SBI returns UNKNOWN for self-employed because no explicit rule is published. The immediate unresolved issue is HDFC's conflicting tenure ranges (3–72 months vs 12–60 months). Work one issue at a time and preserve working behavior.

---

# 85. END-OF-DOCUMENT PROJECT STATE

**Last established state:**

The data ingestion and eligibility foundation is working for two personal-loan products. The important conceptual distinction between explicit ineligibility and unavailable public information has been implemented and tested. The next technical step is to make tenure conflict handling reliable before building the full financial comparison and recommendation layer.



---

# IMPLEMENTATION UPDATE ? 16 NOVEMBER 2026

The earlier sections preserve historical context. The application now runs on Android through Expo Go SDK 55 with an Express API and a FastAPI adapter around the existing Python engine. Read RUN_MOBILE.md and EXPANSION_STATUS.md before continuing.

The current catalogue has 15 records: seven personal-loan banks and SBI/ICICI products for each of home, education, vehicle and gold. Canara personal-loan evidence is insufficient and it is not recommended. New category rules and pricing are partial; they must not be presented as complete underwriting. Existing personal-loan source records remain historical.

Forms and chatbot use category-specific fields from the Python API. Cross-category comparisons are rejected. Conditional Axis/ICICI/Kotak/Bank of Baroda rules are handled in loan_platform/category_engine.py; original legacy scripts and normalized files are preserved. Preferred credit-score language is not treated as a hard minimum.

Official category collection is implemented in loan_platform/collect_categories.py, with dated evidence, validation and failure preservation. New records live in data/catalogue/. The legacy refresh worker does not yet refresh every bank/category.

Validation: 28 Python tests, 10 backend tests, 3 mobile request-helper tests and TypeScript passed; Android bundle export and live category/chat API flows succeeded. All 15 records were imported into local MongoDB with snapshots. No APK was generated. The newly expanded screens still require phone validation. Remaining coverage is the other bank/category combinations and missing or conditional pricing, collateral, course and employment rules.


---

# LATER PERSONAL-LOAN COVERAGE UPDATE ? 16 NOVEMBER 2026

Personal loans now have 30 records representing 29 banks, with partial published-criteria screening for 28. The coverage registry follows the RBI public/private bank directory (12 public + 21 private banks). Dhanlaxmi is information-only. Bank of India, Karnataka Bank, YES BANK and DCB remain pending source verification; no products were fabricated for them. Canara Ready Cash is available separately from the original insufficient Canara extraction. Other categories retain two SBI/ICICI records each: 38 catalogue records overall.

Read PERSONAL_BANK_COVERAGE.md for the current bank matrix, product-specific scope and unresolved conditions. New personal records use reviewed source-backed rules in data/catalogue and loan_platform/personal_rules.py, separate from the preserved legacy source records/CLI engine. Collection supports official HTML/PDF evidence, hashes, dated snapshots, failure preservation and limited normal browser rendering without disabling TLS or solving CAPTCHA. An earlier successful Federal snapshot was retained when a later request returned a bot challenge.

The phone UI now has searchable lender selection, a bank-coverage panel and paginated product/result lists. Partial rules, account/offer conditions and uncertain tenure remain explicit. Default recommendations exclude information-only/insufficient records. All 38 records were imported into local MongoDB with snapshots preserved.

Verification: 41 Python, 11 backend and 3 mobile request-helper tests passed; TypeScript passed; live health/catalogue and 28-product comparison requests succeeded. No APK was generated. Continue with phone validation and remaining source/rule gaps, not an assumption that all 33 banks or all their products are complete.


## 17 November 2026: multi-bank category expansion

Added 14 evidence-checked category-v1 records, preserving the original personal engine and all existing products. Total 52: personal 30, home 6 (6 banks), education 6 (6 banks), vehicle 4 (4 banks), gold 6 (5 banks). PNB retail EMI/bullet separated; no immediate EMI for deferred/bullet/unspecified schedules. Python/Express allow minor student ages and a co-applicant answer; actual age rules remain product-specific. Product details/results show repayment method and results show product names to distinguish variants. All 63 automated tests, TypeScript and Android JS export passed; no APK. Sources, refresh commands and remaining gaps: MULTI_CATEGORY_COVERAGE.md.


## 17 November 2026: second non-personal expansion

Added 16 records from Canara, Indian Bank and Union Bank; 68 total records (personal 30 unchanged, home 9, education 9, vehicle 12, gold 8). Union Home is information-only, excluded from screening/recommendations. New/used/two-wheeler and EMI/bullet variants remain separate. Category A overseas education rules are scoped to Category A only. Added the optional vehicle credit-score question to shared form/chat fields. 53 Python, 12 backend and 3 mobile tests plus TypeScript passed. All four category recommendation endpoints passed live LAN checks; MongoDB imported the additions and Expo remains running. No APK. See MULTI_CATEGORY_COVERAGE.md for sources and remaining gaps.


## 17 November 2026: parameter completeness repair

Previous expansion left most pricing fields uncollected. Added evidence-checked pricing/fee enrichment (category_pricing.py), supplementary official rate/fee schedules and provenance. Numeric rates now present in 16 of 38 non-personal records; fee evidence in 15. Remaining gaps are explicitly documented in PARAMETER_DATA_AUDIT.md; do not claim all fields complete or equate uncollected with unpublished. New LoanTerms mobile component replaces raw null objects in listings/details/results, shows pricing conditions and conflicts; detail criteria show lender evidence rather than raw rule objects. Added published_product to evaluation responses; fixed_amount fees now enter fee scenarios. Personal data unchanged. 73 tests and TypeScript pass. No APK generated.


## 17 November 2026: user-priority ranking

Added loan_platform/ranking.py, priority validation in FastAPI/Express, and a multilingual mobile priority selector. Supports compatibility, published interest, estimated EMI and fee scenario sorting. Unknown metrics sort last within eligibility groups; incompatible products are not promoted by cheap pricing. Processing-time and approval-probability priorities explicitly fall back to compatibility while data/model are unavailable. Probability remains null. User authorized a public experimental dataset; HMDA documentation was researched, but no data download or model training has occurred. See LOAN_RANKING.md. APIs restarted and live ranking/fallback requests pass. No APK.


## 17 November 2026: hide technical metadata in mobile UI

Replaced raw source-object rendering in product details and results with an allowlisted Sources component: official source link, domain and valid retrieval date only. Removed raw overall eligibility enum, PASS/FAIL/UNKNOWN tokens beside criterion headings, raw validation object, local-development banners in normal flows, and framework names in Settings. Human eligibility explanations, loan conditions, uncertainty, source links and financial disclaimer remain visible. Generic Published rendering filters technical page/title/status/hash/file-path fields and null object values. Backend records and provenance remain unchanged. Mobile TypeScript passes. No APK.


## 17 November 2026: concise eligible results and tap-through matching

Results now show only published-eligibility matches in the primary list, with lender/product and estimated EMI, interest and repayment. Ineligible/insufficient products are hidden; conditional products are hidden behind a separate explicit button, never labelled eligible. Tapping a card opens a dismissible detail modal with submitted profile values, each bank rule/engine explanation, match state, terms, pricing assumptions and official sources. Keeps selected ranking order and product variants distinct. Profiles passed from form/chat stay in memory and are not placed in route URLs or persisted. Missing cost estimates remain explicitly unavailable. Six mobile tests and TypeScript passed; Android JS export passed. No APK.


## 17 November 2026: fix always-zero matches

The strict confirmed-only mobile filter hid every CONDITIONAL result. Reproduced live with sample profile: personal 0 confirmed/28 conditional, home 0/8, education 0/8 with 1 fail, vehicle 0/6 with 6 fails, gold 0/8. Unresolved lender data and category conditions intentionally retain CONDITIONAL status. Changed primary list to Potential loan matches: published matches and conditional candidates without any FAIL criterion; ineligible and insufficient products stay excluded. Every card explicitly labels conditional/confirmation-needed status. No backend criteria or approval semantics were relaxed. Tap-through details and compact costs remain. Regression test covers an all-conditional response.


## 17 November 2026: category dropdown and multilingual voice chat

Added LoanCategoryPicker to Eligibility/Recommendations and Chat. Compare retains category isolation. Form category-field requests discard stale responses. Chat now has in-screen English/Kannada/Hindi selectors, localized conversational prompts, buttons plus typed/voice-dictated answers for numeric/boolean/choice fields, optional question auto-readout and result summary playback. chatAnswers.ts parses common local number words/digits and explicit multilingual choices; it rejects ambiguous values. Voice.tsx selects installed language voices, handles playback errors, stops speech on language/text changes, and guards native recognition from Expo Go. In-app STT remains development-build-only; Expo Go guidance uses keyboard dictation. Existing recognition plugin and permissions retained. No APK generated. 12 mobile tests and TypeScript pass; API language-code checks succeed. Device microphone/language-pack tests remain pending. RUN_MOBILE.md contains usage and limits.


## 17 November 2026: Android system navigation overlap

Fixed tab bar sizing to use actual safe-area bottom inset instead of fixed height 66/padding 10. Tab content height is 60 plus max(bottom inset,10), with compact labels and keyboard-aware tab hiding. Root native Stack requests navigationBarHidden=true using the installed native-stack/screens option; no extra dependency or APK required for the JS change. Scrollable Pages also add safe-area bottom and side padding so actions stay reachable when system bars are shown (including modals). Android may reveal system controls on gestures or keyboard/window changes; safe-area spacing remains the fallback. TypeScript passed; physical phone behavior still requires user reload/verification. No APK generated.


## 17 November 2026: real public-data approval research model implemented

Downloaded maintainer-hosted loanapp.RData (1,989 observations), verified action/approve labels and source hash. HMDA API returned 403; no bypass. Trained 6-feature logistic regression with separate sigmoid calibration, grouped train/calibration/test split (1189/396/396), 1,981 retained rows. Saved transparent JSON artifact and actual held-out evaluation. ROC-AUC .690, Brier .1020 vs baseline .1104, balanced accuracy 56.6%; denial detection only 7/50 at .5. Do not advertise 88.4% accuracy without the 87.4% majority baseline. Research only, historical US mortgages, no Indian lender applicability or fairness/external validation. Separate en/hi/kn screen and validated APIs provide probability and association factors; out-of-range inputs abstain. Home and approval-priority UI link to it. Indian ranking retains explicit compatibility fallback; no false lender probabilities. Runtime uses JSON math, not pickle or sklearn dependency. All 97 tests, TypeScript and Android JS export pass; APIs restarted and live research prediction verified on LAN. No APK. See APPROVAL_MODEL.md for reproducibility and scope.


## 17 November 2026: both user-downloaded datasets integrated

Located loan_data.csv (45k) and Loan_Approval_US_CA_DATASET.csv (50k) under data/raw/user_datasets; preserved originals and saved author metadata. Trained separate JSON logistic+sigmoid models: Taweilo uses 44,993 rows after excluding 7 impossible source rows, ROC-AUC .934 / Brier .0851; US/CA uses 50k, ROC-AUC .952 / Brier .0873. Approximately 60/20/20 grouped splits, no identical-profile overlap; ten actual scikit-learn verification predictions retained per model. Both synthetic, not bank-specific, no INR conversion or invented loan categories/tenure. Gender/age/education/IDs/offered rates excluded from features; ratios recomputed. Added en/hi/kn approval-lab page, model contract endpoints and scope acknowledgement. Home/approval-priority link now opens this selector; historical mortgage model still accessible. Unknown/OOD inputs rejected/abstained. Indian probability sort remains compatibility fallback because synthetic models lack applicable lender outcomes. All106 tests, TypeScript and AndroidJS export pass; APIs restarted, both LAN predictions and existing health checked. No APK. See SYNTHETIC_APPROVAL_MODELS.md.


## 17 November 2026: customer-care style assistant

Rebuilt Loan Assistant as an automated support chat: left/right bubbles, persistent composer, real network typing indicator, service chips and field-specific quick replies, collapsed Options for languages/category/auto-readout/restart, and toggleable Voice controls. Added localized supportChat.ts intent/FAQ copy for greetings, help, documents, approval, EMI routing and five loan-category requests. Financial answers still use the shared /chat profile contract and deterministic Python engine; no separate eligibility rules or fake live agent. Finished results open from a conversation bubble in a dismissible modal, retaining the compact matches and detail view. Messages localize from canonical fields/values, stay in memory, and stale API responses are discarded. Retry retains failed request data. Sixteen mobile tests and TypeScript pass; no APK. RUN_MOBILE.md documents supported phrases and limits.

## 2026-11-17 — Loan-specific chat document checklists

Removed the How can you help shortcut. Added source-validated multilingual document checklists via Python GET /documents, Express GET /api/documents and a lender-selectable chat reply. Selected category or an explicitly named category drives lookup; optional product filtering never substitutes another bank. Nine reviewed records, 53 entries, all five categories; source hashes, evidence snippets, conditions and source links retained separately from catalogue/eligibility. HDFC digital no-doc versus salary-slip context and SBI KYC exceptions preserved. Collector validates source evidence and preserves old records on failure. Tests: Python83/backend18/mobile17; typecheck and Android JS export passed. No APK. RUN_MOBILE.md documents coverage and refresh command.


## 2026-11-17 ? Expanded chatbot document coverage

Removed the ?Will I get approved?? quick action. Required documents now has 20 official-source checklists (117 entries) across seven banks: personal4, home4, education5, vehicle4, gold3. See DOCUMENT_CHECKLISTS.md for coverage, evidence and conditional requirements. Source-backed records remain separate from deterministic eligibility and MongoDB catalogue data. Typed approval questions still receive the existing non-guarantee support response. Validation: Python document/service22, mobile chat/parser10, TypeScript passed. No APK.

## 2026-11-17 - Complete catalogue document selection and audit

All68 catalogue products now appear in Required documents with a searchable exact-product selector.50 reviewed checklists/277 entries provide source-backed excerpts for56 products;12 remain NOT_VERIFIED with bank-source links. Coverage personal21/30,home8/9,education9/9,vehicle11/12,gold7/8. No cross-product or cross-category inheritance. See DOCUMENT_CHECKLISTS.md and data/refresh_reports/document_coverage.json. Document API derives product options from current catalogue. Added section-scoped source matching and reviewed raw evidence for additional products. Three historical source hash mismatches required fresh official retrievals; financial data and eligibility untouched. Translations/conditional notes updated. Tests Python26/backend18/mobile17,TypeScript and Android JS export passed. NoAPK.

## 2026-11-17 - Monthly refresh program and first actual run

See MONTHLY_REFRESH.md for architecture, commands and scheduler activation. New Python monthly_refresh module covers all68 product sources plus pricing and document dependencies, deduplicated to100 URLs. Staged fetch and original reviewed builders/normalizers; atomic per-record validation/preservation, source provenance, snapshot history,30-day due state and OS locking. Tests include cadence/catch-up, partial/error reports, loss/conflict rejection, history, locks and manifest coverage. Full98 Python tests passed after actual run. First run95 source successes/5 failures,63 product updates/5 preserved,48 document updates/2 preserved. All68 remain live. Nextdue17December2026. Windows task installation success did not persist between independent agent checks; normal user-terminal installation is required and --status reports actual task presence. Scripts and XML are prepared. NoAPK; deterministic eligibility semantics preserved.

## 2026-11-17 - Home grid and deferred bank details

Updated mobile/app/(tabs)/index.tsx to a compact Home dashboard with six tool tiles at the top, live aggregate highlights and category-name cards. Bank counts/names for a category appear on mobile/app/(tabs)/loans.tsx after category navigation, not on Home. Existing feature routes retained, including a clearly experimental approval-lab tile. Removed the old personal-bank target/pending directory panel from Loans for simplicity. Current highlights29 unique banks/5 types/68 products are API-derived. Typecheck and Android JS export passed; Expo serving. NoAPK.


## 2026-11-17 - INR approval probability and loan search suggestions

Single45k model page renamed Loan approval probability; Home/eligibility actions say Check approval probability. US/Canada selector, old mortgage link, acknowledgement and metric panels removed. A short experimental/synthetic label remains. Newly trained ratio-only monetary model accepts monthly income/loan amount in INR without inventing source currency or exchange rates. Original datasets/artifacts/endpoints preserved. See INR_APPROVAL_PROBABILITY.md for actual evaluation and limitations. Loan search now suggests matching products immediately and calls shared recommendations when a profile has amount/tenure; otherwise a personalize action collects details. Filters are collapsible.31 Python/19 backend/17 mobile tests,TypeScript and Android JS export passed. NoAPK.


## 2026-11-17 - Corrected approval model direction and score bounds

Previous INR model learned inverse credit/income effects and rejected scores above784(training bound). Retrained constrained logistic+nonnegative calibration as taweilo-ratio-inr-monotone-v2. Higher credit/income can no longer reduce estimates. IMPORTANT: constrained fit sets both effects to zero, so improvements can leave the percentage unchanged; this limitation is visible in results. Public score input300-900 is accepted; values outside learned418-784 use explicitly disclosed edge mapping. No fabricated uplift or claimed Indian-bank calibration. Source/bank eligibility unchanged. See INR_APPROVAL_PROBABILITY.md for method, lower synthetic holdout metrics and limitations.36 Python/19 backend tests,TypeScript/Android JS export passed; live API checked. NoAPK.


## 2026-11-17 - Profile-free comparison and removal of synthetic housing bias

Compare now selects2-6 products and displays published terms side by side, without user data or eligibility evaluation. POST /api/compare-products and matching Python route validate exact same-category IDs and preserve order; no personal profile accepted. Information-only products may be selected on Loans. Old eligibility comparison deep link redirects to /compare. See PRODUCT_COMPARISON.md. INR probability model retrained as monotone-v3 excluding housing entirely; form no longer asks rent/own, legacy housing inputs explicitly ignored. Real bank rules untouched. See INR_APPROVAL_PROBABILITY.md for actual lower evaluation metrics and limitations.41 Python/20 backend/17 mobile tests,TypeScript/Android JS export passed. NoAPK.


## 2026-11-17 - Experience monotonicity audit

Reproduced negative employment-experience effect in v3(-0.1909). Retrained v4 with explicit nonnegative work-experience and credit-history coefficients; existing credit, income-ratio and default constraints retained. Both experience effects fit to zero, so increases may leave the estimate flat but cannot lower it. Result UI lists actual zero-effect fields. Runtime checks all5 directional constraints.44 Python tests,TypeScript/Android JS export passed. Python API reloaded and live sweeps verified. See INR_APPROVAL_PROBABILITY.md. NoAPK.

## 2026-11-17 - College-demo cloud APK prep

Same-Wi-Fi backend selected; Expo Free cloud build selected after price check(15Android builds/month). Added demo-only cleartext plugin config, EAS college-demo profile, editable persisted API endpoint with test-before-save, Start-Demo.ps1 and Build-DemoApk.ps1. Dependencies compatible with SDK55;25 mobile tests,typecheck,Android JS export,Expo check and manifest introspection passed. Backend remains laptop; native voice config retained. First APK needs secure Expo sign-in/project link and build submission. No APK generated yet. See COLLEGE_DEMO_APK.md; do not claim build completed or upgrade account.


## College-demo cloud build submitted

Expo device sign-in completed as clgid2k27. Created/linked @clgid2k27/smart-financial-loans, projectId4adeec47-cf0e-4312-b164-d550d271b606, written to mobile/app.json. Initial DNS failure was retried successfully using IPv4 preference. Generated remote Android keystore and uploaded134KB mobile-only archive. Submitted internal college-demo APK build a6edc575-bcbb-4d3c-9f05-3670de5ad4a1; currentlyIN_QUEUE on Expo. No paid upgrade, APK success or on-device test claimed. Build URL https://expo.dev/accounts/clgid2k27/projects/smart-financial-loans/builds/a6edc575-bcbb-4d3c-9f05-3670de5ad4a1 . Metadata saved to artifacts/college-demo-build.json. Continue monitoring this build before submitting another.
