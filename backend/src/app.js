import 'dotenv/config';
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import {rateLimit} from 'express-rate-limit';
import {z} from 'zod';
import {Product} from './db.js';
import {introduction} from './assistant.js';

const numeric = z.number().finite();
const categorySchema=z.enum(['personal','home','education','vehicle','gold']);
export const profileSchema = z.object({
 age:numeric.int().min(0).max(100).optional(),monthly_income:numeric.min(0).max(1e9).optional(),
 employment_type:z.enum(['corporate','government','salaried','self_employed']).optional(),
 total_work_experience_months:numeric.int().min(0).max(1000).optional(),
 current_employer_experience_months:numeric.int().min(0).max(1000).optional(),
 credit_score:numeric.int().min(300).max(900).optional(),loan_amount:numeric.positive().max(1e9),
 axis_customer:z.boolean().optional(),kotak_salary_account:z.boolean().optional(),
 business_experience_months:numeric.int().min(0).max(1000).optional(),
 resident_indian:z.boolean().optional(),indian_national:z.boolean().optional(),admission_secured:z.boolean().optional(),steady_income:z.boolean().optional(),
 co_borrower_available:z.boolean().optional(),
 vehicle_type:z.enum(['new_car','used_car','two_wheeler']).optional(),
 loan_tenure_months:numeric.int().min(1).max(600)
}).strict();
const prioritySchema=z.enum(['compatibility','interest_rate','monthly_emi','processing_fee','processing_time','approval_probability']);
const evaluationSchema=z.object({profile:profileSchema,category:categorySchema.default('personal'),priority:prioritySchema.default('compatibility'), product_ids:z.array(z.string()).min(1).max(50).optional()}).strict();
const emiSchema=z.object({principal:numeric.positive().max(1e9),annual_rate:numeric.min(0).max(100),months:numeric.int().min(1).max(600)}).strict();
export async function python(path, body) {
 const response=await fetch(`${process.env.PYTHON_API_URL || 'http://127.0.0.1:8000'}${path}`, {
  method:body?'POST':'GET', headers:{'Content-Type':'application/json'},
  ...(body?{body:JSON.stringify(body)}:{}), signal:AbortSignal.timeout(15000)
 });
 if (!response.ok) {const error=new Error('Financial service rejected the request'); error.status=response.status; throw error;}
 return response.json();
}
export function createApp(call=python) {
 const app=express(); app.disable('x-powered-by');
 app.use(helmet());
 const origins=(process.env.CORS_ORIGINS || 'http://localhost:8081').split(',');
 app.use(cors({origin:(origin,cb)=>cb(null,!origin||origins.includes(origin))}));
 app.use(express.json({limit:'32kb'}));
 app.use((req,res,next)=>{const start=Date.now();res.on('finish',()=>console.info(req.method,req.path,res.statusCode,Date.now()-start));next();});
 app.use('/api',rateLimit({windowMs:60000,limit:120,standardHeaders:'draft-8',legacyHeaders:false}));
 const ok=(res,data)=>res.json({ok:true,data,meta:{data_mode:process.env.DATA_MODE || 'local'}});
 const route=fn=>(req,res,next)=>Promise.resolve(fn(req,res)).catch(next);
 app.get('/api/health',route(async(req,res)=>ok(res,await call('/health'))));
 app.get('/api/approval-research/model',route(async(req,res)=>ok(res,await call('/approval-research/model'))));
 app.get('/api/approval-lab/models',route(async(req,res)=>ok(res,await call('/approval-lab/models'))));
 app.get('/api/approval-probability/model',route(async(req,res)=>ok(res,await call('/approval-probability/model'))));
 app.post('/api/approval-probability/predict',route(async(req,res)=>{
  const body=z.object({currency:z.literal('INR'),values:z.object({monthly_income:numeric.positive().max(1e12/12),loan_amount:numeric.positive().max(1e12),
   credit_score:numeric.int().min(300).max(900),employment_years:numeric.min(0),credit_history_years:numeric.min(0),previous_defaults:z.boolean(),
   loan_purpose:z.string().min(1).max(50),home_ownership:z.enum(['RENT','OWN','MORTGAGE','OTHER']).optional()}).strict()}).strict().parse(req.body);
  ok(res,await call('/approval-probability/predict',body));
 }));
 app.post('/api/approval-lab/predict',route(async(req,res)=>{
  const body=z.object({dataset_id:z.enum(['taweilo','us_ca']),acknowledge_synthetic:z.literal(true),currency:z.enum(['USD','dataset_units']),
   values:z.record(z.string(),z.union([numeric,z.string().max(100),z.boolean()]))}).strict().parse(req.body);
  if(Object.keys(body.values).length>20)return res.status(400).json({ok:false,error:'Too many model fields'});
  ok(res,await call('/approval-lab/predict',body));
 }));
 app.post('/api/approval-research/predict',route(async(req,res)=>{
  const body=z.object({market:z.literal('US_historical_Boston'),category:z.literal('home'),currency:z.literal('USD'),acknowledge_research_scope:z.literal(true),
   loan_amount:numeric.positive().max(1e8),annual_income:numeric.positive().max(1e8),property_price:numeric.positive().max(1e8),term_months:numeric.int().min(6).max(600),
   self_employed:z.boolean(),bankruptcy_record:z.boolean(),credit_history_clean:z.boolean()}).strict().parse(req.body);
  ok(res,await call('/approval-research/predict',body));
 }));
 app.get('/api/categories',route(async(req,res)=>ok(res,await call('/categories'))));
 app.get('/api/documents',route(async(req,res)=>{
  const category=categorySchema.parse(req.query.category);const product=z.string().min(1).max(120).optional().parse(req.query.product_id);
  ok(res,await call('/documents?category='+category+(product?'&product_id='+encodeURIComponent(product):'')));
 }));
 app.get('/api/lenders',route(async(req,res)=>ok(res,await call('/lenders'))));
 app.get('/api/profile-fields',route(async(req,res)=>ok(res,await call('/profile-fields?category='+categorySchema.parse(req.query.category||'personal')))));
 async function catalogue() {
  if(process.env.DATA_MODE==='mongo') return (await Product.find().lean()).map(p=>p.normalized);
  return call('/products');
 }
 app.get('/api/products',route(async(req,res)=>{
  let data=await catalogue();
  const category=categorySchema.parse(req.query.category||'personal');data=data.filter(p=>(p.category||'personal')===category);
  const q=String(req.query.q||'').toLowerCase();
  data=data.filter(p=>`${p.lender} ${p.product_name}`.toLowerCase().includes(q));
  if(req.query.lender) data=data.filter(p=>p.lender===req.query.lender);
  if(req.query.employment_type){
   const employment=z.enum(['corporate','government','salaried','self_employed']).parse(req.query.employment_type);
   const matching=await call('/products?employment_type='+encodeURIComponent(employment));
   const ids=new Set(matching.map(p=>p.id));data=data.filter(p=>ids.has(p.id));
  }
  for(const key of ['amount','months','max_rate']) if(req.query[key]!==undefined && (!Number.isFinite(Number(req.query[key]))||Number(req.query[key])<=0)) return res.status(400).json({ok:false,error:'Invalid numeric filter'});
  if(req.query.amount) data=data.filter(p=>{const r=p.terms.loan_amount;const v=Number(req.query.amount);return (r.min==null||v>=r.min)&&(r.max==null||v<=r.max);});
  if(req.query.max_rate) data=data.filter(p=>{const r=p.terms.interest_rate;return (r.starting_rate??r.min??Infinity)<=Number(req.query.max_rate);});
  if(req.query.months) data=data.filter(p=>{const t=p.terms.tenure;const n=Number(req.query.months);return t.conflict||(t.min==null||n>=t.min)&&(t.max==null||n<=t.max);});
  ok(res,data);
 }));
 app.get('/api/products/:id',route(async(req,res)=>{const p=(await catalogue()).find(p=>p.id===req.params.id);if(!p)return res.status(404).json({ok:false,error:'Product not found'});ok(res,p);}));
 app.post('/api/compare-products',route(async(req,res)=>{
  const body=z.object({category:categorySchema,product_ids:z.array(z.string().min(1).max(120)).min(2).max(6).refine(ids=>new Set(ids).size===ids.length)}).strict().parse(req.body);
  // Published comparison is read-only; no user profile or eligibility call.
  const records=await catalogue();const selected=body.product_ids.map(id=>records.find(p=>p.id===id));
  if(selected.some(p=>!p))return res.status(404).json({ok:false,error:'Product not found'});
  if(selected.some(p=>p.category!==body.category))return res.status(400).json({ok:false,error:'Choose products from the same loan category'});
  ok(res,{category:body.category,mode:'published_terms',profile_required:false,products:selected});
 }));
 async function evaluate(body) {
  if(process.env.DATA_MODE==='mongo') {
   const saved=await catalogue();const current=await call('/products');
   if(saved.length!==current.length||saved.some(p=>JSON.stringify(p.raw)!==JSON.stringify(current.find(c=>c.id===p.id)?.raw))){const error=new Error('Re-import refreshed data before evaluating');error.status=409;throw error;}
  }
  return call('/evaluate',body);
 }
 for(const endpoint of ['eligibility','compare','recommendations']) app.post(`/api/${endpoint}`,route(async(req,res)=>ok(res,await evaluate(evaluationSchema.parse(req.body)))));
 app.post('/api/emi',route(async(req,res)=>ok(res,await call('/emi',emiSchema.parse(req.body)))));
 app.post('/api/chat',route(async(req,res)=>{
  const body=z.object({profile:profileSchema.partial().default({}),category:categorySchema.default('personal'),priority:prioritySchema.default('compatibility'),language:z.enum(['en','hi','kn']).default('en'),
   skipped_fields:z.array(z.string()).max(20).default([])}).strict().parse(req.body);
  const fields=await call('/profile-fields?category='+body.category);
  const definition=fields.find(f=>!f.optional&&(!f.employment_types||f.employment_types.includes(body.profile.employment_type))&&body.profile[f.name]===undefined&&(!body.skipped_fields.includes(f.name)||f.required));
  if(definition){let greeting=null;if(Object.keys(body.profile).length===0){try{greeting=await introduction(body.language);}catch{ /* Rule-based flow remains available. */ }}return ok(res,{mode:'rule_based',next_field:definition.name,field:definition,profile:body.profile,greeting});}
  ok(res,{mode:'rule_based',next_field:null,results:await evaluate({profile:body.profile,category:body.category,priority:body.priority})});
 }));
 app.use((req,res)=>res.status(404).json({ok:false,error:'Endpoint not found'}));
 app.use((err,req,res,next)=>{
  const status=err instanceof z.ZodError||err.type==='entity.parse.failed'?400:err.status||502;
  res.status(status).json({ok:false,error:status===400?'Invalid request':status===404?'Product not found':status===409?'Catalogue changed; re-import data before evaluating':'Financial service unavailable',...(err instanceof z.ZodError?{issues:err.issues}:{})});
 });
 return app;
}
