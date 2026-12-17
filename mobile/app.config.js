// Keep local HTTP restricted to the explicitly selected college-demo native build.
module.exports=({config})=>{
 const demo=process.env.APP_VARIANT==='college-demo';
 if(process.env.EAS_BUILD_PROFILE==='production'&&!process.env.EXPO_PUBLIC_API_URL?.startsWith('https://'))throw new Error('Production builds require an HTTPS API URL');
 const plugins=(config.plugins||[]).filter(plugin=>(Array.isArray(plugin)?plugin[0]:plugin)!=='expo-build-properties');
 return {...config,plugins:[...plugins,['expo-build-properties',{android:{usesCleartextTraffic:demo}}]],extra:{...config.extra,collegeDemo:demo}};
};
