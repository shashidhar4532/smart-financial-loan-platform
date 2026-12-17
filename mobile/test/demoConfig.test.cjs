const {test}=require('node:test');
const assert=require('node:assert/strict');
const configure=require('../app.config.js');
const config=require('../app.json').expo;
function withEnv(values,run){const prior={};for(const key in values){prior[key]=process.env[key];if(values[key]===undefined)delete process.env[key];else process.env[key]=values[key];}try{return run();}finally{for(const key in prior){if(prior[key]===undefined)delete process.env[key];else process.env[key]=prior[key];}}}
test('college demo enables Android LAN HTTP and retains native speech configuration',()=>withEnv({APP_VARIANT:'college-demo',EAS_BUILD_PROFILE:undefined},()=>{
 const result=configure({config});assert.equal(result.extra.collegeDemo,true);
 assert.equal(result.plugins.find(p=>Array.isArray(p)&&p[0]==='expo-build-properties')[1].android.usesCleartextTraffic,true);
 assert.ok(result.plugins.some(p=>Array.isArray(p)&&p[0]==='expo-speech-recognition'));
 assert.equal(result.plugins.filter(p=>(Array.isArray(p)?p[0]:p)==='expo-build-properties').length,1);
}));
test('other native builds do not permit cleartext HTTP',()=>withEnv({APP_VARIANT:undefined,EAS_BUILD_PROFILE:undefined},()=>{
 assert.equal(configure({config}).plugins.find(p=>Array.isArray(p)&&p[0]==='expo-build-properties')[1].android.usesCleartextTraffic,false);
}));
test('production configuration requires a hosted HTTPS API',()=>withEnv({EAS_BUILD_PROFILE:'production',EXPO_PUBLIC_API_URL:'http://192.168.1.20:3000/api'},()=>{
 assert.throws(()=>configure({config}),/HTTPS/);
}));
