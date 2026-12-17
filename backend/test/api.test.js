import {test} from 'node:test';
import assert from 'node:assert/strict';
import request from 'supertest';
import {createApp} from '../src/app.js';
const profile={loan_amount:500000,loan_tenure_months:60};
const calls=[];
const app=createApp(async(path,body)=>{calls.push({path,body});if(path.startsWith('/profile-fields'))return [{name:'loan_amount',type:'number',required:true},{name:'loan_tenure_months',type:'number',required:true}];if(path==='/lenders')return {total_banks:33,represented_banks:29,evaluable_banks:28,banks:[]};if(path==='/categories')return [{id:'personal',available:true,product_count:7}];if(path==='/products')return [{id:'sbi',category:'personal',lender:'SBI',product_name:'Personal',terms:{loan_amount:{min:100000,max:5000000},interest_rate:{starting_rate:10},tenure:{}}}];if(path==='/evaluate')return [{overall_status:'CONDITIONAL'}];return {monthly_emi:1000};});
test('retrieves real service catalogue shape and details',async()=>{assert.equal((await request(app).get('/api/products')).body.data.length,1);assert.equal((await request(app).get('/api/products/sbi')).status,200);assert.equal((await request(app).get('/api/products/unknown')).status,404);});
test('rejects invalid EMI inputs',async()=>{for(const body of [{principal:-1,annual_rate:10,months:12},{principal:1,annual_rate:10,months:1.5},{principal:1,annual_rate:10,months:12,secret:1}])assert.equal((await request(app).post('/api/emi').send(body)).status,400);});
test('rejects invalid financial profiles and filters',async()=>{assert.equal((await request(app).post('/api/eligibility').send({profile:{...profile,age:-1}})).status,400);assert.equal((await request(app).get('/api/products?amount=NaN')).status,400);});
test('eligibility comparison and recommendation share deterministic service',async()=>{for(const endpoint of ['eligibility','compare','recommendations']){const r=await request(app).post('/api/'+endpoint).send({profile});assert.equal(r.status,200);assert.equal(r.body.data[0].overall_status,'CONDITIONAL');}assert.equal(calls.at(-1).path,'/evaluate');});
test('EMI delegates to Python',async()=>{assert.equal((await request(app).post('/api/emi').send({principal:12000,annual_rate:0,months:12})).body.data.monthly_emi,1000);});
test('chat collects structured fields and rejects invalid data',async()=>{const r=await request(app).post('/api/chat').send({profile:{},language:'kn'});assert.equal(r.body.data.next_field,'loan_amount');assert.equal((await request(app).post('/api/chat').send({profile:{loan_amount:-1}})).status,400);});
test('service failure gives safe error',async()=>{const failed=createApp(async()=>{throw new Error('private error detail');});const r=await request(failed).get('/api/products');assert.equal(r.status,502);assert.equal(r.body.error,'Financial service unavailable');});
test('unknown endpoint and malformed JSON',async()=>{assert.equal((await request(app).get('/api/no')).status,404);assert.equal((await request(app).post('/api/emi').set('Content-Type','application/json').send('{')).status,400);});
test('categories and profile fields come from Python',async()=>{assert.equal((await request(app).get('/api/categories')).body.data[0].product_count,7);assert.equal((await request(app).get('/api/profile-fields?category=education')).status,200);assert.equal(calls.at(-1).path,'/profile-fields?category=education');assert.equal((await request(app).get('/api/products?category=invalid')).status,400);});
test('category and category-specific profile fields reach the shared evaluator',async()=>{const r=await request(app).post('/api/eligibility').send({profile:{...profile,admission_secured:true},category:'education'});assert.equal(r.status,200);assert.equal(calls.at(-1).body.category,'education');assert.equal(calls.at(-1).body.profile.admission_secured,true);});

test('lender coverage is provided by Python, not fabricated in Express',async()=>{const r=await request(app).get('/api/lenders');assert.equal(r.status,200);assert.equal(r.body.data.total_banks,33);assert.equal(r.body.data.evaluable_banks,28);assert.equal(calls.at(-1).path,'/lenders');});

test('education accepts minor applicants and forwards co-applicant answers',async()=>{const r=await request(app).post('/api/eligibility').send({category:'education',profile:{...profile,age:16,co_borrower_available:true}});assert.equal(r.status,200);assert.equal(calls.at(-1).body.profile.age,16);assert.equal(calls.at(-1).body.profile.co_borrower_available,true);});

test('ranking priority is validated and forwarded',async()=>{const r=await request(app).post('/api/recommendations').send({profile,priority:'interest_rate'});assert.equal(r.status,200);assert.equal(calls.at(-1).body.priority,'interest_rate');assert.equal((await request(app).post('/api/recommendations').send({profile,priority:'fake'})).status,400);});

