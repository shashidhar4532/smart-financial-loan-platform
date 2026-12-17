"""Coverage scope: RBI public/private-sector directory, checked 16 November 2026.

Directory membership is not proof that a bank offers an unsecured personal loan.
"""
RBI_SOURCE = 'https://www.rbi.org.in/scripts/banklinks.aspx'
PUBLIC = ['Bank of Baroda','Bank of India','Bank of Maharashtra','Canara Bank','Central Bank of India',
          'Indian Bank','Indian Overseas Bank','Punjab & Sind Bank','Punjab National Bank','State Bank of India',
          'UCO Bank','Union Bank of India']
PRIVATE = ['Axis Bank','Bandhan Bank','CSB Bank','City Union Bank','DCB Bank','Dhanlaxmi Bank','Federal Bank',
           'HDFC Bank','ICICI Bank','IndusInd Bank','IDFC FIRST Bank','Jammu & Kashmir Bank','Karnataka Bank',
           'Karur Vysya Bank','Kotak Mahindra Bank','Nainital Bank','RBL Bank','South Indian Bank',
           'Tamilnad Mercantile Bank','YES Bank','IDBI Bank']
PENDING_NOTES = {
    'Bank of India':'Official product terms could not be retrieved; verify directly with the lender.',
    'Karnataka Bank':'Personal-loan product terms are not yet verified in this catalogue.',
    'YES Bank':'Personal-loan product terms are not yet verified in this catalogue.',
    'DCB Bank':'A standard unsecured personal-loan product has not yet been verified. This does not mean the bank never offers one.',
}


def bank_directory(products, attempts=None):
    attempts = attempts or []
    result = []
    for sector, banks in [('public', PUBLIC), ('private', PRIVATE)]:
        for bank in banks:
            records = [p for p in products if p['category']=='personal' and p['lender']==bank]
            usable = [p for p in records if p['evaluation_available']]
            jobs = [a for a in attempts if a.get('lender')==bank]
            result.append(dict(lender=bank, sector=sector, product_count=len(records),
                               evaluation_count=len(usable), status='published_product_available' if usable else
                               'insufficient_evidence' if records else 'collection_failed' if jobs else 'not_verified',
                               issue=None if usable else PENDING_NOTES.get(bank,'Published eligibility evidence is insufficient.' if records else 'A suitable product source is not yet verified.'),
                               collection_attempted=bool(jobs), directory_source=RBI_SOURCE))
    return result
