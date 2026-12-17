import React from 'react';
import {DemoServer} from '../../src/DemoServer';
import {Text} from 'react-native';
import {useApp} from '../../src/state';
import {Page,Card,Button,Notice,styles} from '../../src/ui';
export default function Settings(){const {t,language,setLanguage,clearSession}=useApp();return <Page><Text style={styles.title}>{t.settings}</Text><Card><Text style={styles.heading}>{t.language}</Text>{(['en','hi','kn'] as const).map((v,i)=><Button key={v} title={(language===v?'✓ ':'')+['English','हिन्दी','ಕನ್ನಡ'][i]} onPress={()=>setLanguage(v)}/>)}</Card><DemoServer/><Card><Text style={styles.heading}>Smart Financial Loan Comparison and Recommendation Platform</Text><Text style={styles.sub}>1.0.0</Text><Text style={styles.sub}>{t.privacy}</Text><Button title={t.clear} onPress={clearSession}/></Card><Notice/></Page>;}
