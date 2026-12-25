// reads the live tools' own questions and scoring so nothing is retyped
const fs=require('fs'),R=process.argv[2];
const s=fs.readFileSync(R+'/score.js','utf8'),c=fs.readFileSync(R+'/check/index.html','utf8');
const cut=(t,a,b)=>t.slice(t.indexOf(a),t.indexOf(b));
const roles=fs.readFileSync(__dirname+'/roles.js','utf8');
const o=new Function(roles.slice(0,roles.indexOf('const rolePick'))+cut(s,'var FIELDS','// Extra words')+cut(s,'var SCALE','// kind:')+cut(s,'var Q = [','// ---------- Google Sheet')+cut(c,'var TASKS','var el = ')+`;const nx=Object.fromEntries(ROLES.map(r=>[r[0],r[5]]));return {fields:FIELDS.map(f=>[f[0],f[1].map(r=>[r[0],r[1],r[3]||nx[r[2]]||''])]),q:Q.slice(1),types:TYPES,tasks:TASKS,label:LABEL,bands:BANDS}`)();
fs.writeFileSync(__dirname+'/quiz.json',JSON.stringify(o));console.log(Object.keys(o),o.fields.length);
