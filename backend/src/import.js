import 'dotenv/config';
import {createHash} from 'node:crypto';
import mongoose from 'mongoose';
import {connect,Product,Snapshot} from './db.js';
import {python} from './app.js';
try {
 const products=await python('/products');
 await connect();
 for(const p of products) {
  const contentHash=createHash('sha256').update(JSON.stringify(p)).digest('hex');
  const old=await Product.findOne({productId:p.id}).lean();
  if(old?.contentHash===contentHash)continue;
  if(old)await Snapshot.create({productId:p.id,contentHash:old.contentHash,normalized:old.normalized});
  await Product.updateOne({productId:p.id},{$set:{lender:p.lender,productName:p.product_name,category:p.category,normalized:p,eligibilityRules:p.raw.rules||p.terms.eligibility,sources:p.sources,validation:p.validation,contentHash,importedAt:new Date()}},{upsert:true,runValidators:true});
  console.log('Imported',p.id);
 }
} finally {await mongoose.disconnect();}
