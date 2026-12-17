import {createApp} from './app.js';
import {connect} from './db.js';
if(process.env.DATA_MODE==='mongo') await connect();
createApp().listen(Number(process.env.PORT||3000),process.env.HOST||'0.0.0.0',()=>console.log('Loan API listening on port',process.env.PORT||3000));
