import React,{useEffect,useState} from 'react';
import {Text,View,ScrollView,Pressable,Modal} from 'react-native';
import {useApp} from './state';
import {money} from './api';
import {Card,styles,Button,Page,Notice} from './ui';
import {explanations,criterionFields} from './explanations';
import {label,bankCopy} from './catalogue';
import {Sources} from './Sources';
import {LoanTerms} from './LoanTerms';
import {visibleResults} from './resultVisibility';
const copy={
 en:{eligible:'Potential loan matches',none:'No products match the available checks for these details. Review your amount, tenure and profile.',conditional:'Products needing lender confirmation',show:'Show conditional products',hide:'Hide conditional products',unavailable:'Estimate unavailable',details:'View match details',back:'Back to results',your:'Your details',bank:'Bank requirement / assessment',notProvided:'Not provided',matches:'How your profile matches'},
 hi:{eligible:'संभावित ऋण विकल्प',none:'आपकी जानकारी के लिए उपलब्ध शर्तों से कोई ऋण मेल नहीं खाता। राशि, अवधि और प्रोफ़ाइल जाँचें।',conditional:'बैंक की पुष्टि की आवश्यकता वाले ऋण',show:'सशर्त ऋण दिखाएँ',hide:'सशर्त ऋण छिपाएँ',unavailable:'अनुमान उपलब्ध नहीं',details:'मिलान का विवरण देखें',back:'परिणामों पर वापस जाएँ',your:'आपकी जानकारी',bank:'बैंक की शर्त / आकलन',notProvided:'जानकारी नहीं दी गई',matches:'आपकी प्रोफ़ाइल का मिलान'},
 kn:{eligible:'ಸಂಭಾವ್ಯ ಸಾಲದ ಆಯ್ಕೆಗಳು',none:'ಈ ವಿವರಗಳಿಗೆ ಲಭ್ಯವಿರುವ ಷರತ್ತುಗಳು ಹೊಂದುವುದಿಲ್ಲ. ಮೊತ್ತ, ಅವಧಿ ಮತ್ತು ಪ್ರೊಫೈಲ್ ಪರಿಶೀಲಿಸಿ.',conditional:'ಬ್ಯಾಂಕಿನ ದೃಢೀಕರಣ ಬೇಕಿರುವ ಸಾಲಗಳು',show:'ಷರತ್ತುಬದ್ಧ ಸಾಲಗಳನ್ನು ತೋರಿಸಿ',hide:'ಷರತ್ತುಬದ್ಧ ಸಾಲಗಳನ್ನು ಮರೆಮಾಡಿ',unavailable:'ಅಂದಾಜು ಲಭ್ಯವಿಲ್ಲ',details:'ಹೊಂದಾಣಿಕೆ ವಿವರ ನೋಡಿ',back:'ಫಲಿತಾಂಶಗಳಿಗೆ ಹಿಂತಿರುಗಿ',your:'ನಿಮ್ಮ ವಿವರ',bank:'ಬ್ಯಾಂಕಿನ ಷರತ್ತು / ಮೌಲ್ಯಮಾಪನ',notProvided:'ವಿವರ ನೀಡಿಲ್ಲ',matches:'ನಿಮ್ಮ ಪ್ರೊಫೈಲ್ ಹೇಗೆ ಹೊಂದುತ್ತದೆ'}
};
export function Results({data,comparison=false,submittedProfile}:{data:any[];comparison?:boolean;submittedProfile?:Record<string,any>}){
 const {t,language,profile}=useApp();const c=copy[language];const standard=explanations[language];
 const [limit,setLimit]=useState(6);
 const [opened,setOpened]=useState<{result:any;profile:Record<string,any>}|null>(null);
 useEffect(()=>{setLimit(6);setOpened(null);},[data]);
 const {candidates}=visibleResults(data);const r=opened?.result;
 function userValue(check:any){const field=check.field||criterionFields[check.name];const value=opened?.profile[field];if(value==null)return c.notProvided;if(field==='monthly_income'||field==='loan_amount')return money(value);if(typeof value==='boolean')return label(value?'yes':'no',language);return typeof value==='string'?label(value,language):String(value);}
 function list(rows:any[]){const cards=rows.slice(0,comparison?rows.length:limit).map(row=><Pressable key={row.product_id} accessibilityRole="button" accessibilityLabel={`${row.lender}: ${c.details}`} onPress={()=>setOpened({result:row,profile:{...(submittedProfile||profile)}})} style={comparison?{width:300,marginRight:14}:undefined}>
  <Card><Text style={styles.heading}>{row.lender}</Text><Text style={styles.small}>{row.product_name}</Text><Text style={styles.small}>{row.overall_status==='CONDITIONAL'?t.conditional:t.match}</Text>
   <Text style={styles.sub}>{t.monthly}: {row.cost?money(row.cost.monthly_emi):c.unavailable}</Text><Text style={styles.sub}>{t.interest}: {row.cost?money(row.cost.total_interest):c.unavailable}</Text><Text style={styles.sub}>{t.repayment}: {row.cost?money(row.cost.total_repayment):c.unavailable}</Text><Text style={styles.small}>{c.details} →</Text>
  </Card></Pressable>);
  return comparison?<ScrollView horizontal showsHorizontalScrollIndicator contentContainerStyle={{paddingBottom:12}}>{cards}</ScrollView>:<View style={{gap:12}}>{cards}{limit<rows.length&&<Button title={bankCopy[language].more} onPress={()=>setLimit(limit+6)}/>}</View>;
 }
 return <View style={{gap:16}}><Text style={styles.heading}>{c.eligible}: {candidates.length}</Text>{candidates.length?list(candidates):<Text style={styles.sub}>{c.none}</Text>}{candidates.length>0&&<Text style={styles.small}>{t.estimate}. {t.costNote}</Text>}
  <Modal visible={!!opened} animationType="slide" onRequestClose={()=>setOpened(null)}><Page><Button title={c.back} onPress={()=>setOpened(null)}/>{r&&<>
   <Text style={styles.title}>{r.lender}</Text><Text style={styles.sub}>{r.product_name}</Text><Text style={styles.badge}>{r.overall_status==='CONDITIONAL'?t.conditional:t.match}</Text>
   <Card><Text style={styles.heading}>{c.matches}</Text>{r.checks.map((check:any,index:number)=><View key={index} style={{gap:5,borderTopWidth:1,borderColor:'#E5EBF4',paddingTop:10}}><Text style={[styles.label,{color:check.status==='FAIL'?'#A52B33':check.status==='PASS'?'#187550':'#765C23'}]}>{check.name}</Text>{(check.field||criterionFields[check.name])&&<Text style={styles.sub}>{c.your}: {userValue(check)}</Text>}<Text style={styles.small}>{c.bank}: {check.explanation}</Text><Text style={styles.sub}>{standard[check.status]}</Text></View>)}</Card>
   <Card><Text style={styles.heading}>{t.terms}</Text><LoanTerms product={r.published_product||{...r.terms,processing_fee:r.processing_fee?.published}}/>{r.cost&&<><Text style={styles.sub}>{t.monthly}: {money(r.cost.monthly_emi)}</Text><Text style={styles.sub}>{t.interest}: {money(r.cost.total_interest)}</Text><Text style={styles.sub}>{t.repayment}: {money(r.cost.total_repayment)}</Text><Text style={styles.small}>{r.cost.annual_rate}% · {t.estimate}</Text></>}{r.processing_fee?.published_fee_cap_scenario!=null&&<Text style={styles.small}>{standard.feeScenario}: {money(r.processing_fee.published_fee_cap_scenario)}</Text>}<Text style={styles.small}>{r.ranking_explanation||standard.ranking}</Text><Text style={styles.small}>{t.costNote}</Text></Card>
   <Card><Text style={styles.heading}>{t.sources}</Text><Sources sources={r.sources}/></Card><Notice/>
  </>}</Page></Modal>
 </View>;
}
