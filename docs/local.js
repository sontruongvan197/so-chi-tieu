// Lưu mọi thứ ngay trên máy bằng IndexedDB, theo đúng giao diện mà ui.html đang dùng.
{
const subs=new Set(),fire=()=>subs.forEach(f=>f());let conn;
const openDb=()=>conn||=new Promise((ok,no)=>{const r=indexedDB.open('so-chi-tieu',1);r.onupgradeneeded=()=>r.result.createObjectStore('docs');r.onsuccess=()=>{r.result.onversionchange=()=>{r.result.close();conn=null};r.result.onclose=()=>conn=null;ok(r.result)};r.onerror=()=>{conn=null;no(r.error)}});
async function run(mode,f){const d=await openDb();return new Promise((ok,no)=>{const t=d.transaction('docs',mode,{durability:'strict'}),q=f(t.objectStore('docs'));t.oncomplete=()=>ok(q?.result);t.onerror=t.onabort=()=>{const e=t.error;no(e?.name==='QuotaExceededError'?{code:'quota_exceeded'}:e)}})}
const all=async()=>{const d=await openDb();return new Promise((ok,no)=>{const t=d.transaction('docs'),s=t.objectStore('docs'),k=s.getAllKeys(),v=s.getAll();t.oncomplete=()=>ok(k.result.map((x,i)=>[x,v.result[i]]));t.onerror=()=>no(t.error)})};
const meta={fromCache:false},snap=(k,v)=>({id:k.split('/').pop(),exists:v!==undefined,data:()=>v,metadata:meta});
const listen=(read,ok,no)=>{let on=true,n=0;const g=async()=>{const me=++n;try{const s=await read();if(on&&me===n)ok(s)}catch(e){if(on)no?.(e)}};subs.add(g);g();return()=>{on=false;subs.delete(g)}};
const doc=k=>({id:k.split('/').pop(),set:async v=>{await run('readwrite',s=>s.put(v,k));fire()},delete:async()=>{await run('readwrite',s=>s.delete(k));fire()},onSnapshot:(ok,no)=>listen(async()=>snap(k,await run('readonly',s=>s.get(k))),ok,no)});
const newId=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,10);
const db={doc,collection:c=>({doc:i=>doc(c+'/'+(i||newId())),where:(f,o,v)=>({limit:()=>({onSnapshot:(ok,no)=>listen(async()=>({docs:(await all()).filter(([k,x])=>k.startsWith(c+'/')&&v.includes(x[f])).map(([k,x])=>snap(k,x)),metadata:meta}),ok,no)})})})};
const TX='data/users/me/lists/tx/',SET='data/users/me/settings';

let waiting=null;window.nativeSaved=ok=>{waiting?.(ok);waiting=null};
async function save({filename,data}){
 const type=filename.endsWith('.csv')?'text/csv':'application/json';
 if(window.Native)return new Promise((ok,no)=>{waiting?.(false);waiting=r=>r?ok(true):no(Error('cancel'));Native.save(filename,type,data)});
 const file=new File([data],filename,{type});
 if(/iPhone|iPad|Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1&&navigator.canShare?.({files:[file]}))return navigator.share({files:[file]});
 const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);return true}
window.claude={use:async n=>n==='db'?(await openDb(),db):n==='user'?{id:async()=>'me'}:n==='downloads'?{save}:null};

