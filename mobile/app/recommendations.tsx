import React from 'react';
import {Redirect} from 'expo-router';
export default function Recommendations(){return <Redirect href={{pathname:'/eligibility',params:{mode:'recommendations'}}}/>;}
