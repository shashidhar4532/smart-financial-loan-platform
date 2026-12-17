const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const ts=require('typescript');
const source=fs.readFileSync(path.join(__dirname,'../src/chatAnswers.ts'),'utf8');
const context={exports:{}};
vm.runInNewContext(ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,context);
const {parseNumber,parseChatAnswer}=context.exports;
test('English spoken amounts and compact input become the same INR value',()=>{
 for(const input of ['five lakh rupees','5 lakh','5lakh','₹5,00,000','five hundred thousand'])assert.equal(parseNumber(input),500000,input);
 assert.equal(parseNumber('twenty eight years'),28);
 assert.equal(parseNumber('2.5 lakh'),250000);
});
test('Hindi and Kannada digits and common spoken amounts are accepted',()=>{
 for(const input of ['पाँच लाख रुपये','५ लाख','ಐದು ಲಕ್ಷ ರೂಪಾಯಿ','೫ ಲಕ್ಷ'])assert.equal(parseNumber(input),500000,input);
 assert.equal(parseNumber('दो लाख पचास हजार'),250000);
 assert.equal(parseNumber('೨೮ ವರ್ಷ'),28);
});
test('unrecognized or ambiguous numbers are rejected instead of guessed',()=>{
 for(const input of ['', 'one two', 'hello', '-5','5.5.5'])assert.ok(Number.isNaN(parseNumber(input)),input);
 assert.throws(()=>parseChatAnswer({type:'number'},'not sure'));
});
test('spoken boolean answers in all three languages remain explicit',()=>{
 for(const input of ['yes','true','हाँ','ಹೌದು'])assert.equal(parseChatAnswer({type:'boolean'},input),true);
 for(const input of ['no','false','नहीं','ಇಲ್ಲ'])assert.equal(parseChatAnswer({type:'boolean'},input),false);
 assert.throws(()=>parseChatAnswer({type:'boolean'},'maybe'));
});
test('employment and vehicle choices map to shared backend fields',()=>{
 for(const input of ['government','सरकारी','ಸರ್ಕಾರಿ'])assert.equal(parseChatAnswer({type:'choice',options:['government','self_employed']},input),'government');
 assert.equal(parseChatAnswer({type:'choice',options:['new_car','used_car']},'ಹೊಸ ಕಾರು'),'new_car');
 assert.throws(()=>parseChatAnswer({type:'choice',options:['new_car']},'used car'));
});