const okTx=t=>t&&(t.type==='chi'||t.type==='thu')&&Number.isSafeInteger(t.amount)&&t.amount>0&&t.amount<1e12&&/^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(t.date);
const clean=t=>({type:t.type,amount:t.amount,cat:/^[\w-]{1,20}$/.test(t.cat)?t.cat:'khac',note:String(t.note||'').slice(0,120),date:t.date,month:t.date.slice(0,7),at:Number(t.at)||0});
function csvRows(s){const R=[];let r=[],c='',q=false;s=s.replace(/^\ufeff/,'');for(let i=0;i<s.length;i++){const x=s[i];if(q){if(x==='"'){if(s[i+1]==='"'){c+=x;i++}else q=false}else c+=x}else if(x==='"')q=true;else if(x===','){r.push(c);c=''}else if(x==='\n'){r.push(c.replace(/\r$/,''));R.push(r);r=[];c=''}else c+=x}if(c||r.length){r.push(c);R.push(r)}return R}
function parse(text){
 if(/^\s*\{/.test(text)){const j=JSON.parse(text);if(j.app!=='so-chi-tieu'||!Array.isArray(j.tx))throw 0;return{tx:j.tx.filter(t=>okTx(t)&&/^[\w-]{1,80}$/.test(t.id)).map(t=>[t.id,clean(t)]),settings:j.settings}}
 const R=csvRows(text);if(!R[0]||R[0][0]!=='Ngày'||R[0][3]!=='Số tiền')throw 0;
 const code=Object.fromEntries(Object.entries(window.CATS).map(([k,v])=>[v,k])),seen={},fresh={chi:[],thu:[]},find=(n,k)=>{if(code[n])return code[n];n=String(n||'').trim().slice(0,24);if(!n)return'khac';const h=[...n].reduce((h,c)=>(h*33n^BigInt(c.codePointAt(0)))&0xffffffffffn,5381n),id='c'+h.toString(36);if(!fresh[k].some(g=>g.id===id))fresh[k].push({id,name:n,off:false});return id};
 const tx=R.slice(1).map((r,i)=>({date:r[0],type:r[1]==='Thu'?'thu':'chi',cat:find(r[2],r[1]==='Thu'?'thu':'chi'),amount:Number(r[3]),note:(r[4]||'').replace(/^'(?=[=+\-@\t])/,''),at:i,raw:r.join('|')})).filter(okTx).map(t=>{let h=5381n;for(const c of t.raw)h=(h*33n^BigInt(c.codePointAt(0)))&0xffffffffffffn;const k=h.toString(36),n=seen[k]=(seen[k]||0)+1;return[`csv-${t.date}-${k}-${n}`,clean(t)]});
 return{tx,settings:{groups:fresh}}
}
window.Kho={
 async backup(){const A=await all(),d=new Date(),p=n=>String(n).padStart(2,'0'),tx=A.filter(([k])=>k.startsWith(TX)).map(([k,v])=>({id:k.slice(TX.length),...v}));
  await save({filename:`so-chi-tieu-${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}.json`,data:JSON.stringify({app:'so-chi-tieu',v:1,settings:A.find(([k])=>k===SET)?.[1]||{},tx})});
  try{localStorage.saoluu=d.toLocaleDateString('vi-VN')}catch{}return tx.length},
 // Nhập là gộp: khoản trùng mã được ghi đè, khoản khác trên máy giữ nguyên.
 async restore(file){const p=parse(await file.text());if(!p.tx.length)throw 0;
  const old=(await all()).find(([k])=>k===SET)?.[1],from=p.settings||{},n=v=>Number.isSafeInteger(v)&&v>0?v:0,ok=a=>(Array.isArray(a)?a:[]).filter(g=>g&&/^[\w-]{1,20}$/.test(g.id)&&typeof g.name==='string'&&g.name.trim()).map(g=>({id:g.id,name:g.name.trim().slice(0,24),off:!!g.off}));
  // Nhóm trên máy được giữ, chỉ thêm nhóm còn thiếu. Ngân sách chỉ lấy khi máy chưa có.
  const groups=Object.fromEntries(['chi','thu'].map(k=>{const a=ok(old?.groups?.[k]);return[k,[...a,...ok(from.groups?.[k]).filter(g=>!a.some(x=>x.id===g.id))]]}));
  const hasB=old&&(old.total||Object.values(old.cats||{}).some(Boolean)),b=hasB?old:from,cats=Object.fromEntries(Object.entries(b.cats||{}).filter(([k])=>/^[\w-]{1,20}$/.test(k)).map(([k,v])=>[k,n(v)]));
  await run('readwrite',s=>{for(const[id,t]of p.tx)s.put(t,TX+id);s.put({...old,total:n(b.total),cats,groups},SET)});fire();return p.tx.length}
};
window.nativeBack=()=>{const d=[...document.querySelectorAll('dialog[open]')].pop();d?.close();return!!d};
addEventListener('visibilitychange',()=>{if(!document.hidden)fire()});
navigator.storage?.persist?.().catch(()=>{});
if(!window.Native&&'serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
}
