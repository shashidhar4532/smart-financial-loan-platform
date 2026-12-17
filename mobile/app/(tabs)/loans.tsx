import {LoanTerms} from '../../src/LoanTerms';
import React,{useEffect,useRef,useState} from 'react';
import {Text,View,ScrollView,Pressable} from 'react-native';
import {router,useLocalSearchParams} from 'expo-router';
import {useApp} from '../../src/state';
import {request} from '../../src/api';
import {Category,categoryKeys,label,bankCopy} from '../../src/catalogue';
import {requestedLoanCategory} from '../../src/supportChat';
import {Results} from '../../src/results';
import {Page,Card,Button,Field,Busy,Failure,Notice,styles} from '../../src/ui';
const searchCopy={
 en:{suggested:'Suggested products',personalize:'Get personalized recommendations',filters:'More filters',less:'Hide filters',open:'Explore',basedOn:'Recommendations for your profile'},
 hi:{suggested:'सुझाए गए उत्पाद',personalize:'अपनी जानकारी के अनुसार सुझाव पाएँ',filters:'और फ़िल्टर',less:'फ़िल्टर छिपाएँ',open:'देखें',basedOn:'आपकी जानकारी के अनुसार सुझाव'},
 kn:{suggested:'ಸೂಚಿಸಲಾದ ಉತ್ಪನ್ನಗಳು',personalize:'ನಿಮ್ಮ ವಿವರಗಳಿಗೆ ಹೊಂದುವ ಶಿಫಾರಸುಗಳನ್ನು ಪಡೆಯಿರಿ',filters:'ಹೆಚ್ಚಿನ ಫಿಲ್ಟರ್‌ಗಳು',less:'ಫಿಲ್ಟರ್‌ಗಳನ್ನು ಮರೆಮಾಡಿ',open:'ನೋಡಿ',basedOn:'ನಿಮ್ಮ ವಿವರಗಳಿಗೆ ಶಿಫಾರಸುಗಳು'}
};
export default function Loans(){
 const {t,language,category,setCategory,selected,setSelected,profile}=useApp();
 const params=useLocalSearchParams<{q:string}>();const copy=bankCopy[language];const c=searchCopy[language];
 const [showLenders,setShowLenders]=useState(false);const [showFilters,setShowFilters]=useState(false);const [lenderSearch,setLenderSearch]=useState('');const [limit,setLimit]=useState(8);
 const [q,setQ]=useState(params.q||'');const [amount,setAmount]=useState('');const [rate,setRate]=useState('');const [months,setMonths]=useState('');const [lender,setLender]=useState('');const [employment,setEmployment]=useState('');
 const [categories,setCategories]=useState<any[]>([]);const [all,setAll]=useState<any[]>([]);const [data,setData]=useState<any[]>([]);const [busy,setBusy]=useState(true);const [error,setError]=useState(false);const [searched,setSearched]=useState(false);
 const [recommended,setRecommended]=useState<any[]>();const [recBusy,setRecBusy]=useState(false);const [recError,setRecError]=useState(false);const [retry,setRetry]=useState(0);
 const loadSequence=useRef(0);const recSequence=useRef(0);
 async function load(){const token=++loadSequence.current;setBusy(true);setError(false);try{const [products,coverage]=await Promise.all([request('/products?category='+category),request('/categories')]);if(token!==loadSequence.current)return;setAll(products);setData(products);setCategories(coverage);setLimit(8);}catch{if(token===loadSequence.current)setError(true);}finally{if(token===loadSequence.current)setBusy(false);}}
 async function filter(){const token=++loadSequence.current;setLimit(8);setSearched(true);setBusy(true);setError(false);try{const query={category,q,amount,months,max_rate:rate,lender,...(category==='personal'?{employment_type:employment}:{})};const found=await request('/products?'+new URLSearchParams(Object.fromEntries(Object.entries(query).filter(([,v])=>v!==''))).toString());if(token===loadSequence.current)setData(found);}catch{if(token===loadSequence.current)setError(true);}finally{if(token===loadSequence.current)setBusy(false);}}
 useEffect(()=>{setLender('');setData([]);setAll([]);setAmount('');setRate('');setMonths('');setEmployment('');setSearched(false);setQ(params.q||'');load();return ()=>{loadSequence.current++;recSequence.current++;};},[category]);
 useEffect(()=>{if(params.q!==undefined)setQ(params.q);},[params.q]);
 const tokens=q.trim().toLowerCase().split(/\s+/).filter(Boolean);
 const matches=(product:any)=>tokens.every(token=>(product.lender+' '+product.product_name).toLowerCase().includes(token));
 const visible=data.filter(matches);const suggestions=all.filter(matches).slice(0,4);
 const categoryHint=q.trim()?requestedLoanCategory(q):null;
 const recommendationProfile={...profile,...(Number(amount)>0?{loan_amount:Number(amount)}:{}),...(Number.isInteger(Number(months))&&Number(months)>0?{loan_tenure_months:Number(months)}:{}),...(employment?{employment_type:employment}:{})};
 const profileJSON=JSON.stringify(recommendationProfile);const productIds=JSON.stringify(visible.map(product=>product.id));
 const canRecommend=Number(recommendationProfile.loan_amount)>0&&Number.isInteger(recommendationProfile.loan_tenure_months)&&Number(recommendationProfile.loan_tenure_months)>0;
 const searchActive=!!q.trim()||searched;
 useEffect(()=>{
  const token=++recSequence.current;setRecommended(undefined);setRecError(false);setRecBusy(false);
  const ids=JSON.parse(productIds);
  if(!searchActive||!canRecommend||!ids.length||busy||error)return;
  setRecBusy(true);const timer=setTimeout(async()=>{try{const result=await request('/recommendations',{category,profile:JSON.parse(profileJSON),priority:'compatibility',product_ids:ids});if(token===recSequence.current)setRecommended(result);}catch{if(token===recSequence.current)setRecError(true);}finally{if(token===recSequence.current)setRecBusy(false);}},350);
  return ()=>{clearTimeout(timer);recSequence.current++;};
 },[category,profileJSON,productIds,searchActive,canRecommend,busy,error,retry]);
 const banks=[...new Set(all.map(product=>product.lender))].sort();
 return <Page><Text style={styles.title}>{t[categoryKeys[category]]}</Text>
  <View style={styles.row}>{categories.map(item=><Button key={item.id} title={(item.id===category?'✓ ':'')+t[categoryKeys[item.id as Category]]} onPress={()=>{router.setParams({q:''});setCategory(item.id);}}/>)}</View>
  {!busy&&!error&&<Card><Text style={styles.heading}>{banks.length} {language==='hi'?'बैंक':language==='kn'?'ಬ್ಯಾಂಕುಗಳು':'banks'}</Text><ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{gap:8}}>{banks.map(name=><Text key={name} style={styles.badge}>{name}</Text>)}</ScrollView></Card>}
  <Field label={t.search} value={q} onChange={value=>{setQ(value);setData(all);setLimit(8);setSearched(false);}} numeric={false}/>
  {categoryHint&&categoryHint!==category&&<Button title={c.open+' '+t[categoryKeys[categoryHint]]} onPress={()=>{router.setParams({q:''});setQ('');setCategory(categoryHint);}}/>}
  {searchActive&&!busy&&!error&&<Card><Text style={styles.heading}>{canRecommend?c.basedOn:c.suggested}</Text>
   {canRecommend?(recBusy?<Busy/>:recError?<><Text style={styles.error}>{t.error}</Text><Button title={t.retry} onPress={()=>setRetry(value=>value+1)}/></>:recommended?<Results data={recommended.slice(0,3)} submittedProfile={recommendationProfile}/>:!visible.length?<Text>{t.empty}</Text>:null):<>
    {!suggestions.length?<Text>{t.empty}</Text>:suggestions.map(product=><Pressable key={product.id} accessibilityRole="button" onPress={()=>router.push({pathname:'/product/[id]',params:{id:product.id}})} style={{paddingVertical:10,gap:4,borderBottomWidth:1,borderColor:'#E0E7F2',minHeight:48}}><Text style={styles.label}>{product.lender}</Text><Text style={styles.sub}>{product.product_name} ›</Text></Pressable>)}
   </>}<Button title={c.personalize} onPress={()=>router.push('/recommendations')}/>
  </Card>}
  <Button title={showFilters?c.less:c.filters} onPress={()=>setShowFilters(!showFilters)}/>
  {showFilters&&<><Field label={t.amount} value={amount} onChange={setAmount}/><Field label={t.maxRate} value={rate} onChange={setRate}/><Field label={t.months} value={months} onChange={setMonths}/>
   <Text style={styles.label}>{t.lender}</Text><Button title={copy.choose+': '+(lender||t.all)} onPress={()=>setShowLenders(!showLenders)}/>
   {showLenders&&<Card><Field label={t.search} value={lenderSearch} onChange={setLenderSearch} numeric={false}/><ScrollView nestedScrollEnabled style={{maxHeight:240}} contentContainerStyle={{gap:8}}>{['',...banks].filter(value=>!value||value.toLowerCase().includes(lenderSearch.toLowerCase())).map(value=><Button key={value} title={(value===lender?'✓ ':'')+(value||t.all)} onPress={()=>{setLender(value);setShowLenders(false);}}/>)}</ScrollView></Card>}
   {category==='personal'&&<><Text style={styles.label}>{t.employment}</Text><View style={styles.row}>{(['corporate','government','salaried','self_employed'] as const).map(value=><Button key={value} title={(employment===value?'✓ ':'')+t[value]} onPress={()=>setEmployment(employment===value?'':value)}/>)}</View></>}
  </>}
  <Button title={t.search} disabled={busy} onPress={filter}/>
  {busy?<Busy/>:error?<Failure retry={load}/>:visible.length===0?<Text>{t.empty}</Text>:visible.slice(0,limit).map(product=><Card key={product.id}>
   <Text style={styles.heading}>{product.lender}</Text><Text style={styles.sub}>{product.product_name}</Text><Text style={styles.badge}>{product.evaluation_available?label('partial',language):label('unavailable',language)}</Text>
   <LoanTerms compact product={product.raw?.product||product.terms}/>
   <Button title={t.details} onPress={()=>router.push({pathname:'/product/[id]',params:{id:product.id}})}/>
   <Button title={selected.includes(product.id)?t.selected:t.select} disabled={!selected.includes(product.id)&&selected.length>=6} onPress={()=>setSelected(selected.includes(product.id)?selected.filter(id=>id!==product.id):[...selected,product.id])}/>
  </Card>)}
  {!busy&&!error&&limit<visible.length&&<Button title={copy.more} onPress={()=>setLimit(limit+8)}/>}<Button title={t.compare+' ('+selected.length+')'} onPress={()=>router.push('/compare')}/><Button title={t.eligibility} onPress={()=>router.push('/eligibility')}/><Notice/>
 </Page>;
}
