import React,{useEffect,useState} from 'react';
import {Text,View,Pressable,StyleSheet} from 'react-native';
import {router} from 'expo-router';
import {useApp} from '../../src/state';
import {request} from '../../src/api';
import {Category,categoryKeys} from '../../src/catalogue';
import {approvalResearchLabel} from '../../src/ranking';
import {Page,Busy,Failure,Notice,styles} from '../../src/ui';

const copy={
 en:{tools:'What would you like to do?',highlights:'At a glance',categories:'Explore loan types',banks:'Banks',products:'Loan products',types:'Loan types',intro:'Explore loans. Compare your options.'},
 hi:{tools:'आप क्या करना चाहेंगे?',highlights:'एक नज़र में',categories:'ऋण प्रकार देखें',banks:'बैंक',products:'ऋण उत्पाद',types:'ऋण प्रकार',intro:'ऋण देखें। अपने विकल्पों की तुलना करें।'},
 kn:{tools:'ನೀವು ಏನು ಮಾಡಲು ಬಯಸುತ್ತೀರಿ?',highlights:'ಒಂದು ನೋಟದಲ್ಲಿ',categories:'ಸಾಲದ ವಿಧಗಳನ್ನು ನೋಡಿ',banks:'ಬ್ಯಾಂಕುಗಳು',products:'ಸಾಲದ ಉತ್ಪನ್ನಗಳು',types:'ಸಾಲದ ವಿಧಗಳು',intro:'ಸಾಲಗಳನ್ನು ನೋಡಿ. ನಿಮ್ಮ ಆಯ್ಕೆಗಳನ್ನು ಹೋಲಿಸಿ.'}
};
const categoryIcons:Record<Category,string>={personal:'₹',home:'⌂',education:'▤',vehicle:'↗',gold:'◇'};

export default function Home(){
 const {t,language,setCategory}=useApp();const c=copy[language];
 const [categories,setCategories]=useState<any[]>([]);const [error,setError]=useState(false);const [busy,setBusy]=useState(true);
 async function load(){setBusy(true);setError(false);try{setCategories(await request('/categories'));}catch{setError(true);}finally{setBusy(false);}}
 useEffect(()=>{load();},[]);
 const actions=[
  {path:'/emi',title:t.emi,icon:'₹'},
  {path:'/eligibility',title:t.eligibility,icon:'✓'},
  {path:'/chat',title:t.chat,icon:'···'},
  {path:'/compare',title:t.compare,icon:'⇄'},
  {path:'/recommendations',title:t.recommendations,icon:'☆'},
  {path:'/approval-lab',title:approvalResearchLabel[language],icon:'%'}
 ] as const;
 const banks=new Set(categories.flatMap(category=>category.lenders||[])).size;
 const products=categories.reduce((total,category)=>total+category.product_count,0);
 return <Page>
  <View style={{gap:5}}><Text style={home.brand}>SMART LOANS</Text><Text style={styles.title}>{t.welcome}</Text><Text style={styles.sub}>{c.intro}</Text></View>
  <Text style={styles.heading}>{c.tools}</Text>
  <View style={home.grid}>{actions.map(action=><Pressable key={action.path} accessibilityRole="button" onPress={()=>router.push(action.path)} style={({pressed})=>[home.action,pressed&&home.pressed]}>
   <View style={home.icon}><Text accessible={false} style={home.iconText}>{action.icon}</Text></View><Text style={home.actionTitle}>{action.title}</Text>
  </Pressable>)}</View>
  <Text style={styles.heading}>{c.highlights}</Text>
  {busy?<Busy/>:error?<Failure retry={load}/>:<View style={home.highlights}>{[{value:banks,label:c.banks},{value:categories.length,label:c.types},{value:products,label:c.products}].map(item=><View key={item.label} style={home.stat}><Text style={home.statValue}>{item.value}</Text><Text style={home.statLabel}>{item.label}</Text></View>)}</View>}
  <Text style={styles.heading}>{c.categories}</Text>
  <View style={home.grid}>{categories.map(category=><Pressable key={category.id} accessibilityRole="button" accessibilityState={{disabled:!category.available}} disabled={!category.available} onPress={()=>{setCategory(category.id);router.push('/loans');}} style={({pressed})=>[home.category,pressed&&home.pressed]}>
   <Text accessible={false} style={home.categoryIcon}>{categoryIcons[category.id as Category]}</Text><View style={{flex:1,gap:4}}><Text style={home.actionTitle}>{t[categoryKeys[category.id as Category]]}</Text>{!category.available&&<Text style={styles.small}>{t.soon}</Text>}</View><Text accessible={false} style={home.arrow}>›</Text>
  </Pressable>)}</View>
  <Notice/>
 </Page>;
}

const home=StyleSheet.create({
 brand:{fontSize:12,fontWeight:'800',letterSpacing:1.5,color:'#164BC4'},
 grid:{flexDirection:'row',flexWrap:'wrap',gap:12},
 action:{flexBasis:'46%',flexGrow:1,backgroundColor:'white',borderRadius:18,padding:16,minHeight:112,borderWidth:1,borderColor:'#E0E7F2',gap:9},
 pressed:{backgroundColor:'#E7EEFF'},
 icon:{height:34,width:38,borderRadius:10,backgroundColor:'#EAF0FF',alignItems:'center',justifyContent:'center'},
 iconText:{color:'#164BC4',fontSize:25,fontWeight:'700'},
 actionTitle:{fontSize:15,fontWeight:'700',color:'#172C53',lineHeight:22,flexShrink:1},
 highlights:{flexDirection:'row',backgroundColor:'#EAF0FF',borderRadius:18,paddingVertical:18},
 stat:{flex:1,alignItems:'center',gap:4,paddingHorizontal:5},
 statValue:{fontSize:26,fontWeight:'800',color:'#123EA5'},
 statLabel:{fontSize:12,textAlign:'center',lineHeight:18,color:'#435B80'},
 category:{flexBasis:'46%',flexGrow:1,flexDirection:'row',alignItems:'center',gap:10,minHeight:78,padding:14,borderRadius:16,backgroundColor:'white',borderWidth:1,borderColor:'#E0E7F2'},
 categoryIcon:{fontSize:24,color:'#164BC4',width:24,textAlign:'center'},
 arrow:{fontSize:25,color:'#8394AF'}
});
