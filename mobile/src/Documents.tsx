import React,{useEffect,useState} from 'react';
import {Text,View,Pressable,ScrollView,TextInput} from 'react-native';
import {useApp} from './state';
import {Category,categoryKeys} from './catalogue';
import {Sources} from './Sources';
import {styles} from './ui';
import {documentNotes} from './documentNotes';
const copy={
 en:{sbi_kyc:'SBI says fully KYC-compliant existing customers with unchanged details do not need fresh KYC documents. Changed details require relevant updates; PAN is required if not already recorded.',title:'Documents for',choose:'Published lender checklists',scope:'Requirements vary by lender, applicant and loan variant. These are source-backed examples; confirm the final checklist with your bank.',missing:'A verified checklist is not yet available for this selection.',all:'',salaried:'For salaried applicants',self_employed:'For self-employed applicants',if_applicable:'Where applicable',property_purpose:'Depends on property and loan purpose',construction:'For construction / extension',overseas:'For overseas studies',used_vehicle:'For used vehicles',salaried_personal:'Published salaried personal-loan checklist',home_purpose:'Property requirements depend on purchase, construction or takeover.',digital_personal:'Digital personal-loan journey',digital_conflict:'This page describes paperless/pre-approved, KYC-compliant borrowing, but also asks employed applicants for three salary slips in its FAQ. Confirm the documents for your chosen journey.'},
 hi:{sbi_kyc:'SBI के अनुसार पूर्ण KYC वाले मौजूदा ग्राहकों की जानकारी न बदली हो तो नया KYC नहीं चाहिए। बदली जानकारी के दस्तावेज़ और पहले दर्ज न होने पर PAN चाहिए।',title:'दस्तावेज़:',choose:'बैंकों की प्रकाशित दस्तावेज़ सूची',scope:'ज़रूरतें बैंक, आवेदक और ऋण प्रकार के अनुसार बदलती हैं। ये आधिकारिक स्रोतों पर आधारित उदाहरण हैं; अंतिम सूची बैंक से पुष्टि करें।',missing:'इस चयन के लिए सत्यापित सूची अभी उपलब्ध नहीं है।',all:'',salaried:'वेतनभोगी आवेदकों के लिए',self_employed:'स्वरोजगार आवेदकों के लिए',if_applicable:'जहाँ लागू हो',property_purpose:'संपत्ति और ऋण उद्देश्य पर निर्भर',construction:'निर्माण / विस्तार के लिए',overseas:'विदेश में पढ़ाई के लिए',used_vehicle:'पुराने वाहनों के लिए',salaried_personal:'वेतनभोगी व्यक्तिगत ऋण की प्रकाशित सूची',home_purpose:'संपत्ति दस्तावेज़ खरीद, निर्माण या टेकओवर पर निर्भर हैं।',digital_personal:'डिजिटल व्यक्तिगत ऋण प्रक्रिया',digital_conflict:'इस पृष्ठ पर पूर्व-स्वीकृत/KYC पूर्ण ग्राहकों के लिए पेपरलेस प्रक्रिया है, लेकिन FAQ में नौकरी करने वालों के लिए तीन वेतन पर्चियाँ भी माँगी हैं। अपनी प्रक्रिया के दस्तावेज़ बैंक से पुष्टि करें।'},
 kn:{sbi_kyc:'SBI ಪ್ರಕಾರ ಪೂರ್ಣ KYC ಇರುವ ಹಾಲಿ ಗ್ರಾಹಕರ ವಿವರ ಬದಲಾಗದಿದ್ದರೆ ಹೊಸ KYC ಬೇಡ. ಬದಲಾದ ವಿವರಗಳ ದಾಖಲೆಗಳು ಮತ್ತು ಮೊದಲು ದಾಖಲಿಸದಿದ್ದರೆ PAN ಬೇಕು.',title:'ಅಗತ್ಯ ದಾಖಲೆಗಳು:',choose:'ಬ್ಯಾಂಕುಗಳು ಪ್ರಕಟಿಸಿದ ದಾಖಲೆ ಪಟ್ಟಿಗಳು',scope:'ಅಗತ್ಯಗಳು ಬ್ಯಾಂಕ್, ಅರ್ಜಿದಾರ ಮತ್ತು ಸಾಲದ ಆಯ್ಕೆಯ ಪ್ರಕಾರ ಬದಲಾಗುತ್ತವೆ. ಇವು ಅಧಿಕೃತ ಮೂಲಗಳ ಉದಾಹರಣೆಗಳು; ಅಂತಿಮ ಪಟ್ಟಿಯನ್ನು ಬ್ಯಾಂಕಿನೊಂದಿಗೆ ದೃಢೀಕರಿಸಿ.',missing:'ಈ ಆಯ್ಕೆಗೆ ಪರಿಶೀಲಿತ ಪಟ್ಟಿ ಇನ್ನೂ ಲಭ್ಯವಿಲ್ಲ.',all:'',salaried:'ವೇತನದಾರ ಅರ್ಜಿದಾರರಿಗೆ',self_employed:'ಸ್ವಯಂ ಉದ್ಯೋಗಿಗಳಿಗೆ',if_applicable:'ಅನ್ವಯಿಸಿದರೆ',property_purpose:'ಆಸ್ತಿ ಮತ್ತು ಸಾಲದ ಉದ್ದೇಶವನ್ನು ಅವಲಂಬಿಸಿದೆ',construction:'ನಿರ್ಮಾಣ / ವಿಸ್ತರಣೆಗೆ',overseas:'ವಿದೇಶದ ಶಿಕ್ಷಣಕ್ಕಾಗಿ',used_vehicle:'ಬಳಸಿದ ವಾಹನಗಳಿಗೆ',salaried_personal:'ವೇತನದಾರರ ವೈಯಕ್ತಿಕ ಸಾಲದ ಪ್ರಕಟಿತ ಪಟ್ಟಿ',home_purpose:'ಆಸ್ತಿ ದಾಖಲೆಗಳು ಖರೀದಿ, ನಿರ್ಮಾಣ ಅಥವಾ ಸಾಲ ವರ್ಗಾವಣೆಯನ್ನು ಅವಲಂಬಿಸಿವೆ.',digital_personal:'ಡಿಜಿಟಲ್ ವೈಯಕ್ತಿಕ ಸಾಲದ ಪ್ರಕ್ರಿಯೆ',digital_conflict:'ಈ ಪುಟದಲ್ಲಿ ಪೂರ್ವ-ಅನುಮೋದಿತ/KYC ಪೂರ್ಣ ಗ್ರಾಹಕರಿಗೆ ಪೇಪರ್‌ಲೆಸ್ ಪ್ರಕ್ರಿಯೆಯಿದೆ; FAQ ನಲ್ಲಿ ಉದ್ಯೋಗಿಗಳಿಗೆ ಮೂರು ವೇತನ ಚೀಟಿಗಳನ್ನೂ ಕೇಳಲಾಗಿದೆ. ನಿಮ್ಮ ಪ್ರಕ್ರಿಯೆಗೆ ಬೇಕಿರುವ ದಾಖಲೆಗಳನ್ನು ಬ್ಯಾಂಕಿನೊಂದಿಗೆ ದೃಢೀಕರಿಸಿ.'}
};
export function Documents({data}:{data:any}){
 const {t,language}=useApp();const c=copy[language];const n=documentNotes[language];
 const [selected,setSelected]=useState('');const [open,setOpen]=useState(false);const [search,setSearch]=useState('');
 useEffect(()=>{setSelected('');setOpen(false);setSearch('');},[data]);
 const lists=data?.checklists||[];
 const choices=data?.products??lists.map((list:any)=>({id:list.id,lender:list.lender,product_name:'',checklist_ids:[list.id],sources:[list.source]}));
 const product=choices.find((choice:any)=>choice.id===selected)||choices[0];
 const selectedLists=lists.filter((list:any)=>product?.checklist_ids.includes(list.id));
 const condition=(name:string)=>n[name]||(c as Record<string,string>)[name]||'';
 const filtered=choices.filter((choice:any)=>(choice.lender+' '+choice.product_name).toLowerCase().includes(search.trim().toLowerCase()));
 return <View style={{gap:12}}><Text style={styles.heading}>{c.title} {t[categoryKeys[data.category as Category]]}</Text><Text style={styles.small}>{c.scope}</Text>
  <Text style={styles.label}>{n.choose}</Text>
  <Pressable accessibilityRole="button" accessibilityState={{expanded:open}} onPress={()=>setOpen(!open)} style={{padding:12,borderWidth:1,borderColor:'#B8CAEB',borderRadius:12,minHeight:48}}><Text style={styles.sub}>{product?`${product.lender} — ${product.product_name}`:n.choose} ▾</Text></Pressable>
  {open&&<View style={{gap:8}}><TextInput accessibilityLabel={n.search} placeholder={n.search} value={search} onChangeText={setSearch} style={styles.input}/><ScrollView style={{maxHeight:260}} nestedScrollEnabled keyboardShouldPersistTaps="handled">{filtered.map((choice:any)=><Pressable key={choice.id} accessibilityRole="button" accessibilityState={{selected:product?.id===choice.id}} onPress={()=>{setSelected(choice.id);setOpen(false);setSearch('');}} style={{padding:12,minHeight:48,borderBottomWidth:1,borderColor:'#E1E8F5'}}><Text style={styles.sub}>{choice.lender} — {choice.product_name}</Text><Text style={styles.small}>{choice.checklist_ids.length?n.published:n.unverified}</Text></Pressable>)}</ScrollView></View>}
  {!selectedLists.length?<><Text>{n.missing}</Text><Sources sources={product?.sources||[]}/></>:selectedLists.map((current:any)=><View key={current.id} style={{gap:10}}>
   <Text style={styles.label}>{current.lender}</Text><Text style={styles.small}>{n.partial}</Text>{condition(current.scope)&&<Text style={styles.small}>{condition(current.scope)}</Text>}
   {current.items.map((item:any)=><View key={item.id} style={{gap:3}}><Text style={styles.sub}>• {item.labels[language]||item.labels.en}</Text>{condition(item.condition)&&<Text style={styles.small}>{condition(item.condition)}</Text>}</View>)}
   {current.caveat&&<Text style={styles.small}>{condition(current.caveat)}</Text>}<Sources sources={[current.source]}/>
  </View>)}
 </View>;
}
