import {LoanCategoryPicker} from '../src/LoanCategoryPicker';
import {Priority,rankingCopy,approvalResearchLabel} from '../src/ranking';
import React,{useEffect,useRef,useState} from 'react';
import {Text,View} from 'react-native';
import {router,Redirect,useLocalSearchParams} from 'expo-router';
import {useApp} from '../src/state';
import {ProfileField,categoryKeys,label} from '../src/catalogue';
import {request} from '../src/api';
import {Results} from '../src/results';
import {Page,Field,Button,Busy,Failure,Notice,styles} from '../src/ui';
export default function Eligibility(){
 const {t,language,category,profile,setProfile,selected}=useApp();const {mode}=useLocalSearchParams<{mode:string}>();
 const loadSequence=useRef(0);
 const [priority,setPriority]=useState<Priority>('compatibility');const ranking=rankingCopy[language];
 const [evaluatedProfile,setEvaluatedProfile]=useState<Record<string,any>>({});
 const [draft,setDraft]=useState<Record<string,string>>({});const [fields,setFields]=useState<ProfileField[]>([]);const [data,setData]=useState<any[]>();const [error,setError]=useState('');const [busy,setBusy]=useState(false);const [loadError,setLoadError]=useState(false);
 async function load(){const sequence=++loadSequence.current;setLoadError(false);setFields([]);try{const received=await request('/profile-fields?category='+category);if(sequence===loadSequence.current)setFields(received);}catch{if(sequence===loadSequence.current)setLoadError(true);}}
 useEffect(()=>{setData(undefined);setDraft(Object.fromEntries(Object.entries(profile).map(([k,v])=>[k,String(v)])));load();return ()=>{loadSequence.current++;};},[category]);
 const visible=fields.filter(f=>!f.employment_types||f.employment_types.includes(draft.employment_type));
 async function submit(){setError('');setData(undefined);const body:Record<string,any>={};
  for(const f of visible){const v=draft[f.name];if(v?.trim())body[f.name]=f.type==='boolean'?v==='true':f.type==='number'?Number(v):v;}
  if(!Number.isFinite(body.loan_amount)||body.loan_amount<=0||!Number.isInteger(body.loan_tenure_months)||body.loan_tenure_months<1||Object.values(body).some(v=>typeof v==='number'&&!Number.isFinite(v))){setError(t.invalid);return;}
  setBusy(true);try{setData(await request('/'+(mode==='compare'?'compare':mode==='recommendations'?'recommendations':'eligibility'),{profile:body,category,priority,...(mode==='compare'?{product_ids:selected}:{})}));setProfile(body);setEvaluatedProfile({...body});}catch{setError(t.error);}finally{setBusy(false);}}
 if(mode==='compare')return <Redirect href="/compare"/>;
 return <Page><Text style={styles.title}>{mode==='recommendations'?t.recommendations:t.eligibility}</Text><LoanCategoryPicker disabled={busy}/>
 {loadError?<Failure retry={load}/>:visible.map(f=>f.type==='number'?<Field key={f.name} label={label(f.name,language)} value={draft[f.name]||''} onChange={v=>setDraft({...draft,[f.name]:v})}/>:<View key={f.name} style={{gap:8}}><Text style={styles.label}>{label(f.name,language)}</Text><View style={styles.row}>{(f.type==='boolean'?['true','false']:f.options||[]).map(v=><Button key={v} title={(draft[f.name]===v?'* ':'')+label(f.type==='boolean'?(v==='true'?'yes':'no'):v,language)} onPress={()=>setDraft({...draft,[f.name]:v})}/>)}<Button title={label('skip',language)} onPress={()=>setDraft({...draft,[f.name]:''})}/></View></View>)}
 <Text style={styles.heading}>{ranking.title}</Text><View style={styles.row}>{(['compatibility','interest_rate','monthly_emi','processing_fee','processing_time','approval_probability'] as Priority[]).map(value=><Button key={value} title={(priority===value?'✓ ':'')+ranking[value]} onPress={()=>{setPriority(value);setData(undefined);}}/>)}</View><Text style={styles.small}>{ranking.pending}</Text>{priority==='approval_probability'&&<Button title={approvalResearchLabel[language]} onPress={()=>router.push('/approval-lab')}/>}
 <Button title={t.submit} disabled={busy||fields.length===0} onPress={submit}/>{busy&&<Busy/>}{!!error&&<Text style={styles.error}>{error}</Text>}{data&&<Results data={data} submittedProfile={evaluatedProfile} comparison={mode==='compare'}/>}<Notice/></Page>;
}
