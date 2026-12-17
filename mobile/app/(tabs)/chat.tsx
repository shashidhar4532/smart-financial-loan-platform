import {Documents} from '../../src/Documents';
﻿import React,{useEffect,useRef,useState} from 'react';
import {Text,View,ScrollView,TextInput,Pressable,KeyboardAvoidingView,Platform,ActivityIndicator,Switch,StyleSheet,Modal} from 'react-native';
import {router} from 'expo-router';
import {useSafeAreaInsets} from 'react-native-safe-area-context';
import {useApp} from '../../src/state';
import {Category,ProfileField,categoryKeys,label} from '../../src/catalogue';
import {request,money} from '../../src/api';
import {Results} from '../../src/results';
import {visibleResults} from '../../src/resultVisibility';
import {Voice} from '../../src/Voice';
import {LoanCategoryPicker} from '../../src/LoanCategoryPicker';
import {parseChatAnswer} from '../../src/chatAnswers';
import {chatCopy,chatPrompt} from '../../src/chatCopy';
import {supportCopy,supportIntent,requestedLoanCategory} from '../../src/supportChat';
import {Page,Card,Button,Notice,styles} from '../../src/ui';
type Message={id:number;role:'bot'|'user';kind:'welcome'|'question'|'answer'|'support'|'results'|'error'|'documents'|'documents_error';documents?:any;documentCategory?:Category;field?:string;value?:any;skipped?:boolean;support?:keyof typeof supportCopy.en};
export default function Chat(){
 const {t,language,setLanguage,category,setCategory,setProfile}=useApp();const c=supportCopy[language];const speech=chatCopy[language];const insets=useSafeAreaInsets();
 const [profile,setLocalProfile]=useState<Record<string,any>>({});const [next,setNext]=useState<ProfileField>();const [answer,setAnswer]=useState('');
 const [messages,setMessages]=useState<Message[]>([]);const [data,setData]=useState<any[]>();const [busy,setBusy]=useState(false);const [failed,setFailed]=useState(false);
 const [skipped,setSkipped]=useState<string[]>([]);const [options,setOptions]=useState(false);const [voice,setVoice]=useState(false);const [autoSpeak,setAutoSpeak]=useState(false);const [showResults,setShowResults]=useState(false);
 const generation=useRef(0);const counter=useRef(0);const scroll=useRef<ScrollView>(null);const pending=useRef<{profile:Record<string,any>;skipped:string[]}|undefined>(undefined);
 function add(message:Omit<Message,'id'>){setMessages(old=>[...old,{...message,id:++counter.current}]);}
 function messageText(m:Message):string{
  if(m.kind==='welcome')return c.welcome;
  if(m.kind==='question')return chatPrompt(m.field!,language);
  if(m.kind==='support')return c[m.support||'helpReply'];
  if(m.kind==='results')return speech.ready;
  if(m.kind==='error'||m.kind==='documents_error')return c.connection;
  if(m.kind==='documents'){const list=m.documents?.checklists?.[0];return c.documents+': '+t[categoryKeys[m.documents.category as Category]]+(list?' — '+list.lender+'. '+list.items.map((item:any)=>item.labels[language]||item.labels.en).join('. '):'');}
  if(m.skipped)return label('skip',language);
  if(typeof m.value==='boolean')return label(m.value?'yes':'no',language);
  if(m.field==='loan_amount'||m.field==='monthly_income')return money(m.value);
  return typeof m.value==='string'?label(m.value,language):String(m.value);
 }
 async function advance(updated:Record<string,any>,skip:string[],token:number){pending.current={profile:updated,skipped:skip};setBusy(true);setFailed(false);
  try{const response=await request('/chat',{profile:updated,category,language,skipped_fields:skip});if(token!==generation.current)return;
   setLocalProfile(updated);setProfile(updated);setSkipped(skip);setNext(response.field);setAnswer('');setData(response.results);
   if(response.field)add({role:'bot',kind:'question',field:response.field.name});else add({role:'bot',kind:'results'});
  }catch{if(token===generation.current){setFailed(true);add({role:'bot',kind:'error'});}}
  finally{if(token===generation.current)setBusy(false);}
 }
 function reset(){const token=++generation.current;setMessages([{id:++counter.current,role:'bot',kind:'welcome'}]);setData(undefined);setShowResults(false);setNext(undefined);setLocalProfile({});setSkipped([]);setAnswer('');advance({},[],token);}
 useEffect(()=>{reset();return ()=>{generation.current++;};},[category]);
 async function showDocuments(requested:Category=category){const token=generation.current;setBusy(true);
  try{const response=await request('/documents?category='+requested);if(token===generation.current)add({role:'bot',kind:'documents',documents:response,documentCategory:requested});}
  catch{if(token===generation.current)add({role:'bot',kind:'documents_error',documentCategory:requested});}
  finally{if(token===generation.current)setBusy(false);}
 }
 function repeatQuestion(){if(next)add({role:'bot',kind:'question',field:next.name});}
 function send(value=answer,skip=false){if(busy||failed)return;const text=value.trim();if(!skip&&!text)return;setAnswer('');
  const intent=skip?null:supportIntent(text);
  if(intent){add({role:'user',kind:'answer',value:text});
   if(intent==='restart'){reset();return;}
   if(intent==='emi'){router.push('/emi');return;}
   if(intent==='documents'){showDocuments(requestedLoanCategory(text)||category);return;}
   if(['personal','home','education','vehicle','gold'].includes(intent)){if(intent!==category)setCategory(intent as Category);else repeatQuestion();return;}
   if(intent==='start'){if(next)repeatQuestion();else reset();return;}
   add({role:'bot',kind:'support',support:intent==='approval'?'approvalReply':intent==='hello'?'hello':'helpReply'});repeatQuestion();return;
  }
  if(!next){add({role:'user',kind:'answer',value:text});add({role:'bot',kind:'support',support:'unknown'});return;}
  let parsed:any;try{if(!skip)parsed=parseChatAnswer(next,text);}catch{add({role:'user',kind:'answer',value:text});add({role:'bot',kind:'support',support:'invalid'});return;}
  const field=next;add({role:'user',kind:'answer',field:field.name,value:parsed,skipped:skip});
  advance(skip?profile:{...profile,[field.name]:parsed},skip?[...skipped,field.name]:skipped,generation.current);
 }
 const lastBot=[...messages].reverse().find(m=>m.role==='bot');const spoken=lastBot?messageText(lastBot):c.welcome;
 const choices=next?.type==='boolean'?['true','false']:next?.type==='choice'?next.options||[]:next?.name==='loan_amount'?['100000','500000','1000000']:next?.name==='loan_tenure_months'?['12','24','36','60']:[];
 const quick=(title:string,onPress:()=>void,key=title)=><Pressable key={key} accessibilityRole="button" disabled={busy||failed} onPress={onPress} style={[chat.chip,{opacity:busy||failed?0.5:1}]}><Text style={chat.chipText}>{title}</Text></Pressable>;
 return <KeyboardAvoidingView style={chat.screen} behavior={Platform.OS==='ios'?'padding':'height'} keyboardVerticalOffset={Platform.OS==='ios'?96:0}>
  <View style={chat.header}><View style={chat.avatar}><Text style={{color:'white',fontWeight:'800'}}>SL</Text></View><View style={{flex:1}}><Text style={styles.label}>{c.agent}</Text><Text style={styles.small}>{c.automated} · {t[categoryKeys[category]]}</Text></View><Pressable accessibilityRole="button" onPress={()=>setOptions(!options)} style={chat.smallButton}><Text style={chat.chipText}>{c.options}</Text></Pressable></View>
  {options&&<View style={chat.options}><View style={styles.row}>{(['en','kn','hi'] as const).map((value,index)=>quick((language===value?'✓ ':'')+['English','ಕನ್ನಡ','हिन्दी'][index],()=>setLanguage(value),value))}</View><LoanCategoryPicker disabled={busy}/><View style={styles.row}><Text style={styles.small}>{speech.auto}</Text><Switch accessibilityLabel={speech.auto} value={autoSpeak} onValueChange={setAutoSpeak}/></View><View style={styles.row}>{quick(t.reset,reset)}{quick(c.close,()=>setOptions(false))}</View></View>}
  <ScrollView ref={scroll} style={{flex:1}} contentContainerStyle={{padding:14,paddingLeft:14+insets.left,paddingRight:14+insets.right,gap:12}} keyboardShouldPersistTaps="handled" onContentSizeChange={()=>scroll.current?.scrollToEnd({animated:true})}>
   {messages.map(m=><View key={m.id} style={[chat.bubble,m.role==='user'?chat.userBubble:chat.botBubble]}>{m.kind==='documents'?<Documents data={m.documents}/>:<Text selectable style={[chat.message,m.role==='user'&&{color:'white'}]}>{messageText(m)}</Text>}{m.kind==='documents_error'&&<Button title={c.retry} onPress={()=>showDocuments(m.documentCategory||category)}/>}{m.kind==='results'&&data&&<Button title={`${t.result} (${visibleResults(data).candidates.length})`} onPress={()=>setShowResults(true)}/>}</View>)}
   {busy&&<View accessibilityLiveRegion="polite" style={[chat.bubble,chat.botBubble,{flexDirection:'row',gap:10}]}><ActivityIndicator color="#164BC4"/><Text style={styles.small}>{c.typing}</Text></View>}
   {failed&&<Button title={c.retry} onPress={()=>{if(pending.current)advance(pending.current.profile,pending.current.skipped,generation.current);}}/>}
   {!busy&&!failed&&<View style={styles.row}>{quick(c.find,()=>send(c.find))}{quick(c.emi,()=>send(c.emi))}{quick(c.documents,()=>send(c.documents))}</View>}
  </ScrollView>
  <View style={chat.composer}>{!busy&&!failed&&next&&<ScrollView horizontal keyboardShouldPersistTaps="handled" showsHorizontalScrollIndicator={false} contentContainerStyle={{gap:8,paddingBottom:8}}>{choices.map(value=>quick(next.type==='boolean'?label(value==='true'?'yes':'no',language):next.type==='choice'?label(value,language):next.name==='loan_amount'?money(Number(value)):value,()=>send(value),value))}{!next.required&&quick(label('skip',language),()=>send('',true))}</ScrollView>}
   {(voice||autoSpeak)&&<View style={{maxHeight:180}}><ScrollView keyboardShouldPersistTaps="handled"><Voice text={spoken} onText={setAnswer} autoSpeak={autoSpeak} disabled={busy}/></ScrollView></View>}
   <View style={{flexDirection:'row',alignItems:'flex-end',gap:8}}><TextInput accessibilityLabel={t.answer} placeholder={c.placeholder} value={answer} onChangeText={setAnswer} multiline style={chat.input} editable={!busy&&!failed}/><Pressable accessibilityRole="button" disabled={busy||failed||!answer.trim()} accessibilityLabel={t.send} onPress={()=>send()} style={[chat.send,{opacity:busy||failed||!answer.trim()?0.45:1}]}><Text style={{color:'white',fontSize:22}}>➤</Text></Pressable></View>
   <Pressable accessibilityRole="button" onPress={()=>setVoice(!voice)} style={chat.voiceToggle}><Text style={styles.small}>{c.voice} {voice?'▴':'▾'}</Text></Pressable>
  </View>
  <Modal visible={showResults} animationType="slide" onRequestClose={()=>setShowResults(false)}><Page><Button title={language==='hi'?'चैट पर वापस जाएँ':language==='kn'?'ಚಾಟ್‌ಗೆ ಹಿಂತಿರುಗಿ':'Back to chat'} onPress={()=>setShowResults(false)}/>{data&&<Results data={data} submittedProfile={profile}/>}<Notice/></Page></Modal>
 </KeyboardAvoidingView>;
}
const chat=StyleSheet.create({screen:{flex:1,backgroundColor:'#F1F5FB'},header:{flexDirection:'row',alignItems:'center',gap:10,padding:12,backgroundColor:'white',borderBottomWidth:1,borderColor:'#E0E7F2'},avatar:{width:38,height:38,borderRadius:19,backgroundColor:'#164BC4',alignItems:'center',justifyContent:'center'},smallButton:{padding:10},options:{padding:12,gap:10,backgroundColor:'white',borderBottomWidth:1,borderColor:'#E0E7F2'},bubble:{padding:14,borderRadius:18,gap:10,maxWidth:'88%'},botBubble:{alignSelf:'flex-start',backgroundColor:'white',borderBottomLeftRadius:4,borderWidth:1,borderColor:'#E0E7F2'},userBubble:{alignSelf:'flex-end',backgroundColor:'#164BC4',borderBottomRightRadius:4},message:{fontSize:15,lineHeight:23,color:'#172C53'},chip:{paddingHorizontal:13,paddingVertical:10,borderRadius:18,borderWidth:1,borderColor:'#B8CAEB',backgroundColor:'white',minHeight:42,justifyContent:'center'},chipText:{fontSize:13,fontWeight:'600',color:'#164BC4'},composer:{backgroundColor:'white',paddingHorizontal:12,paddingTop:10,paddingBottom:8,borderTopWidth:1,borderColor:'#DCE5F2'},input:{flex:1,minHeight:48,maxHeight:112,padding:12,borderWidth:1,borderColor:'#BAC8DF',borderRadius:22,fontSize:15,color:'#172C53'},send:{width:48,height:48,borderRadius:24,backgroundColor:'#164BC4',alignItems:'center',justifyContent:'center'},voiceToggle:{paddingVertical:6,alignItems:'center'}});
