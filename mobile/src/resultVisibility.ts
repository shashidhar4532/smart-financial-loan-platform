export function visibleResults(rows:any[]){
 const safe=rows.filter(row=>!(row.checks||[]).some((check:any)=>check.status==='FAIL'));
 return {
  candidates:safe.filter(row=>row.evaluation_available!==false&&['ELIGIBILITY_CRITERIA_MATCH','CONDITIONAL'].includes(row.overall_status)),
  eligible:safe.filter(row=>row.evaluation_available!==false&&row.overall_status==='ELIGIBILITY_CRITERIA_MATCH'),
  conditional:safe.filter(row=>row.evaluation_available!==false&&row.overall_status==='CONDITIONAL')
 };
}
