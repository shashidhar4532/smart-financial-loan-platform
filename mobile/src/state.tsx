import React,{createContext,useContext,useState} from 'react';
import {View} from 'react-native';
import {dictionaries,Language} from './i18n';
import {Category} from './catalogue';
type State={language:Language;setLanguage:(v:Language)=>void;profile:Record<string,any>;setProfile:(v:Record<string,any>)=>void;selected:string[];setSelected:(v:string[])=>void;clearSession:()=>void;category:Category;setCategory:(v:Category)=>void};
const Context=createContext<State>(null!);
export function Provider({children}:{children:React.ReactNode}) {
 const [language,setLanguage]=useState<Language>('en');const [profile,setProfile]=useState<Record<string,any>>({});const [selected,setSelected]=useState<string[]>([]);
 const [epoch,setEpoch]=useState(0);
 const [category,updateCategory]=useState<Category>('personal');
 function setCategory(value:Category){if(value!==category){updateCategory(value);setSelected([]);setProfile({});}}
 function clearSession(){setProfile({});setSelected([]);setEpoch(v=>v+1);}
 return <Context.Provider value={{language,setLanguage,profile,setProfile,selected,setSelected,clearSession,category,setCategory}}><View key={epoch} style={{flex:1}}>{children}</View></Context.Provider>;
}
export function useApp(){const state=useContext(Context);return {...state,t:dictionaries[state.language]};}
