const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const ts=require('typescript');
const {AbortController,AbortSignal}=require('abort-controller');

function load(fetchImpl,stored=null){
 const source=fs.readFileSync(path.join(__dirname,'../src/api.ts'),'utf8');
 const compiled=ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText;
 const state={timer:null,cleared:false,stored,gets:0};
 const context={exports:{},process:{env:{EXPO_PUBLIC_API_URL:'http://laptop:3000/api'}},
  require(name){if(name==='react-native')return {Platform:{OS:'android'}};assert.equal(name,'@react-native-async-storage/async-storage');return {default:{getItem:async()=>{state.gets++;return state.stored;},setItem:async(key,value)=>{state.stored=value;},removeItem:async()=>{state.stored=null;}}};},
  AbortController,AbortSignal,fetch:fetchImpl,Intl,URL,
  setTimeout(callback,delay){assert.equal(delay,20000);state.timer=callback;return 1;},
  clearTimeout(id){assert.equal(id,1);state.cleared=true;}};
 vm.runInNewContext(compiled,context);
 return {...context.exports,state};
}

test('Android request works with the actual RN polyfill without AbortSignal.timeout',async()=>{
 assert.equal(typeof AbortSignal.timeout,'undefined');
 const {request,state}=load(async(url,options)=>{
  assert.equal(url,'http://laptop:3000/api/products');
  assert.ok(options.signal instanceof AbortSignal);
  return {ok:true,json:async()=>({ok:true,data:['SBI','HDFC']})};
 });
 assert.deepEqual(await request('/products'),['SBI','HDFC']);
 assert.equal(state.cleared,true);
});

test('timeout aborts a pending request and clears the timer',async()=>{
 const {request,state}=load((url,options)=>new Promise((resolve,reject)=>{
  options.signal.addEventListener('abort',()=>reject(new Error('Aborted')));
 }));
 const pending=request('/products');for(let step=0;!state.timer&&step<10;step++)await Promise.resolve();assert.ok(state.timer);state.timer();
 await assert.rejects(pending,/Aborted/);
 assert.equal(state.cleared,true);
});

test('saved laptop address is restored once before API calls',async()=>{
 const api=load(async url=>{assert.equal(url,'http://192.168.1.20:3000/api/products');return {ok:true,json:async()=>({ok:true,data:[]})};},'http://192.168.1.20:3000/api');
 await api.request('/products');await api.request('/products');assert.equal(api.state.gets,1);
});

test('address changes persist and reset returns to the bundled default',async()=>{
 const calls=[];const api=load(async url=>{calls.push(url);return {ok:true,json:async()=>({ok:true,data:[]})};});
 await api.setApiUrl('http://192.168.1.25:3000');await api.request('/products');assert.equal(api.state.stored,'http://192.168.1.25:3000/api');
 await api.resetApiUrl();await api.request('/products');assert.equal(api.state.stored,null);
 assert.deepEqual(calls,['http://192.168.1.25:3000/api/products','http://laptop:3000/api/products']);
});

test('invalid endpoint formats cannot be stored',async()=>{
 const api=load(async()=>{});
 for(const url of ['file:///C:/data','http://user:password@laptop:3000','http://laptop:3000/other','http://laptop:3000/api?key=secret'])await assert.rejects(api.setApiUrl(url));
 assert.equal(api.state.stored,null);
});

test('testing another server does not change the selected endpoint',async()=>{
 const api=load(async url=>{assert.equal(url,'http://192.168.1.30:3000/api/health');return {ok:true,json:async()=>({ok:true,data:{status:'ok'}})};});
 assert.equal((await api.testApiUrl('http://192.168.1.30:3000')).status,'ok');assert.equal(await api.loadApiUrl(),'http://laptop:3000/api');assert.equal(api.state.stored,null);
});

test('invalid saved endpoints fall back to the bundled address',async()=>{
 const api=load(async url=>{assert.equal(url,'http://laptop:3000/api/health');return {ok:true,json:async()=>({ok:true,data:{status:'ok'}})};},'ftp://laptop');
 await api.request('/health');
});

test('API errors still propagate and clear the timer',async()=>{
 const {request,state}=load(async()=>({ok:false,json:async()=>({ok:false,error:'Service unavailable'})}));
 await assert.rejects(request('/products'),/Service unavailable/);
 assert.equal(state.cleared,true);
});
