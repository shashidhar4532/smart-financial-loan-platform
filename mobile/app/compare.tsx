import React,{useEffect,useRef,useState} from 'react';
import {Text,View,ScrollView,Pressable} from 'react-native';
import {router} from 'expo-router';
import {useApp} from '../src/state';
import {request} from '../src/api';
import {LoanCategoryPicker} from '../src/LoanCategoryPicker';
import {LoanTerms} from '../src/LoanTerms';
import {Sources} from '../src/Sources';
import {label} from '../src/catalogue';
import {Page,Card,Field,Button,Busy,Failure,styles} from '../src/ui';
const copy={
 en:{choose:'Select 2–6 loans to compare',selected:'Selected',terms:'Published loan comparison',scope:'Compare lender terms side by side. No personal details needed.',remove:'Remove',swipe:'Swipe sideways to see all selected loans.'},
 hi:{choose:'तुलना के लिए 2–6 ऋण चुनें',selected:'चुने गए',terms:'प्रकाशित ऋण शर्तों की तुलना',scope:'बैंकों की शर्तें साथ-साथ देखें। व्यक्तिगत जानकारी की ज़रूरत नहीं।',remove:'हटाएँ',swipe:'सभी चुने गए ऋण देखने के लिए बगल में स्वाइप करें।'},
 kn:{choose:'ಹೋಲಿಸಲು 2–6 ಸಾಲಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ',selected:'ಆಯ್ಕೆಮಾಡಿದವು',terms:'ಪ್ರಕಟಿತ ಸಾಲದ ಷರತ್ತುಗಳ ಹೋಲಿಕೆ',scope:'ಬ್ಯಾಂಕಿನ ಷರತ್ತುಗಳನ್ನು ಪಕ್ಕಪಕ್ಕದಲ್ಲಿ ಹೋಲಿಸಿ. ವೈಯಕ್ತಿಕ ವಿವರಗಳು ಬೇಡ.',remove:'ತೆಗೆದುಹಾಕಿ',swipe:'ಎಲ್ಲ ಆಯ್ಕೆ ಮಾಡಿದ ಸಾಲಗಳನ್ನು ನೋಡಲು ಪಕ್ಕಕ್ಕೆ ಸ್ವೈಪ್ ಮಾಡಿ.'}
};
export default function Compare(){
 const {t,language,category,selected,setSelected}=useApp();const c=copy[language];
 const [catalogue,setCatalogue]=useState<any[]>([]);const [loading,setLoading]=useState(true);const [loadError,setLoadError]=useState(false);const [q,setQ]=useState('');
 const [comparison,setComparison]=useState<any>();const [busy,setBusy]=useState(false);const [error,setError]=useState(false);const [retry,setRetry]=useState(0);
 const loadSequence=useRef(0);const compareSequence=useRef(0);
 async function load(){const token=++loadSequence.current;setLoading(true);setLoadError(false);try{const products=await request('/products?category='+category);if(token===loadSequence.current)setCatalogue(products);}catch{if(token===loadSequence.current)setLoadError(true);}finally{if(token===loadSequence.current)setLoading(false);}}
 useEffect(()=>{setCatalogue([]);setQ('');load();return ()=>{loadSequence.current++;compareSequence.current++;};},[category]);
 const ids=JSON.stringify(selected);
 useEffect(()=>{
  const token=++compareSequence.current;setComparison(undefined);setError(false);setBusy(false);
  if(selected.length<2||selected.length>6)return;
  setBusy(true);request('/compare-products',{category,product_ids:JSON.parse(ids)}).then(result=>{if(token===compareSequence.current)setComparison(result);}).catch(()=>{if(token===compareSequence.current)setError(true);}).finally(()=>{if(token===compareSequence.current)setBusy(false);});
  return ()=>{compareSequence.current++;};
 },[category,ids,retry]);
 function toggle(id:string){if(selected.includes(id))setSelected(selected.filter(value=>value!==id));else if(selected.length<6)setSelected([...selected,id]);}
 const found=catalogue.filter(product=>(product.lender+' '+product.product_name).toLowerCase().includes(q.trim().toLowerCase()));
 return <Page><Text style={styles.title}>{t.compare}</Text><Text style={styles.sub}>{c.scope}</Text><LoanCategoryPicker/>
  <Text style={styles.heading}>{c.choose}</Text><Field label={t.search} value={q} onChange={setQ} numeric={false}/>
  {loading?<Busy/>:loadError?<Failure retry={load}/>:<Card><Text style={styles.label}>{c.selected}: {selected.length}/6</Text><ScrollView nestedScrollEnabled keyboardShouldPersistTaps="handled" style={{maxHeight:280}}>
   {!found.length?<Text>{t.empty}</Text>:found.map(product=><Pressable key={product.id} accessibilityRole="checkbox" accessibilityState={{checked:selected.includes(product.id),disabled:selected.length>=6&&!selected.includes(product.id)}} disabled={selected.length>=6&&!selected.includes(product.id)} onPress={()=>toggle(product.id)} style={{flexDirection:'row',gap:12,paddingVertical:12,minHeight:64,borderBottomWidth:1,borderColor:'#E0E7F2',opacity:selected.length>=6&&!selected.includes(product.id)?0.45:1}}>
    <Text accessible={false} style={{fontSize:24,color:'#164BC4'}}>{selected.includes(product.id)?'☑':'☐'}</Text><View style={{flex:1}}><Text style={styles.label}>{product.lender}</Text><Text style={styles.sub}>{product.product_name}</Text></View>
   </Pressable>)}
  </ScrollView></Card>}
  {selected.length<2&&<Text style={styles.sub}>{c.choose}</Text>}
  {selected.length>6&&<Card><Text style={styles.sub}>{c.choose}</Text>{selected.map(id=><Button key={id} title={c.remove+' '+(catalogue.find(product=>product.id===id)?.lender||id)} onPress={()=>toggle(id)}/>)}</Card>}
  {busy?<Busy/>:error?<Failure retry={()=>setRetry(value=>value+1)}/>:comparison&&<><Text style={styles.heading}>{c.terms}</Text><Text style={styles.small}>{c.swipe}</Text>
   <ScrollView horizontal showsHorizontalScrollIndicator contentContainerStyle={{gap:12,paddingBottom:12}}>{comparison.products.map((product:any)=><View key={product.id} style={{width:290}}><Card>
    <View style={{minHeight:100,gap:6}}><Text style={styles.heading}>{product.lender}</Text><Text style={styles.sub}>{product.product_name}</Text></View>
    <Text style={styles.badge}>{label(product.raw?.repayment_type||'emi',language)}</Text><LoanTerms product={product.raw?.product||product.terms}/>
    <Text style={styles.label}>{t.sources}</Text><Sources sources={product.sources}/><Button title={t.details} onPress={()=>router.push({pathname:'/product/[id]',params:{id:product.id}})}/><Button title={c.remove} onPress={()=>toggle(product.id)}/>
   </Card></View>)}</ScrollView>
  </>}
 </Page>;
}
