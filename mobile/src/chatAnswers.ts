import type {ProfileField} from './catalogue';

const words:Record<string,number>={zero:0,one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,eleven:11,twelve:12,thirteen:13,fourteen:14,fifteen:15,sixteen:16,seventeen:17,eighteen:18,nineteen:19,twenty:20,thirty:30,forty:40,fifty:50,sixty:60,seventy:70,eighty:80,ninety:90,
 'शून्य':0,'एक':1,'दो':2,'तीन':3,'चार':4,'पांच':5,'पाँच':5,'छह':6,'सात':7,'आठ':8,'नौ':9,'दस':10,'बीस':20,'तीस':30,'चालीस':40,'पचास':50,'साठ':60,
 'ಸೊನ್ನೆ':0,'ಒಂದು':1,'ಎರಡು':2,'ಮೂರು':3,'ನಾಲ್ಕು':4,'ಐದು':5,'ಆರು':6,'ಏಳು':7,'ಎಂಟು':8,'ಒಂಬತ್ತು':9,'ಹತ್ತು':10,'ಇಪ್ಪತ್ತು':20,'ಮೂವತ್ತು':30,'ನಲವತ್ತು':40,'ಐವತ್ತು':50,'ಅರವತ್ತು':60};
const aliases:Record<string,string[]>={
 corporate:['corporate','private','private employee','corporate / private','निजी','ಪ್ರೈವೇಟ್','ಖಾಸಗಿ'],government:['government','government employee','defence','सरकारी','ಸರ್ಕಾರಿ'],
 salaried:['salaried','salary','वेतनभोगी','ಸಂಬಳದ ಉದ್ಯೋಗಿ'],self_employed:['self_employed','self employed','self-employed','business','स्वरोजगार','व्यवसाय','ಸ್ವಯಂ ಉದ್ಯೋಗ','ವ್ಯಾಪಾರ'],
 new_car:['new_car','new car','नई कार','ಹೊಸ ಕಾರು'],used_car:['used_car','used car','old car','पुरानी कार','ಬಳಸಿದ ಕಾರು'],two_wheeler:['two_wheeler','two wheeler','two-wheeler','bike','दोपहिया वाहन','ದ್ವಿಚಕ್ರ ವಾಹನ']};

export function parseNumber(input:string){
 let value=input.toLowerCase().trim().replace(/[०-९]/g,c=>String(c.charCodeAt(0)-0x0966)).replace(/[೦-೯]/g,c=>String(c.charCodeAt(0)-0x0ce6)).replace(/[₹,]/g,'').replace(/\b(rupees|rupee|inr|years|year|months|month)\b|रुपये|रुपया|साल|वर्ष|महीने|ತಿಂಗಳು|ವರ್ಷ|ರೂಪಾಯಿ/gu,'').trim();
 if(!value)return NaN;
 if(/^\d+(?:\.\d+)?$/.test(value))return Number(value);
 const normalized=value.replace(/(\d)(?=[a-z\u0900-\u097f\u0c80-\u0cff])/g,'$1 ').replace(/-/g,' ').replace(/\b(lacs|lacs?|lakhs|crores|thousands)\b/g,m=>m.startsWith('lac')||m.startsWith('lakh')?'lakh':m.startsWith('crore')?'crore':'thousand');
 const tokens=normalized.split(/\s+/);let total=0,group=0,seen=false,lastNumber:number|null=null;
 for(const token of tokens){
  if(token==='and')continue;
  const num=/^\d+(?:\.\d+)?$/.test(token)?Number(token):words[token];
  if(num!==undefined){if(lastNumber!==null&&!(lastNumber>=20&&lastNumber%10===0&&num>0&&num<10))return NaN;group+=num;lastNumber=num;seen=true;continue;}
  const scale=({'hundred':100,'सौ':100,'ನೂರು':100,'thousand':1000,'k':1000,'हजार':1000,'हज़ार':1000,'ಸಾವಿರ':1000,'lakh':1e5,'लाख':1e5,'ಲಕ್ಷ':1e5,'crore':1e7,'करोड़':1e7,'ಕೋಟಿ':1e7} as Record<string,number>)[token];
  if(!scale||!seen)return NaN;
  if(scale===100)group*=scale;else{total+=group*scale;group=0;}
  lastNumber=null;
 }
 return seen?total+group:NaN;
}

export function parseChatAnswer(field:ProfileField,value:string):number|string|boolean{
 const text=value.trim().toLowerCase();
 if(field.type==='number'){const number=parseNumber(text);if(!Number.isFinite(number)||number<0)throw new Error('Invalid number');return number;}
 if(field.type==='boolean'){
  if(['true','yes','हाँ','हां','ಹೌದು'].includes(text))return true;
  if(['false','no','नहीं','ಇಲ್ಲ'].includes(text))return false;
  throw new Error('Invalid yes/no answer');
 }
 const choice=(field.options||[]).find(option=>option===text||aliases[option]?.includes(text));
 if(!choice)throw new Error('Invalid choice');return choice;
}
