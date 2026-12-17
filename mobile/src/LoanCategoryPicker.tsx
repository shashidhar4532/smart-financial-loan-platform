import React,{useState} from 'react';
import {Modal,Text,View,Pressable} from 'react-native';
import {useApp} from './state';
import {Category,categoryKeys,label} from './catalogue';
import {Page,Button,styles} from './ui';

export function LoanCategoryPicker({disabled=false}:{disabled?:boolean}){
 const {t,language,category,setCategory}=useApp();const [open,setOpen]=useState(false);
 return <View style={{gap:8}}><Text style={styles.label}>{label('category',language)}</Text>
  <Pressable accessibilityRole="button" accessibilityLabel={label('category',language)} accessibilityState={{expanded:open,disabled}} disabled={disabled} onPress={()=>setOpen(true)} style={[styles.input,{flexDirection:'row',justifyContent:'space-between',alignItems:'center',opacity:disabled?0.5:1}]}><Text style={styles.sub}>{t[categoryKeys[category]]}</Text><Text>▼</Text></Pressable>
  <Modal visible={open} animationType="slide" onRequestClose={()=>setOpen(false)}><Page><Text style={styles.title}>{label('category',language)}</Text>
   {(Object.keys(categoryKeys) as Category[]).map(value=><Button key={value} title={(value===category?'✓ ':'')+t[categoryKeys[value]]} onPress={()=>{setOpen(false);setCategory(value);}}/>)}
   <Button title={language==='hi'?'बंद करें':language==='kn'?'ಮುಚ್ಚಿ':'Close'} onPress={()=>setOpen(false)}/>
  </Page></Modal>
 </View>;
}
