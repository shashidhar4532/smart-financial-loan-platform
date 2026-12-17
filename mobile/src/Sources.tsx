import React from 'react';
import {Text,View,Linking} from 'react-native';
import {useApp} from './state';
import {Button,styles} from './ui';

const copy={
 en:{open:'View official source',retrieved:'Retrieved',failed:'Could not open the source link.'},
 hi:{open:'आधिकारिक स्रोत देखें',retrieved:'जानकारी प्राप्त की गई',failed:'स्रोत लिंक नहीं खुल सका।'},
 kn:{open:'ಅಧಿಕೃತ ಮೂಲ ನೋಡಿ',retrieved:'ಮಾಹಿತಿ ಪಡೆದ ದಿನಾಂಕ',failed:'ಮೂಲ ಲಿಂಕ್ ತೆರೆಯಲಾಗಲಿಲ್ಲ.'}
};

export function Sources({sources}:{sources:any[]}){
 const {language}=useApp();const c=copy[language];const [error,setError]=React.useState(false);
 const seen=new Set<string>();
 const links=(sources||[]).filter(s=>typeof s?.url==='string'&&/^https?:\/\//i.test(s.url)&&!seen.has(s.url)&&!!seen.add(s.url));
 return <View style={{gap:12}}>{links.map(s=>{
  const date=new Date(s.retrieved_at_utc);const host=s.url.match(/^https?:\/\/([^/]+)/i)?.[1];
  return <View key={s.url} style={{gap:4}}><Text style={styles.sub}>{host}</Text>{Number.isFinite(date.getTime())&&<Text style={styles.small}>{c.retrieved}: {date.toLocaleDateString(language==='en'?'en-IN':language==='hi'?'hi-IN':'kn-IN')}</Text>}<Button title={c.open} onPress={()=>{setError(false);Linking.openURL(s.url).catch(()=>setError(true));}}/></View>;
 })}{error&&<Text style={styles.error}>{c.failed}</Text>}</View>;
}
