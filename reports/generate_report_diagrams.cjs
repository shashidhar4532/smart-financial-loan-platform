const fs = require('fs');
const path = require('path');
const root = __dirname;
const dir = path.join(root, 'project-diagrams');
fs.mkdirSync(dir, {recursive:true});
const figures = [];
function fig(number, name, title, body, options='rankdir=TB;') { figures.push({number,name,title,body,options}); }
fig('4.1','system-block-diagram','System block diagram',`
  borrower [label="Borrower",shape=oval];
  app [label="Android application\nForms | Search | Chat | Comparison"];
  api [label="Express REST API\nValidation | Orchestration | Security"];
  python [label="Python / FastAPI\nEligibility | EMI | Ranking | Model"];
  catalogue [label="Reviewed catalogue\nLocal JSON / optional MongoDB",shape=cylinder];
  sources [label="Official lender pages and PDFs",shape=folder];
  pipeline [label="Collection and normalization\nEvidence validation | Refresh"];
  evidence [label="Source evidence and history",shape=cylinder];
  borrower -> app [label="requests / profile"];
  app -> api [label="REST / JSON",dir=both]; api -> python [label="financial requests",dir=both];
  catalogue -> api [label="published terms"];
  catalogue -> python [label="reviewed rules"];
  sources -> pipeline [label="HTML / PDF evidence"];
  pipeline -> catalogue [label="validated products"];
  pipeline -> evidence [label="hashes / dates / snapshots"];
  {rank=same;api;catalogue;} {rank=same;pipeline;evidence;}
`);
fig('4.2','application-workflow','Application workflow',`
  start [label="Open Smart Loans",shape=oval];
  category [label="Choose a loan category\nPersonal | Home | Education | Vehicle | Gold"];
  explore [label="Browse / search lender products"];
  action [label="Choose action",shape=diamond];
  compare [label="Select 2-6 same-category loans\nCompare published terms; no profile"];
  profile [label="Enter category-relevant details\nChoose recommendation priority"];
  eval [label="Shared backend evaluates criteria\nCalculates supported costs and ranks"];
  results [label="View potential matches\nConditional labels and cost assumptions"];
  detail [label="Open product explanation\nProfile value | Bank rule | Source"];
  done [label="Return to exploration",shape=oval];
  start -> category -> explore -> action;
  action -> compare [label="compare"]; action -> profile [label="check fit"];
  profile -> eval -> results -> detail -> done; compare -> detail;
  {rank=same;start;category;explore;} {rank=same;action;profile;eval;}
  {rank=same;compare;results;detail;}
`);
fig('5.1','system-architecture','Layered architecture',`
  subgraph cluster_mobile {label="PRESENTATION LAYER"; app [label="React Native + Expo + TypeScript\nNavigation | Forms | Localization | Network states"];}
  subgraph cluster_api {label="API / ORCHESTRATION LAYER"; api [label="Node.js + Express\nSchemas | CORS | Errors | Rate limiting"];}
  subgraph cluster_fin {label="FINANCIAL SERVICE LAYER";
    engine [label="FastAPI adapter\nLegacy and category eligibility rules"];
    cost [label="EMI and cost estimates\nExplainable ranking"];
    docs [label="Exact-product\ndocument guidance"];
    model [label="Separate experimental\nsynthetic approval model",fillcolor="#E9F6F4"];
    {rank=same;engine;cost;docs;model;}
  }
  subgraph cluster_data {label="DATA AND EVIDENCE LAYER";
    data [label="Normalized / reviewed JSON\nOptional MongoDB catalogue",shape=cylinder];
    raw [label="Official evidence\nHistory | Refresh reports",shape=cylinder];
    artifact [label="Versioned model JSON\nFeature contract and audit",shape=cylinder];
    {rank=same;data;raw;artifact;}
  }
  app -> api [label="REST / JSON"]; api -> engine; api -> cost; api -> docs; api -> model;
  data -> engine [constraint=false]; data -> cost [constraint=false]; raw -> docs [constraint=false]; artifact -> model [constraint=false];
  engine -> data [style=invis]; docs -> raw [style=invis];model -> artifact [style=invis];
  raw -> data [label="reviewed refresh",style=dashed];
`);
fig('5.2','use-case-diagram','Borrower and maintenance use cases',`
  user [label="Borrower",shape=plaintext,fontsize=22];
  operator [label="Data-maintenance\noperator",shape=plaintext,fontsize=22];
  subgraph cluster_system {label="SMART LOANS PLATFORM";
    node [shape=ellipse];
    browse [label="Browse categories and products"];
    compare [label="Compare published loan terms"];
    emi [label="Calculate estimated EMI"];
    check [label="Check published eligibility"];
    explain [label="Review matches and explanations"];
    chat [label="Use multilingual assistant"];
    documents [label="View exact-product documents"];
    predict [label="Explore experimental probability"];
    settings [label="Set language / demo API URL"];
    refresh [label="Run evidence refresh"];
    review [label="Review failures and source changes"];
    importdata [label="Controlled catalogue import"];
  }
  user -> browse;user -> compare;user -> emi;user -> check;user -> chat;user -> predict;user -> settings;
  check -> explain [label="includes",style=dashed]; chat -> documents [label="supports",style=dashed];
  operator -> refresh;operator -> review;operator -> importdata;
  boundary [label="Bank underwriting and sanction remain outside the platform",shape=note,fillcolor="#FFF5E6"];
  explain -> boundary [style=invis];
`, 'rankdir=LR;');
fig('6.1','component-diagram','Software component interfaces',`
  subgraph cluster_client {label="MOBILE";
    screens [label="Screens and Router\nForms | Compare | Details"];
    chat [label="Chat and voice UI\nCanonical profile answers"];
    client [label="API client\nTimeouts | Retry | Demo endpoint"];
    screens -> client;chat -> client;
  }
  subgraph cluster_server {label="EXPRESS";
    validate [label="Request schemas\nREST route handlers"];
    active [label="Active catalogue provider\nLocal or MongoDB"];
    assistant [label="Chat orchestration\nShared profile contract"];
    validate -> active [label="product comparison"];
    validate -> assistant [label="chat"];
  }
  subgraph cluster_py {label="PYTHON";
    service [label="FastAPI service adapter"];
    fields [label="Category fields\nand rule evaluators"];
    ranking [label="Financial calculations\nand ranking"];
    documents [label="Document checklist resolver"];
    research [label="Approval inference\nSeparate feature contract",fillcolor="#E9F6F4"];
    service -> fields; service -> ranking;service -> documents;service -> research;
  }
  client -> validate [label="JSON requests"];
  validate -> service [label="financial / document / model calls"];
  assistant -> service [label="same evaluation logic"];
  records [label="Reviewed records and evidence",shape=cylinder];
  records -> fields;records -> documents;records -> active;
`, 'rankdir=TB;');
fig('6.2','eligibility-flowchart','Published-criteria evaluation',`
  start [label="Receive category and profile",shape=oval];
  input [label="Valid request?",shape=diamond];
  error [label="Return input error\nRequest corrected values",fillcolor="#FFF5E6"];
  load [label="Load candidate product and evidence"];
  source [label="Sufficient source evidence?",shape=diamond];
  insufficient [label="INSUFFICIENT SOURCE EVIDENCE\nDo not label as eligible",fillcolor="#FFF5E6"];
  criteria [label="Evaluate applicable criteria\nPASS | FAIL | UNKNOWN | INFO"];
  fail [label="Any applicable FAIL?",shape=diamond];
  reject [label="NOT ELIGIBLE\nBased on published criteria",fillcolor="#FCEEEE"];
  unknown [label="Any relevant UNKNOWN?",shape=diamond];
  conditional [label="CONDITIONAL\nLender confirmation required",fillcolor="#FFF5E6"];
  match [label="ELIGIBILITY CRITERIA MATCH",fillcolor="#E9F6F4"];
  output [label="Return criterion reasons and provenance\nINFO never causes rejection\nA match is not loan approval"];
  start -> input; input -> error [label="no"];input -> load [label="yes"];
  load -> source;source -> insufficient [label="no"];source -> criteria [label="yes"];
  criteria -> fail;fail -> reject [label="yes"];fail -> unknown [label="no"];
  unknown -> conditional [label="yes"];unknown -> match [label="no"];
  reject -> output;conditional -> output;match -> output;insufficient -> output;
`);
fig('6.3','chat-state-diagram','Conversation state model',`
  idle [label="Welcome / service options",shape=oval];
  category [label="Category selected\nRetrieve shared field contract"];
  collect [label="Collect next relevant answer\nText | Quick reply | Native voice"];
  valid [label="Answer understood?",shape=diamond];
  correct [label="Explain invalid answer\nAsk for correction",fillcolor="#FFF5E6"];
  ready [label="Required answers complete?",shape=diamond];
  pending [label="Request in progress\nTyping / loading indicator"];
  success [label="Request succeeds?",shape=diamond];
  retry [label="Connection error / retry\nRetain failed request context",fillcolor="#FFF5E6"];
  results [label="Explained candidate results\nOpen result details"];
  docs [label="Choose exact product\nRetrieve document guidance"];
  language [label="Language changes localized prompts\nCanonical fields remain unchanged",shape=note];
  idle -> category [label="find loan"];idle -> docs [label="required documents"];
  category -> collect -> valid;valid -> correct [label="no"];correct -> collect;
  valid -> ready [label="yes"];ready -> collect [label="no"];ready -> pending [label="yes"];
  pending -> success;success -> retry [label="no"];retry -> pending [label="retry"];
  success -> results [label="yes"];results -> idle [label="restart"];
  language -> collect [style=dashed,label="English / Hindi / Kannada"];
`);
// Explicit positions and horizontal message edges preserve sequence-diagram semantics.
fig('6.4','eligibility-sequence-diagram','Eligibility request sequence',`
  graph [splines=polyline];node [shape=box];
  u [label="Borrower"];m [label="Android app"];e [label="Express API"];p [label="Python service"];d [label="Reviewed catalogue"];
  {rank=same;u;m;e;p;d;} u -> m -> e -> p -> d [style=invis,weight=100];
  node [shape=point,width=.035,label="",color="#8091A8"];
  {rank=same;u1;m1;e1;p1;d1;} {rank=same;u2;m2;e2;p2;d2;}
  {rank=same;u3;m3;e3;p3;d3;} {rank=same;u4;m4;e4;p4;d4;}
  {rank=same;u5;m5;e5;p5;d5;} {rank=same;u6;m6;e6;p6;d6;}
  {rank=same;u7;m7;e7;p7;d7;} {rank=same;u8;m8;e8;p8;d8;}
  edge [style=dashed,arrowhead=none,color="#B2BDCC",weight=20];
  u -> u1 -> u2 -> u3 -> u4 -> u5 -> u6 -> u7 -> u8;
  m -> m1 -> m2 -> m3 -> m4 -> m5 -> m6 -> m7 -> m8;
  e -> e1 -> e2 -> e3 -> e4 -> e5 -> e6 -> e7 -> e8;
  p -> p1 -> p2 -> p3 -> p4 -> p5 -> p6 -> p7 -> p8;
  d -> d1 -> d2 -> d3 -> d4 -> d5 -> d6 -> d7 -> d8;
  edge [style=solid,arrowhead=normal,color="#245B80",weight=1,constraint=false];
  u1 -> m1 [label="1. Submit category, profile, priority"];
  m2 -> e2 [label="2. POST /api/eligibility"];
  e3 -> p3 [label="3. Validate; forward evaluation"];
  p4 -> d4 [label="4. Load terms, rules, evidence"];
  d5 -> p5 [label="5. Reviewed product records"];
  p6 -> e6 [label="6. Criteria + supported costs + ranking"];
  e7 -> m7 [label="7. Consistent JSON response"];
  m8 -> u8 [label="8. Show candidates and explanations"];
`, 'rankdir=TB;nodesep=.65;ranksep=.60;');
fig('6.5','loan-selection-activity-diagram','Loan selection activity',`
  start [label="Start",shape=oval];browse [label="Choose category and browse products"];
  action [label="Select task",shape=diamond];
  select [label="Select 2-6 products in this category"];
  terms [label="Compare published terms\nNo personal profile"];
  inputs [label="Enter principal, assumed rate and months"];
  emi [label="Calculate EMI, interest and repayment"];
  profile [label="Enter relevant financial details\nChoose ranking priority"];
  eval [label="Evaluate published requirements\nRank within eligibility groups"];
  results [label="Inspect potential matches\nRetain conditional / unknown labels"];
  detail [label="Read terms, assumptions and source evidence"];
  end [label="End / return to browsing",shape=oval];
  start -> browse -> action;
  action -> select [label="compare"];select -> terms -> detail;
  action -> inputs [label="EMI"];inputs -> emi -> detail;
  action -> profile [label="eligibility / recommend"];profile -> eval -> results -> detail;
  detail -> end;
`);
fig('6.6','context-data-flow-diagram','Context data-flow diagram',`
  user [label="E1  Borrower",shape=box,fillcolor="#FFFFFF"];
  platform [label="0\nSmart Financial Loan\nComparison and Recommendation\nPlatform",shape=ellipse,fillcolor="#E7F0FC"];
  banks [label="E2  Official lender\nwebsites / PDFs",shape=box,fillcolor="#FFFFFF"];
  operator [label="E3  Data-maintenance\noperator",shape=box,fillcolor="#FFFFFF"];
  user -> platform [label="category / query / selected products\nprofile / priority / chat answers"];
  platform -> user [label="published terms / estimates\ncriterion explanations / document guidance"];
  platform -> banks [label="configured source requests"];
  banks -> platform [label="published product evidence\nor collection failure"];
  operator -> platform [label="refresh / review / import commands"];
  platform -> operator [label="validation reports / changes\nretained records / errors"];
`, 'rankdir=LR;');
fig('6.7','level-one-data-flow-diagram','Level-one data-flow diagram',`
  user [label="E1  Borrower",shape=box,fillcolor="#FFFFFF"];
  banks [label="E2  Lender sources",shape=box,fillcolor="#FFFFFF"];
  operator [label="E3  Maintenance operator",shape=box,fillcolor="#FFFFFF"];
  node [shape=ellipse];
  retrieve [label="1.0\nCatalogue retrieval\nand product comparison"];
  evaluate [label="2.0\nPublished-criteria evaluation\nCost estimates and ranking"];
  documents [label="3.0\nExact-product\ndocument lookup"];
  refresh [label="4.0\nStage, normalize, validate\nand activate refresh"];
  model [label="5.0\nSeparate experimental\napproval inference",fillcolor="#E9F6F4"];
  node [shape=cylinder,fillcolor="#F2F5FA"];
  cat [label="D1  Reviewed catalogue\nLocal JSON / optional MongoDB"];
  checks [label="D2  Exact-product checklists"];
  evidence [label="D3  Evidence, history\nand refresh reports"];
  artifact [label="D4  Versioned model artifact"];
  user -> retrieve [label="category / product IDs"];retrieve -> user [label="published terms"];
  cat -> retrieve [label="product records"];
  user -> evaluate [label="profile + priority (transient)"];cat -> evaluate [label="criteria / terms"];
  evaluate -> user [label="matches / estimates / reasons"];
  user -> documents [label="exact-product query"];checks -> documents [label="reviewed excerpts"];
  documents -> user [label="guidance + source links"];
  operator -> refresh [label="due / manual command"];banks -> refresh [label="official evidence"];
  refresh -> cat [label="validated replacements"];
  refresh -> checks [label="verified mappings"];
  refresh -> evidence [label="snapshots / failures"];
  evidence -> operator [label="run reports"];
  user -> model [label="experimental features"];
  artifact -> model [label="coefficients / contract"];
  model -> user [label="estimate + scope limits"];
`, 'rankdir=LR;nodesep=.55;ranksep=1.1;');
fig('6.8','deployment-diagram','Same-Wi-Fi college deployment',`
  subgraph cluster_phone {label="ANDROID PHONE";
    apk [label="Installed Smart Loans APK\ncom.smartfinancial.loans"];
    settings [label="Settings > Demo server\nTest and save laptop API URL"];
    speech [label="Android speech / TTS services\nPermission and language availability"];
    settings -> apk [label="persisted endpoint"];apk -> speech [label="native voice",dir=both];
  }
  subgraph cluster_laptop {label="LAPTOP (AWAKE AND RUNNING)";
    express [label="Express API\nLAN interface :3000"];
    python [label="Python / FastAPI\n127.0.0.1:8000"];
    catalogue [label="Reviewed local catalogue\nOptional MongoDB",shape=cylinder];
    express -> python [label="loopback financial requests",dir=both];
    catalogue -> express [label="published terms"];
    catalogue -> python [label="reviewed rules"];
    metro [label="Optional Metro :8081\nExpo Go development only",style="rounded,dashed,filled",fillcolor="#FFFFFF"];
  }
  apk -> express [label="same Wi-Fi: HTTP REST\nhttp://<laptop-LAN-IP>:3000/api",dir=both,penwidth=2];
  note [label="Installed APK does not require Metro.\nDemo HTTP is local; public deployment requires HTTPS.",shape=note,fillcolor="#FFF5E6"];
  metro -> note [style=invis];
`, 'rankdir=LR;');

