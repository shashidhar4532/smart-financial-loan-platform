import React,{useEffect,useState} from 'react';
import Constants from 'expo-constants';
import * as Speech from 'expo-speech';
import {Text,View,Platform} from 'react-native';
import {useApp} from './state';
import {Button,styles} from './ui';
import {chatCopy} from './chatCopy';
const locales={en:'en-IN',hi:'hi-IN',kn:'kn-IN'};
function NativeVoice({onText,disabled}:{onText:(v:string)=>void;disabled:boolean}){
 const {ExpoSpeechRecognitionModule:module,useSpeechRecognitionEvent}=require('expo-speech-recognition') as typeof import('expo-speech-recognition');
 const {t,language}=useApp();const c=chatCopy[language];const [error,setError]=useState('');const [listening,setListening]=useState(false);
 useSpeechRecognitionEvent('result',event=>{if(event.isFinal&&event.results[0])onText(event.results[0].transcript);});
 useSpeechRecognitionEvent('end',()=>setListening(false));
 useSpeechRecognitionEvent('error',()=>{setListening(false);setError(c.speechError);});
 useEffect(()=>()=>{module.abort();},[language]);
 async function start(){setError('');try{const permission=await module.requestPermissionsAsync();if(!permission.granted){setError(t.voiceDenied);return;}if(!module.isRecognitionAvailable()){setError(c.speechError);return;}await Speech.stop();module.start({lang:locales[language],interimResults:false});setListening(true);}catch{setError(c.speechError);}}
 return <View style={{gap:8}}><Button disabled={disabled&&!listening} title={listening?t.stop:t.listen} onPress={()=>{if(listening)module.stop();else start();}}/>{!!error&&<Text style={styles.error}>{error}</Text>}</View>;
}
export function Voice({text,onText,autoSpeak=false,disabled=false}:{text:string;onText?:(v:string)=>void;autoSpeak?:boolean;disabled?:boolean}){
 const {t,language}=useApp();const c=chatCopy[language];const [error,setError]=useState('');const [speaking,setSpeaking]=useState(false);
 async function speak(isActive=()=>true){setError('');try{await Speech.stop();const voices=await Speech.getAvailableVoicesAsync();if(!isActive())return;const voice=voices.find(v=>v.language.toLowerCase()===locales[language].toLowerCase())||voices.find(v=>v.language.toLowerCase().startsWith(language));if(!voice){setError(c.voiceMissing);return;}Speech.speak(text,{language:locales[language],voice:voice.identifier,onStart:()=>setSpeaking(true),onDone:()=>setSpeaking(false),onStopped:()=>setSpeaking(false),onError:()=>{setSpeaking(false);setError(c.speechError);}});}catch{if(isActive())setError(c.speechError);}}
 useEffect(()=>{let active=true;setSpeaking(false);if(autoSpeak&&text)speak(()=>active);return ()=>{active=false;Speech.stop().catch(()=>{});};},[text,language,autoSpeak]);
 const expoGo=Constants.appOwnership==='expo'||Constants.executionEnvironment==='storeClient';
 return <View style={{gap:10}}><Button title={speaking?c.stopSpeech:t.speak} disabled={disabled} onPress={()=>{if(speaking){Speech.stop().catch(()=>setError(c.speechError));setSpeaking(false);}else speak();}}/>{onText&&(expoGo||Platform.OS==='web'?<Text style={styles.small}>{c.voiceTyping}</Text>:<NativeVoice onText={onText} disabled={disabled}/>)}{!!error&&<Text style={styles.error}>{error}</Text>}</View>;
}
