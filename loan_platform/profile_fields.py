"""One field contract shared by forms and guided chat."""
BASE = [dict(name='loan_amount', type='number', required=True), dict(name='loan_tenure_months', type='number', required=True)]
PERSONAL = [dict(name='employment_type', type='choice', options=['corporate','government','salaried','self_employed']),
            dict(name='age', type='number'), dict(name='monthly_income', type='number'),
            dict(name='total_work_experience_months', type='number'),
            dict(name='current_employer_experience_months', type='number', employment_types=['corporate','government','salaried']),
            dict(name='business_experience_months', type='number', employment_types=['self_employed']),
            dict(name='axis_customer', type='boolean'), dict(name='kotak_salary_account', type='boolean'),
            dict(name='resident_indian', type='boolean'),
            dict(name='credit_score', type='number', optional=True)]
EXTRA = {'age': dict(name='age', type='number'), 'resident_indian': dict(name='resident_indian', type='boolean'),
         'employment_type': dict(name='employment_type', type='choice', options=['corporate','government','salaried','self_employed']),
         'indian_national': dict(name='indian_national', type='boolean'), 'admission_secured': dict(name='admission_secured', type='boolean'),
         'steady_income': dict(name='steady_income', type='boolean'),
         'co_borrower_available': dict(name='co_borrower_available', type='boolean'),
         'credit_score': dict(name='credit_score', type='number', optional=True),
         'vehicle_type': dict(name='vehicle_type', type='choice', options=['new_car','used_car','two_wheeler'])}


def fields_for(category, records):
    if category == 'personal':
        return BASE + PERSONAL
    names = {rule['field'] for p in records if p['category'] == category for rule in p['raw'].get('rules', [])}
    return BASE + [definition for name, definition in EXTRA.items() if name in names]
