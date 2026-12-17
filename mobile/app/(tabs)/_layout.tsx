import {useSafeAreaInsets} from 'react-native-safe-area-context';
import React from 'react';
import {Tabs} from 'expo-router';
import {Text} from 'react-native';
import {useApp} from '../../src/state';
export default function Layout(){const {t}=useApp();const insets=useSafeAreaInsets();const bottomPadding=Math.max(insets.bottom,10);return <Tabs screenOptions={{tabBarActiveTintColor:'#123EA5',headerStyle:{backgroundColor:'#123EA5'},headerTintColor:'white',tabBarHideOnKeyboard:true,tabBarLabelStyle:{fontSize:11,lineHeight:16},tabBarStyle:{height:60+bottomPadding,paddingTop:6,paddingBottom:bottomPadding}}}>{(['index','loans','chat','settings'] as const).map((name,i)=><Tabs.Screen key={name} name={name} options={{title:[t.home,t.loans,t.chat,t.settings][i],tabBarIcon:({color})=><Text style={{color,fontSize:22}}>{['⌂','▤','◉','⚙'][i]}</Text>}}/>)}</Tabs>;}