(async()=>{
  const {instance} = require('./diagram-tools/node_modules/@viz-js/viz');
  const {Resvg} = require('./diagram-tools/node_modules/@resvg/resvg-js');
  const viz = await instance();
  const index=[];
  for(const f of figures){
    if(f.number==='6.4'){
      for(const prefix of ['u','m','e','p','d']){
        f.body += '\n'+[prefix,...Array.from({length:8},(_,i)=>prefix+(i+1))].map(id=>`${id} [group="${prefix}"];`).join('\n');
      }
    }
    const dot=`digraph G {
      graph [bgcolor="white",pad=.35,nodesep=.4,ranksep=.65,fontname="Arial",fontsize=19,compound=true];
      node [shape=box,style="rounded,filled",fillcolor="#EDF3FC",color="#486C96",penwidth=1.3,fontname="Arial",fontsize=17,margin=".19,.14"];
      edge [color="#486C96",fontcolor="#34475F",fontname="Arial",fontsize=13,arrowsize=.8];
      ${f.options}
      ${f.body}
    }`;
    const normalizedDot=dot.replace(/"[^"\r]*?"/gs, value=>value.replace(/\n/g,'\\n'));
    const svg=viz.renderString(normalizedDot,{format:'svg',engine:'dot'});
    fs.writeFileSync(path.join(dir,f.name+'.dot'),normalizedDot);
    fs.writeFileSync(path.join(dir,f.name+'.svg'),svg);
    const png=new Resvg(svg,{fitTo:{mode:'width',value:3000},font:{loadSystemFonts:true,defaultFontFamily:'Arial'}}).render().asPng();
    fs.writeFileSync(path.join(dir,f.name+'.png'),png);
    index.push(`Figure ${f.number} | ${f.name}.png | ${f.title}`);
    console.log(`Figure ${f.number}: ${f.name}.png`);
  }
  fs.writeFileSync(path.join(dir,'FIGURE_ORDER.txt'),index.join('\n')+'\n\nFigures 7.1-7.16: capture actual app screenshots. Not generated.\n');
  fs.writeFileSync(path.join(dir,'figures.json'),JSON.stringify(figures.map(({body,options,...f})=>f),null,2));
  console.log('Generated 12 PNG diagrams with editable DOT and scalable SVG source.');
})().catch(e=>{console.error(e);process.exit(1);});
