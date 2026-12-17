import {Sources} from '../../src/Sources';
import {LoanTerms} from '../../src/LoanTerms';
import React,{useEffect,useState} from 'react';
import {Text,View} from 'react-native';
import {useLocalSearchParams} from 'expo-router';
import {request} from '../../src/api';
import {label} from '../../src/catalogue';
import {useApp} from '../../src/state';
import {Page,Card,Published,Busy,Failure,Notice,styles} from '../../src/ui';
export default function Details(){const {id}=useLocalSearchParams<{id:string}>();const {t,language}=useApp();const [data,setData]=useState<any>();const [error,setError]=useState(false);async function load(){setError(false);try{setData(await request('/products/'+id));}catch{setError(true);}}useEffect(()=>{load();},[id]);return <Page>{error?<Failure retry={load}/>:!data?<Busy/>:<><Text style={styles.title}>{data.product_name}</Text><Card><Text style={styles.heading}>{t.terms}</Text><Text style={styles.badge}>{label('repayment_type',language)}: {label(data.raw.repayment_type||'emi',language)}</Text><LoanTerms product={data.raw.product||data.terms}/>{data.raw.rules?<View style={{gap:12}}>{data.raw.rules.map((rule:any,index:number)=><View key={index}><Text style={styles.label}>{rule.label}</Text><Text selectable style={styles.sub}>{rule.evidence||rule.field}</Text>{rule.operator==='confirmation'&&<Text style={styles.small}>{t.conditional}</Text>}</View>)}</View>:<Published value={data.terms.eligibility}/>}<Published value={data.raw.eligibility_notes||data.raw.notes}/><Published value={Object.keys(data.raw.documents||{}).length?data.raw.documents:t.unknown}/></Card><Card><Text style={styles.heading}>{t.sources}</Text><Sources sources={data.sources}/><Published value={data.review_notes}/></Card><Notice/></>}</Page>;}
