const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const ts=require('typescript');
const source=fs.readFileSync(path.join(__dirname,'../src/resultVisibility.ts'),'utf8');
const context={exports:{}};
vm.runInNewContext(ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,context);
const visible=context.exports.visibleResults;
const row=(id,status,checks=[],evaluation_available=true)=>({product_id:id,overall_status:status,checks,evaluation_available});
test('confirmed and conditional candidates remain distinct and are both visible',()=>{
 const result=visible([row('match','ELIGIBILITY_CRITERIA_MATCH'),row('pending','CONDITIONAL'),row('failed','NOT_ELIGIBLE_BASED_ON_PUBLISHED_CRITERIA'),row('insufficient','INSUFFICIENT_SOURCE_EVIDENCE')]);
 assert.deepEqual(Array.from(result.eligible,r=>r.product_id),['match']);
 assert.deepEqual(Array.from(result.conditional,r=>r.product_id),['pending']);
 assert.deepEqual(Array.from(result.candidates,r=>r.product_id),['match','pending']);
});
test('failed criterion and unavailable evaluation cannot appear as eligible',()=>{
 const result=visible([row('bad','ELIGIBILITY_CRITERIA_MATCH',[{status:'FAIL'}]),row('disabled','ELIGIBILITY_CRITERIA_MATCH',[],false),row('badPending','CONDITIONAL',[{status:'FAIL'}])]);
 assert.equal(result.eligible.length,0);assert.equal(result.conditional.length,0);
 assert.equal(result.candidates.length,0);
});
test('INFO does not reject a match and existing ranking order is preserved',()=>{
 const result=visible([row('b','ELIGIBILITY_CRITERIA_MATCH',[{status:'INFO'}]),row('a','ELIGIBILITY_CRITERIA_MATCH')]);
 assert.deepEqual(Array.from(result.eligible,r=>r.product_id),['b','a']);
});
test('all-conditional API response still produces visible potential matches',()=>{
 const result=visible([row('personal','CONDITIONAL',[{status:'PASS'},{status:'UNKNOWN'}]),row('home','CONDITIONAL',[{status:'UNKNOWN'}])]);
 assert.equal(result.eligible.length,0);
 assert.deepEqual(Array.from(result.candidates,r=>r.product_id),['personal','home']);
 assert.equal(result.candidates[0].overall_status,'CONDITIONAL');
});
