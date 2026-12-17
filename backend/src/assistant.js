// Optional OpenAI-compatible provider. Credentials and requests stay server-side.
// The provider can suggest a conversational introduction only; it cannot change
// financial profiles, product facts, eligibility checks, costs or ranking.
export async function introduction(language, fetchImpl=fetch) {
 if(!process.env.AI_API_KEY||!process.env.AI_MODEL||!process.env.AI_CHAT_URL)return null;
 const url=new URL(process.env.AI_CHAT_URL);
 if(url.protocol!=='https:')throw new Error('AI_CHAT_URL requires HTTPS');
 const response=await fetchImpl(url,{method:'POST',signal:AbortSignal.timeout(8000),
  headers:{'Content-Type':'application/json',Authorization:`Bearer ${process.env.AI_API_KEY}`},
  body:JSON.stringify({model:process.env.AI_MODEL,temperature:0,
   messages:[{role:'system',content:'Write one short greeting for a guided loan comparison assistant. Do not mention lenders, rates, eligibility, approval or financial advice. Ask the user to fill the next structured question. Language: '+({en:'English',hi:'Hindi',kn:'Kannada'}[language]||'English')}],max_tokens:120})});
 if(!response.ok)throw new Error('Optional assistant unavailable');
 const data=await response.json();
 return typeof data.choices?.[0]?.message?.content==='string'?data.choices[0].message.content.slice(0,800):null;
}
