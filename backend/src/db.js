import mongoose from 'mongoose';
const schema = new mongoose.Schema({
  productId: {type:String, required:true, unique:true}, lender:String, productName:String,
  category: {type:String,enum:['personal','home','education','vehicle','gold'],index:true},
  normalized: {type:mongoose.Schema.Types.Mixed, required:true},
  eligibilityRules: mongoose.Schema.Types.Mixed, sources:[mongoose.Schema.Types.Mixed],
  validation: mongoose.Schema.Types.Mixed, contentHash:String, importedAt:Date
}, {timestamps:true});
export const Product = mongoose.model('LoanProduct', schema);
export const Snapshot = mongoose.model('ProductSnapshot', new mongoose.Schema({
  productId: {type:String,index:true}, contentHash:String, normalized:mongoose.Schema.Types.Mixed,
  capturedAt:{type:Date,default:Date.now}
}));
export async function connect() {
  if (!process.env.MONGODB_URI) throw new Error('MONGODB_URI is required for MongoDB mode');
  await mongoose.connect(process.env.MONGODB_URI, {serverSelectionTimeoutMS:5000});
}