test('research prediction validates domain and delegates to Python',async()=>{const application={market:'US_historical_Boston',category:'home',currency:'USD',acknowledge_research_scope:true,loan_amount:89000,annual_income:72000,property_price:118000,term_months:360,self_employed:false,bankruptcy_record:false,credit_history_clean:true};assert.equal((await request(app).post('/api/approval-research/predict').send(application)).status,200);assert.equal(calls.at(-1).path,'/approval-research/predict');for(const change of [{currency:'INR'},{market:'India'},{category:'personal'},{acknowledge_research_scope:false},{annual_income:0},{lender:'SBI'}])assert.equal((await request(app).post('/api/approval-research/predict').send({...application,...change})).status,400);});
test('research model information comes from Python',async()=>{assert.equal((await request(app).get('/api/approval-research/model')).status,200);assert.equal(calls.at(-1).path,'/approval-research/model');});

test('synthetic model registry is delegated to Python',async()=>{assert.equal((await request(app).get('/api/approval-lab/models')).status,200);assert.equal(calls.at(-1).path,'/approval-lab/models');});
test('synthetic prediction requires explicit acknowledgement and valid dataset',async()=>{const body={dataset_id:'taweilo',currency:'dataset_units',acknowledge_synthetic:true,values:{annual_income:50000,loan_amount:10000}};assert.equal((await request(app).post('/api/approval-lab/predict').send(body)).status,200);assert.equal(calls.at(-1).path,'/approval-lab/predict');for(const change of [{currency:'INR'},{acknowledge_synthetic:false},{dataset_id:'unknown'},{lender:'SBI'}])assert.equal((await request(app).post('/api/approval-lab/predict').send({...body,...change})).status,400);});

test('document checklists use validated category and optional product selection',async()=>{assert.equal((await request(app).get('/api/documents?category=education')).status,200);assert.equal(calls.at(-1).path,'/documents?category=education');assert.equal((await request(app).get('/api/documents?category=vehicle&product_id=indian_vehicle_new_car')).status,200);assert.equal(calls.at(-1).path,'/documents?category=vehicle&product_id=indian_vehicle_new_car');assert.equal((await request(app).get('/api/documents?category=unknown')).status,400);assert.equal((await request(app).get('/api/documents')).status,400);});

test('single 45k approval endpoint accepts INR and validates its complete profile',async()=>{
 const body={currency:'INR',values:{monthly_income:50000,loan_amount:200000,credit_score:700,employment_years:5,credit_history_years:8,previous_defaults:false,loan_purpose:'PERSONAL',home_ownership:'RENT'}};
 assert.equal((await request(app).get('/api/approval-probability/model')).status,200);assert.equal(calls.at(-1).path,'/approval-probability/model');
 assert.equal((await request(app).post('/api/approval-probability/predict').send(body)).status,200);assert.equal(calls.at(-1).path,'/approval-probability/predict');
 for(const bad of [{...body,currency:'USD'},{...body,dataset_id:'us_ca'},{...body,values:{...body.values,monthly_income:0}},{...body,values:{...body.values,previous_defaults:'No'}}])assert.equal((await request(app).post('/api/approval-probability/predict').send(bad)).status,400);
 for(const score of [751,800,850,900])assert.equal((await request(app).post('/api/approval-probability/predict').send({...body,values:{...body.values,credit_score:score}})).status,200);
 for(const score of [299,901,750.5])assert.equal((await request(app).post('/api/approval-probability/predict').send({...body,values:{...body.values,credit_score:score}})).status,400);
});

test('published comparison accepts only selected products and never evaluates a profile',async()=>{
 const paths=[];const products=[{id:'a',category:'personal',lender:'A',terms:{},evaluation_available:false},{id:'b',category:'personal',lender:'B',terms:{}}];
 const compareApp=createApp(async(path)=>{paths.push(path);assert.equal(path,'/products');return products;});
 const body={category:'personal',product_ids:['b','a']};const result=await request(compareApp).post('/api/compare-products').send(body);
 assert.equal(result.status,200);assert.equal(result.body.data.profile_required,false);assert.deepEqual(result.body.data.products.map(p=>p.id),['b','a']);assert.deepEqual(paths,['/products']);
 for(const change of [{product_ids:['a']},{product_ids:['a','a']},{profile:{monthly_income:1}}])assert.equal((await request(compareApp).post('/api/compare-products').send({...body,...change})).status,400);
 assert.equal((await request(compareApp).post('/api/compare-products').send({...body,product_ids:['a','missing']})).status,404);
 assert.equal((await request(compareApp).post('/api/compare-products').send({...body,category:'home'})).status,400);
});
