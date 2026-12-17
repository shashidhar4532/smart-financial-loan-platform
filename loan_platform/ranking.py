"""User-selected, explainable ranking. Unknown values are never treated as zero."""
import math

PRIORITIES=('compatibility','interest_rate','monthly_emi','processing_fee','processing_time','approval_probability')


def number(value):
    return value if isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>=0 else None


def rank_results(results,priority='compatibility'):
    if priority not in PRIORITIES:raise ValueError('Unknown ranking priority')
    def metric(result):
        if priority=='interest_rate':
            terms=result.get('terms',{}).get('interest_rate',{})
            return number(terms.get('starting_rate') if terms.get('starting_rate') is not None else terms.get('min'))
        if priority=='monthly_emi':return number((result.get('cost') or {}).get('monthly_emi'))
        if priority=='processing_fee':return number(result.get('processing_fee',{}).get('published_fee_cap_scenario'))
        # No lender-specific, validated model or comparable disbursement-time
        # dataset is currently available. Never use advertising or synthetic scores.
        return None
    fallback=priority!='compatibility' and not any(metric(r) is not None for r in results)
    reason=('No validated approval-probability model applies to these Indian loan products.' if priority=='approval_probability' else
            'Comparable verified processing-time data is not available.' if priority=='processing_time' else
            'The requested metric is unknown for these products.') if fallback else None
    def bucket(r):
        return {'ELIGIBILITY_CRITERIA_MATCH':0,'CONDITIONAL':1,'NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA':2,'INSUFFICIENT_SOURCE_EVIDENCE':3}.get(r['overall_status'],3)
    def key(r):
        value=metric(r)
        if priority=='compatibility' or fallback:
            return (bucket(r),r['unknown_count'],number((r.get('cost') or {}).get('total_repayment')) or math.inf,r['product_id'])
        return (bucket(r),value is None,value if value is not None else math.inf,r['unknown_count'],r['product_id'])
    results.sort(key=key)
    descriptions={
      'compatibility':'Published-criteria compatibility, fewer unresolved criteria, then estimated repayment excluding fees.',
      'interest_rate':'Lowest published starting/minimum rate first; this is not a personalized rate.',
      'monthly_emi':'Lowest estimated EMI first, using the same requested amount and tenure; charges are excluded.',
      'processing_fee':'Lowest published processing-fee scenario first; waivers, GST and additional charges may differ.',
    }
    for index,r in enumerate(results,1):
        value=metric(r)
        r.update(rank=index,ranking_priority=priority,effective_ranking_priority='compatibility' if fallback else priority,
                 ranking_value=value,ranking_metric_available=value is not None,ranking_fallback_reason=reason,
                 approval_probability=None,approval_probability_status='no_applicable_validated_model')
        r['ranking_explanation']=('Published eligibility groups are kept separate; incompatible products are not promoted by a cheap rate. '+
            descriptions['compatibility' if fallback else priority]+(' '+reason+' Showing compatibility order instead.' if fallback else '')+
            (' Missing values are placed after known values within each eligibility group.' if priority!='compatibility' and not fallback else ''))
    return results
