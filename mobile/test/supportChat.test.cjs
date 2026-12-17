const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const ts=require('typescript');
const source=fs.readFileSync(path.join(__dirname,'../src/supportChat.ts'),'utf8');
const context={exports:{}};
vm.runInNewContext(ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,context);
const {supportIntent,supportCopy,requestedLoanCategory}=context.exports;
test('customer loan requests choose the category, not an eligibility decision',()=>{
 for(const [message,category] of [['I need a personal loan','personal'],['I want a home loan','home'],['car loan please','vehicle'],['education loan','education'],['gold loan','gold']])assert.equal(supportIntent(message),category);
});
test('Hindi and Kannada loan requests and support questions are understood',()=>{
 assert.equal(supportIntent('मुझे व्यक्तिगत ऋण चाहिए'),'personal');
 assert.equal(supportIntent('ನನಗೆ ವೈಯಕ್ತಿಕ ಸಾಲ ಬೇಕು'),'personal');
 assert.equal(supportIntent('ज़रूरी दस्तावेज़'),'documents');
 assert.equal(supportIntent('ಅಗತ್ಯ ದಾಖಲೆಗಳು'),'documents');
 assert.equal(supportIntent('ईएमआई गणना'),'emi');
 assert.equal(supportIntent('ಇಎಂಐ ಲೆಕ್ಕಾಚಾರ'),'emi');
});
test('FAQ questions do not get consumed as financial field answers',()=>{
 assert.equal(supportIntent('Will I get approved?'),'approval');
 assert.equal(supportIntent('How can you help?'),'help');
 assert.equal(supportIntent('hello'),'hello');
 for(const message of ['500000','five lakh','yes','government','28'])assert.equal(supportIntent(message),null);
});
test('all three languages have the same customer support message keys',()=>{
 const keys=Object.keys(supportCopy.en).sort();
 for(const language of ['hi','kn'])assert.deepEqual(Object.keys(supportCopy[language]).sort(),keys);
 assert.match(supportCopy.en.automated,/Automated/);
});
test('document questions preserve their intent and extract an explicit loan category',()=>{
 for(const [message,category] of [['what docs for an education loan?','education'],['गृह ऋण के दस्तावेज़','home'],['ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು','gold']]){
  assert.equal(supportIntent(message),'documents');assert.equal(requestedLoanCategory(message),category);
 }
 assert.equal(requestedLoanCategory('Required documents'),null);
});
