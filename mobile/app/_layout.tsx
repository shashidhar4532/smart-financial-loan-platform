import React,{useEffect} from 'react';
import {Stack} from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import {Provider} from '../src/state';
SplashScreen.preventAutoHideAsync().catch(()=>{});
export default function Layout(){useEffect(()=>{SplashScreen.hideAsync().catch(()=>{});},[]);return <Provider><Stack screenOptions={{navigationBarHidden:true,headerStyle:{backgroundColor:'#123EA5'},headerTintColor:'#fff',headerTitle:'Smart Loans'}}><Stack.Screen name="(tabs)" options={{headerShown:false}}/></Stack></Provider>;}
