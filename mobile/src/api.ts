import {Platform} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
export const API=process.env.EXPO_PUBLIC_API_URL || (Platform.OS==='web'?'http://localhost:3000/api':'http://10.0.2.2:3000/api');
const serverKey='smartloans.demo.api-url.v1';
let activeAPI=API;let initialization:Promise<void>|undefined;
export function normalizeApiUrl(value:string){
 const parsed=new URL(value.trim());
 if(!['http:','https:'].includes(parsed.protocol)||parsed.username||parsed.password||parsed.search||parsed.hash||!['','/','/api','/api/'].includes(parsed.pathname))throw new Error('Enter a server URL such as http://192.168.1.10:3000/api');
 return parsed.origin+'/api';
}
export async function loadApiUrl(){
 if(!initialization)initialization=(async()=>{try{const stored=await AsyncStorage.getItem(serverKey);if(stored)activeAPI=normalizeApiUrl(stored);}catch{/* Keep the bundled default if storage is unavailable. */}})();
 await initialization;return activeAPI;
}
export async function setApiUrl(value:string){const normalized=normalizeApiUrl(value);await loadApiUrl();await AsyncStorage.setItem(serverKey,normalized);activeAPI=normalized;return normalized;}
export async function resetApiUrl(){await loadApiUrl();await AsyncStorage.removeItem(serverKey);activeAPI=API;return activeAPI;}
async function requestAt(base:string,path:string,body?:unknown):Promise<any> {
 const controller=new AbortController();
 const timeout=setTimeout(()=>controller.abort(),20000);
 try {
  const response=await fetch(base+path,{method:body?'POST':'GET',headers:{'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{}),signal:controller.signal});
  const json=await response.json();
  if(!response.ok||!json.ok) throw new Error(json.error||'Request failed');
  return json.data;
 } finally {
  clearTimeout(timeout);
 }
}
export async function request(path:string,body?:unknown):Promise<any>{return requestAt(await loadApiUrl(),path,body);}
export async function testApiUrl(value:string){return requestAt(normalizeApiUrl(value),'/health');}
export const money=(v:number|undefined|null)=>v==null?'—':new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(v);
