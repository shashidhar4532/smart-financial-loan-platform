import React from 'react';
import {Text,View} from 'react-native';
import {useApp} from './state';
import {money} from './api';
import {styles} from './ui';

const copy={
 en:{missing:'Not yet collected from official sources',min:'Minimum',max:'Maximum',from:'Published starting rate',months:'months',fee:'Processing fee',rate:'Interest rate',amount:'Loan amount',tenure:'Repayment tenure',conditions:'Conditions',estimate:'Published information; actual quote may differ',tax:'Taxes and other charges may apply',partial:'Some limits still need lender confirmation'},
 hi:{missing:'आधिकारिक स्रोतों से अभी एकत्र नहीं किया गया',min:'न्यूनतम',max:'अधिकतम',from:'प्रकाशित शुरुआती दर',months:'महीने',fee:'प्रोसेसिंग शुल्क',rate:'ब्याज दर',amount:'ऋण राशि',tenure:'पुनर्भुगतान अवधि',conditions:'शर्तें',estimate:'प्रकाशित जानकारी; वास्तविक प्रस्ताव अलग हो सकता है',tax:'कर और अन्य शुल्क लागू हो सकते हैं',partial:'कुछ सीमाओं की बैंक से पुष्टि आवश्यक है'},
 kn:{missing:'ಅಧಿಕೃತ ಮೂಲಗಳಿಂದ ಇನ್ನೂ ಸಂಗ್ರಹಿಸಿಲ್ಲ',min:'ಕನಿಷ್ಠ',max:'ಗರಿಷ್ಠ',from:'ಪ್ರಕಟಿತ ಆರಂಭಿಕ ದರ',months:'ತಿಂಗಳು',fee:'ಪ್ರಕ್ರಿಯೆ ಶುಲ್ಕ',rate:'ಬಡ್ಡಿ ದರ',amount:'ಸಾಲದ ಮೊತ್ತ',tenure:'ಮರುಪಾವತಿ ಅವಧಿ',conditions:'ಷರತ್ತುಗಳು',estimate:'ಪ್ರಕಟಿತ ಮಾಹಿತಿ; ನಿಜವಾದ ಕೊಡುಗೆ ಬದಲಾಗಬಹುದು',tax:'ತೆರಿಗೆ ಮತ್ತು ಇತರ ಶುಲ್ಕಗಳು ಅನ್ವಯಿಸಬಹುದು',partial:'ಕೆಲವು ಮಿತಿಗಳನ್ನು ಬ್ಯಾಂಕಿನೊಂದಿಗೆ ದೃಢೀಕರಿಸಬೇಕು'}
};

export function LoanTerms({product,compact=false}:{product:any;compact?:boolean}){
 const {language}=useApp();const c=copy[language];const p=product||{};
 const amount=p.loan_amount||{},tenure=p.tenure||{},rate=p.interest_rate||{},fee=p.processing_fee||{};
 const low=rate.starting_rate??rate.min,high=rate.maximum_rate??rate.max;
 const amountText=[amount.min!=null?`${c.min}: ${money(amount.min)}`:null,amount.max!=null?`${c.max}: ${money(amount.max)}`:null].filter(Boolean).join(' · ');
 const minMonths=tenure.min_months??tenure.min,maxMonths=tenure.max_months??tenure.max;
 const tenureText=[minMonths!=null?`${c.min}: ${minMonths} ${c.months}`:null,maxMonths!=null?`${c.max}: ${maxMonths} ${c.months}`:null].filter(Boolean).join(' · ');
 const rateText=low!=null?(high!=null&&high!==low?`${low}%–${high}% p.a.`:`${c.from}: ${low}% p.a.`)+(rate.rate_type&&rate.rate_type!=='unknown'?` · ${rate.rate_type}`:''):rate.benchmark_formula||'';
 const feeText=[fee.fixed_amount!=null?money(fee.fixed_amount):null,fee.percentage!=null?`${fee.fee_type==='up_to'?'≤ ':''}${fee.percentage}%`:null,fee.minimum_amount!=null?`${c.min}: ${money(fee.minimum_amount)}`:null,fee.maximum_amount!=null?`${c.max}: ${money(fee.maximum_amount)}`:null].filter(Boolean).join(' · ');
 return <View style={{gap:12}}>{[
  [c.rate,rateText,rate], [c.amount,amountText,amount], [c.tenure,tenureText,tenure], [c.fee,feeText,fee]
 ].map(([title,value,details]:any)=><View key={title} style={{gap:3}}><Text style={styles.label}>{title}</Text><Text selectable style={styles.sub}>{value||details.original_text||c.missing}</Text>{!compact&&<>{details.conditions&&<Text selectable style={styles.small}>{c.conditions}: {details.conditions}</Text>}{details.original_text&&value&&<Text selectable style={styles.small}>{details.original_text}</Text>}{details.status==='partially_collected'&&<Text style={styles.small}>{c.partial}</Text>}</>}</View>)}<Text style={styles.small}>{c.estimate}. {c.tax}.</Text></View>;
}
