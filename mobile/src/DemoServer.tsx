import React,{useEffect,useState} from 'react';
import {Text,View} from 'react-native';
import {useApp} from './state';
import {loadApiUrl,setApiUrl,resetApiUrl,testApiUrl,normalizeApiUrl} from './api';
import {Card,Field,Button,styles} from './ui';
const copy={
 en:{title:'Demo server',help:'Keep your phone and laptop on the same Wi-Fi. Enter the API address shown by Start-Demo.ps1.',address:'Laptop API address',save:'Test and save connection',reset:'Use default address',success:'Connected. Server address saved.',failed:'Cannot connect. Check the address, Wi-Fi and laptop servers.',invalid:'Enter an HTTP or HTTPS server address ending in /api.',checking:'Checking connection…'},
 hi:{title:'डेमो सर्वर',help:'फ़ोन और लैपटॉप एक ही Wi-Fi पर रखें। Start-Demo.ps1 में दिखा API पता भरें।',address:'लैपटॉप API पता',save:'कनेक्शन जाँचें और सहेजें',reset:'डिफ़ॉल्ट पता उपयोग करें',success:'कनेक्शन सफल। सर्वर पता सहेजा गया।',failed:'कनेक्शन नहीं हुआ। पता, Wi-Fi और लैपटॉप सर्वर जाँचें।',invalid:'HTTP या HTTPS सर्वर पता भरें, जिसके अंत में /api हो।',checking:'कनेक्शन जाँचा जा रहा है…'},
 kn:{title:'ಡೆಮೋ ಸರ್ವರ್',help:'ಫೋನ್ ಮತ್ತು ಲ್ಯಾಪ್‌ಟಾಪ್ ಒಂದೇ Wi-Fi ಯಲ್ಲಿ ಇರಲಿ. Start-Demo.ps1 ತೋರಿಸುವ API ವಿಳಾಸ ನಮೂದಿಸಿ.',address:'ಲ್ಯಾಪ್‌ಟಾಪ್ API ವಿಳಾಸ',save:'ಸಂಪರ್ಕ ಪರೀಕ್ಷಿಸಿ ಉಳಿಸಿ',reset:'ಡೀಫಾಲ್ಟ್ ವಿಳಾಸ ಬಳಸಿ',success:'ಸಂಪರ್ಕ ಯಶಸ್ವಿ. ಸರ್ವರ್ ವಿಳಾಸ ಉಳಿಸಲಾಗಿದೆ.',failed:'ಸಂಪರ್ಕ ಸಾಧ್ಯವಾಗಿಲ್ಲ. ವಿಳಾಸ, Wi-Fi ಮತ್ತು ಲ್ಯಾಪ್‌ಟಾಪ್ ಸರ್ವರ್ ಪರಿಶೀಲಿಸಿ.',invalid:'ಕೊನೆಯಲ್ಲಿ /api ಇರುವ HTTP ಅಥವಾ HTTPS ಸರ್ವರ್ ವಿಳಾಸ ನಮೂದಿಸಿ.',checking:'ಸಂಪರ್ಕ ಪರೀಕ್ಷಿಸಲಾಗುತ್ತಿದೆ…'}
};
export function DemoServer(){
 const {language}=useApp();const c=copy[language];const [value,setValue]=useState('');const [busy,setBusy]=useState(false);const [status,setStatus]=useState<'success'|'failed'|'invalid'|''>('');
 useEffect(()=>{let active=true;loadApiUrl().then(url=>{if(active)setValue(url);});return ()=>{active=false;};},[]);
 async function save(){setStatus('');let normalized;try{normalized=normalizeApiUrl(value);}catch{setStatus('invalid');return;}setBusy(true);try{const health=await testApiUrl(normalized);if(health?.status!=='ok')throw new Error('Unhealthy server');await setApiUrl(normalized);setValue(normalized);setStatus('success');}catch{setStatus('failed');}finally{setBusy(false);}}
 return <Card><Text style={styles.heading}>{c.title}</Text><Text style={styles.sub}>{c.help}</Text><Field label={c.address} value={value} numeric={false} onChange={text=>{setValue(text);setStatus('');}}/>
  <Button title={busy?c.checking:c.save} disabled={busy} onPress={save}/><Button title={c.reset} disabled={busy} onPress={async()=>{try{setValue(await resetApiUrl());setStatus('');}catch{setStatus('failed');}}}/>
  {!!status&&<Text style={status==='success'?styles.sub:styles.error}>{c[status]}</Text>}
 </Card>;
}
