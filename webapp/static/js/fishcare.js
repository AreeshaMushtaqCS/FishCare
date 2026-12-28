
const root=document.documentElement;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const mq=q=>!!(window.matchMedia&&matchMedia(q).matches);
const store={get(k,d){try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const announcer=$('#announcer');
function announce(m){announcer.textContent='';setTimeout(()=>{announcer.textContent=m},60)}
/* toast: stays 7s, pauses on hover/focus, can be dismissed */
const toast=$('#toast');let toastTimer;
function hideToast(){toast.classList.remove('show')}
function showToast(m){$('#toastMsg').textContent=m;toast.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(hideToast,7000)}
$('#toastClose').onclick=hideToast;
['mouseenter','focusin'].forEach(e=>toast.addEventListener(e,()=>clearTimeout(toastTimer)));
['mouseleave','focusout'].forEach(e=>toast.addEventListener(e,()=>{clearTimeout(toastTimer);toastTimer=setTimeout(hideToast,4000)}));
/* theme (follows system setting until the person chooses) */
const themeToggle=$('#themeToggle');
function setTheme(t,save){root.dataset.theme=t;$('#themeIcon').textContent=t==='dark'?'☾':'☼';themeToggle.setAttribute('aria-pressed',t==='dark');$$('[data-theme-choice]').forEach(b=>{const on=b.dataset.themeChoice===t;b.classList.toggle('selected',on);b.setAttribute('aria-pressed',on)});if(save){try{localStorage.setItem('fishcare-theme',t)}catch(e){}}}
let savedTheme=null;try{savedTheme=localStorage.getItem('fishcare-theme')}catch(e){}
setTheme(savedTheme||(mq('(prefers-color-scheme: dark)')?'dark':'light'));
themeToggle.addEventListener('click',()=>setTheme(root.dataset.theme==='light'?'dark':'light',true));
$$('[data-theme-choice]').forEach(b=>b.addEventListener('click',()=>setTheme(b.dataset.themeChoice,true)));
/* accessibility preferences */
const SCALES=[1,1.125,1.25,1.5,1.75];
const TOGGLES=[['contrast','High contrast','Stronger colours and borders','high-contrast'],['motion','Reduce motion','Stops animations and smooth scrolling','reduce-motion'],['spacing','Easier text spacing','More space between lines, words and letters','text-spacing'],['font','Easy-read font','Wide, clear letter shapes','dyslexia'],['links','Underline links','Make every link easy to spot','underline-links'],['focus','Stronger focus outline','Thicker highlight on the item you are on','strong-focus'],['guide','Reading guide','Dims everything except a band under your pointer or focus','reading-guide'],['cursor','Large pointer','Bigger mouse pointer','big-cursor'],['images','Hide decorative photo','Removes the hero photo','hide-images']];
const defaults={scale:0,speed:1};TOGGLES.forEach(t=>defaults[t[0]]=false);
defaults.contrast=mq('(prefers-contrast: more)');defaults.motion=mq('(prefers-reduced-motion: reduce)');
const prefs=Object.assign({},defaults,store.get('fishcare-a11y',{}));
function applyPrefs(){
 root.style.setProperty('--ts',SCALES[prefs.scale]);root.classList.toggle('ts-big',prefs.scale>=3);
 TOGGLES.forEach(([k,,,c])=>root.classList.toggle(c,!!prefs[k]));
 $$('[data-pref]').forEach(b=>{const on=!!prefs[b.dataset.pref];b.setAttribute('aria-checked',on);b.textContent=on?'On':'Off'});
 $$('.scale-out').forEach(o=>o.textContent=Math.round(SCALES[prefs.scale]*100)+'%');
 $$('[data-step="-1"]').forEach(b=>b.setAttribute('aria-disabled',prefs.scale===0));
 $$('[data-step="1"]').forEach(b=>b.setAttribute('aria-disabled',prefs.scale===SCALES.length-1));
 $$('.speed-sel').forEach(s=>s.value=String(prefs.speed));
 store.set('fishcare-a11y',prefs);
}
function buildControls(host,id){
 const h=[`<div class="access-row"><span id="${id}-sz">Text size<small>Scales all text and spacing</small></span><span class="stepper" role="group" aria-labelledby="${id}-sz"><button type="button" data-step="-1" aria-label="Decrease text size">A−</button><output class="scale-out" aria-live="polite"></output><button type="button" data-step="1" aria-label="Increase text size">A+</button></span></div>`];
 TOGGLES.forEach(([k,l,d])=>h.push(`<div class="access-row"><span id="${id}-${k}">${l}<small>${d}</small></span><button type="button" class="sw" role="switch" data-pref="${k}" aria-labelledby="${id}-${k}"></button></div>`));
 h.push(`<div class="access-row"><span id="${id}-voice">Read page aloud<small>Uses your browser’s voice</small></span><span class="stepper" role="group" aria-labelledby="${id}-voice"><button type="button" data-speech="read">Read</button><button type="button" data-speech="pause">Pause</button><button type="button" data-speech="stop">Stop</button></span></div>`);
 h.push(`<div class="access-row"><label for="${id}-speed">Reading speed</label><select class="speed-sel" id="${id}-speed"><option value="0.8">Slow</option><option value="1">Normal</option><option value="1.25">Fast</option></select></div>`);
 h.push(`<div class="access-row"><span>Reset<small>Return every option to its default</small></span><button type="button" data-reset>Reset all</button></div>`);
 host.innerHTML=h.join('');
}
buildControls($('#accessList'),'st');buildControls($('#settingsAccess'),'se');applyPrefs();
/* read aloud */
const canSpeak='speechSynthesis'in window;
function setPause(t){$$('[data-speech="pause"]').forEach(b=>b.textContent=t)}
function stopSpeech(){if(canSpeak)speechSynthesis.cancel();setPause('Pause')}
function speech(a){
 if(!canSpeak){showToast('Read aloud isn’t available in this browser.');return}
 if(a==='read'){stopSpeech();const s=$('.screen.active');const parts=(s?s.innerText:document.body.innerText).split(/\n+/).map(x=>x.trim()).filter(x=>x.length>1);parts.forEach((t,i)=>{const u=new SpeechSynthesisUtterance(t);u.rate=prefs.speed;if(i===parts.length-1)u.onend=()=>announce('Finished reading');speechSynthesis.speak(u)})}
 else if(a==='pause'){if(speechSynthesis.paused){speechSynthesis.resume();setPause('Pause')}else if(speechSynthesis.speaking){speechSynthesis.pause();setPause('Resume')}}
 else stopSpeech();
}
/* screens */
const SCREENS=['dashboard','scanner','results','anatomy','conditions','history','care','settings'];
function showScreen(name,silent){
 const target=document.getElementById('screen-'+name);if(!target)return;
 stopSpeech();
 $$('.screen').forEach(s=>s.classList.remove('active'));target.classList.add('active');
 $$('.nav a[data-screen]').forEach(a=>{const on=a.dataset.screen===name;a.classList.toggle('active',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 const title=target.dataset.title||name;
 $('#crumbCurrent').textContent=title;$('#crumbParent').textContent=name==='dashboard'?'Workspace':'FishCare';
 document.title=title+' — FishCare';
 if(!silent){const h1=$('h1',target);if(h1){h1.tabIndex=-1;h1.focus({preventScroll:true})}}
 window.scrollTo({top:0,behavior:root.classList.contains('reduce-motion')?'auto':'smooth'});
 try{history.replaceState(null,'','#'+name)}catch(e){}
 if(name==='history'&&window.fcLoadHistory)window.fcLoadHistory();
}
$$('[data-screen]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();showScreen(a.dataset.screen)}));
$$('[data-go]').forEach(b=>b.addEventListener('click',()=>showScreen(b.dataset.go)));
window.addEventListener('hashchange',()=>{const n=location.hash.slice(1);if(SCREENS.includes(n))showScreen(n)});
{const n=location.hash.slice(1);if(SCREENS.includes(n))showScreen(n,true)}
/* anatomy: SVG points plus an equivalent list of real buttons */
const REGIONS=[['Head','Check the eyes, mouth, symmetry and unusual swelling.'],['Gills','Observe breathing rate, gill colour and whether the gill covers move evenly.'],['Body & scales','Look for spots, ulcers, discolouration, raised scales or changes in body shape.'],['Fins','Check for fraying, clamping, tears, unusual spots or reduced movement.'],['Tail','Notice tail damage, fin erosion and whether swimming is balanced.']];
$$('svg.anatomy-svg').forEach(svg=>$$('.hotspot',svg).forEach((g,i)=>{g.setAttribute('aria-label',(i+1)+'. '+REGIONS[i][0]);g.setAttribute('aria-pressed','false')}));
$$('.region-info').forEach(ri=>{const d=document.createElement('div');d.className='region-picker';d.setAttribute('role','group');d.setAttribute('aria-label','Fish body regions');d.innerHTML=REGIONS.map((r,i)=>`<button type="button" aria-pressed="false" data-i="${i}">${i+1}. ${r[0]}</button>`).join('');ri.before(d);ri.setAttribute('aria-live','polite');ri.setAttribute('aria-atomic','true')});
const REGION_PHOTOS=[
 '/static/img/anatomy_head.jpg',
 '/static/img/anatomy_gills.jpg',
 '/static/img/anatomy_body.jpg',
 '/static/img/anatomy_fins.jpg',
 '/static/img/anatomy_tail.jpg'
];
function showRegion(name,description){
 const idx=REGIONS.findIndex(r=>r[0]===name);
 ['regionTitle','regionTitlePage'].forEach(id=>{const el=document.getElementById(id);if(el)el.textContent=(idx>=0?String(idx+1).padStart(2,'0')+' · ':'')+name});
 ['regionText','regionTextPage'].forEach(id=>{const el=document.getElementById(id);if(el)el.textContent=description});
 $$('svg.anatomy-svg').forEach(svg=>$$('.hotspot',svg).forEach((g,i)=>{g.classList.toggle('selected',i===idx);g.setAttribute('aria-pressed',i===idx)}));
 $$('.region-picker button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===idx));
 $$('.photo-hotspot,.anatomy-region-card').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.regionIndex===idx));
 const detail=document.getElementById('regionDetailPhoto');
 if(detail&&idx>=0){detail.src=REGION_PHOTOS[idx];detail.alt='Photographic reference for '+name.toLowerCase();}
}
function hotKey(e,n,d){if(e.key==='Enter'||e.key===' '){e.preventDefault();showRegion(n,d)}}
$$('.photo-hotspot,.anatomy-region-card').forEach(btn=>btn.addEventListener('click',()=>{
 const i=Number(btn.dataset.regionIndex),r=REGIONS[i];if(r)showRegion(r[0],r[1]);
}));

/* scanner: real predictions from the FishCare Flask server */
const CFG=window.FC_CONFIG||{};
const fileInput=$('#fishFile'),dropZone=$('#dropZone'),scanBtn=$('#scanBtn'),MAX=10*1024*1024;let running=false,currentFile=null;
const STATUS_TEXT={confident:'Strong match',uncertain:'Uncertain',unusual:'Unusual picture'};
const STATUS_CLASS={confident:'good',uncertain:'warn',unusual:'bad'};
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
function pct(x){return Math.round(x*100)+'%'}
function uploadError(m){const e=$('#uploadError');e.textContent=m;e.hidden=!m}
function loadFile(file){
 if(!file)return;
 if(!['image/jpeg','image/png','image/webp'].includes(file.type))return uploadError('That file type isn’t supported. Choose a JPG, PNG or WEBP image.');
 if(file.size>MAX)return uploadError('That image is larger than 10 MB. Choose a smaller photo.');
 uploadError('');currentFile=file;
 const reader=new FileReader();
 reader.onload=()=>{const img=$('#previewImage');img.src=reader.result;img.alt='Preview of the selected image: '+file.name;img.style.display='block';$('#fileName').textContent=file.name;$('#uploadContent').style.display='none';$('#previewContent').style.display='block';scanBtn.setAttribute('aria-disabled','false');scanBtn.textContent='Begin visual scan →';$('#scanResult').style.display='none';$('#progressBox').style.display='none';$('#scanHelp').textContent='Ready to scan. The picture is sent to the FishCare server on this computer.';announce('Image selected: '+file.name+'. Begin visual scan is ready.');scanBtn.focus()};
 reader.onerror=()=>uploadError('That image couldn’t be read. Try another file.');
 reader.readAsDataURL(file);
}
$('#chooseBtn').onclick=()=>fileInput.click();$('#changeBtn').onclick=()=>fileInput.click();
fileInput.addEventListener('change',e=>{loadFile(e.target.files[0]);e.target.value=''});
['dragenter','dragover'].forEach(ev=>dropZone.addEventListener(ev,e=>{e.preventDefault();dropZone.classList.add('drag')}));
['dragleave','drop'].forEach(ev=>dropZone.addEventListener(ev,e=>{e.preventDefault();dropZone.classList.remove('drag')}));
dropZone.addEventListener('drop',e=>loadFile(e.dataTransfer.files[0]));

function openInLibrary(label){showScreen('conditions');const s=$('#conditionSearch');if(s){s.value=label;s.dispatchEvent(new Event('input'))}}
function renderResult(d){
 const r=$('#scanResult');r.replaceChildren();
 const top=el('div','result-top');
 top.append(el('strong',null,d.status==='unusual'?'Unreliable result':'Closest match'),el('span','res-chip '+STATUS_CLASS[d.status],STATUS_TEXT[d.status]));
 r.append(top,el('div','res-label'+(d.status==='unusual'?' dim':''),d.label),
  el('div','res-score','Model score '+pct(d.confidence)+' among the '+(CFG.nClasses||'known')+' conditions FishCare knows'));
 const bars=el('div','res-bars');
 d.top.forEach(t=>{const row=el('div','res-row');row.append(el('span','res-name',t.label),el('span','res-pct',pct(t.score)));const tr=el('div','res-track'),f=el('div','res-fill');f.style.width=Math.max(2,Math.round(t.score*100))+'%';tr.append(f);row.append(tr);bars.append(row)});
 r.append(bars);
 (d.warnings||[]).forEach(w=>r.append(el('div','res-warn',w)));
 r.append(el('p','res-note','The score only compares the conditions FishCare knows. It does not show that the picture is a fish, and it can be too confident on photos that differ from its training pictures.'));
 r.append(el('p','res-note',d.disclaimer));
 const act=el('div','res-actions');
 const b1=el('button','secondary-btn','See this in the condition library');b1.type='button';b1.onclick=()=>openInLibrary(d.label);
 const b2=el('button','secondary-btn','Open scan history');b2.type='button';b2.onclick=()=>showScreen('history');
 act.append(b1,b2);r.append(act);
 r.style.display='block';r.tabIndex=-1;r.focus();
}
scanBtn.addEventListener('click',async()=>{
 if(running)return;
 if(scanBtn.getAttribute('aria-disabled')==='true'){showToast('Choose a fish image first, then start the scan.');const f=$('#uploadContent').style.display==='none'?$('#changeBtn'):$('#chooseBtn');f.focus();return}
 if(!CFG.modelReady){showToast('The prediction model was not found. Run stage6a_finalize_model.py first.');return}
 running=true;scanBtn.setAttribute('aria-disabled','true');
 const box=$('#progressBox'),bar=$('#progressBar'),pctEl=$('#progressPct'),label=$('#progressLabel'),track=$('.progress-track');
 box.style.display='block';$('#scanResult').style.display='none';uploadError('');announce('Scan started');
 let p=0;label.textContent='Sending image…';
 const tick=setInterval(()=>{p=Math.min(p+6,90);bar.style.width=p+'%';pctEl.textContent=p+'%';track.setAttribute('aria-valuenow',p);label.textContent=p<30?'Sending image…':'Measuring the picture…'},180);
 try{
  const fd=new FormData();fd.append('image',currentFile);
  let resp;try{resp=await fetch('/api/predict',{method:'POST',body:fd})}catch(e){throw new Error('Could not reach the FishCare server. Is it still running?')}
  const data=await resp.json().catch(()=>({}));
  if(!resp.ok)throw new Error(data.error||'The scan failed. Please try again.');
  clearInterval(tick);bar.style.width='100%';pctEl.textContent='100%';track.setAttribute('aria-valuenow',100);label.textContent='Done';
  renderResult(data);announce('Scan complete. Closest match: '+data.label);loadHistory();
 }catch(err){
  clearInterval(tick);box.style.display='none';uploadError(err.message);announce(err.message);
 }finally{
  clearInterval(tick);running=false;scanBtn.setAttribute('aria-disabled','false');scanBtn.textContent='Scan again →';
 }
});

/* scan history (stored by the server) */
function recId(id){return 'FC-'+String(id).padStart(4,'0')}
let HISTORY_CACHE=[];
function historyFilters(){
 const q=($('#historySearch')?.value||'').trim().toLowerCase();
 const st=$('#historyStatus')?.value||'all';
 return HISTORY_CACHE.filter(s=>{
  const hay=((s.label||'')+' '+(s.original_name||'')+' '+recId(s.id)).toLowerCase();
  return (!q||hay.includes(q)) && (st==='all'||s.status===st);
 });
}
function renderHistory(scans){
 const grid=$('#historyGrid');if(!grid)return;grid.replaceChildren();
 HISTORY_CACHE=scans||[];
 const shown=historyFilters();
 $('#historyCount').textContent=shown.length+(shown.length===1?' record':' records');
 if(!HISTORY_CACHE.length){const e=el('div','history-empty');e.append(el('strong',null,'No scans yet'),el('span',null,'Scan a fish picture and it will appear here.'));grid.append(e);return}
 if(!shown.length){const e=el('div','history-empty');e.append(el('strong',null,'No matching scans'),el('span',null,'Try another search or status filter.'));grid.append(e);return}
 shown.forEach(s=>{
  const card=el('article','history-visual-card');
  const iw=el('div','history-visual-image');const img=document.createElement('img');img.src='/scan-image/'+s.id;img.alt='Scanned picture '+recId(s.id);img.loading='lazy';
  iw.append(img,el('span','history-record-id',recId(s.id)),el('span','history-photo-label',STATUS_TEXT[s.status]||s.status));
  const body=el('div','history-visual-body');
  const head=el('div','history-visual-head');head.append(el('h3',null,s.label),el('span','status'+(s.status==='confident'?'':s.status==='unusual'?' bad':' review'),pct(s.confidence)));
  const msg=s.status==='unusual'?'Flagged as an unusual picture, so this result is unreliable.':s.status==='uncertain'?'The model was not sure about this picture.':'Closest match among the known conditions. Not a diagnosis.';
  const meta=el('div','history-meta');meta.append(el('span',null,'◷ '+new Date(s.created_at).toLocaleString()),el('span',null,s.original_name||'picture'));
  const act=el('div','history-card-actions');
  const v=el('button','table-action','View in library');v.type='button';v.onclick=()=>openInLibrary(s.label);
  const d=el('button','table-action','Delete');d.type='button';d.onclick=async()=>{if(!confirm('Delete this scan and its stored picture?'))return;try{const r=await fetch('/api/history/'+s.id,{method:'DELETE'});if(!r.ok)throw new Error();showToast(recId(s.id)+' deleted.')}catch(e){showToast('Could not delete that record.')}loadHistory()};
  act.append(v,d);body.append(head,el('p',null,msg),meta,act);card.append(iw,body);grid.append(card);
 });
}
async function loadHistory(){
 const grid=$('#historyGrid');if(!grid)return;
 try{const r=await fetch('/api/history');if(!r.ok)throw new Error();renderHistory((await r.json()).scans||[])}
 catch(e){grid.replaceChildren(el('div','history-empty','Could not load the scan history.'))}
}
window.fcLoadHistory=loadHistory;loadHistory();
$('#historySearch')?.addEventListener('input',()=>renderHistory(HISTORY_CACHE));
$('#historyStatus')?.addEventListener('change',()=>renderHistory(HISTORY_CACHE));

/* care routine progress */
const checks=$$('.routine-list input');
function routineProgress(){$('#routineProgress').textContent=checks.filter(c=>c.checked).length+' of '+checks.length+' checks done today'}
checks.forEach(c=>c.addEventListener('change',routineProgress));routineProgress();
$('#noticeBtn').onclick=()=>showToast('You are all caught up — no new notifications.');
/* accessibility studio dialog */
const fab=$('#accessFab'),dlg=$('#accessPanel');
function openDlg(){dlg.classList.add('open');fab.setAttribute('aria-expanded','true');$('#closeAccess').focus()}
function closeDlg(){dlg.classList.remove('open');fab.setAttribute('aria-expanded','false');fab.focus()}
fab.onclick=()=>dlg.classList.contains('open')?closeDlg():openDlg();$('#closeAccess').onclick=closeDlg;
/* reading guide */
const guide=$('#readingGuide');
document.addEventListener('mousemove',e=>{if(prefs.guide)guide.style.top=(e.clientY-26)+'px'},{passive:true});
document.addEventListener('focusin',e=>{if(!prefs.guide)return;const r=e.target.getBoundingClientRect();guide.style.top=(r.top+r.height/2-26)+'px'});
/* clicks for generated controls */
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.pref){prefs[b.dataset.pref]=!prefs[b.dataset.pref];applyPrefs()}
 else if(b.dataset.step){if(b.getAttribute('aria-disabled')==='true')return;prefs.scale+=+b.dataset.step;applyPrefs()}
 else if('reset'in b.dataset){stopSpeech();Object.assign(prefs,defaults);applyPrefs();announce('Accessibility options reset to defaults')}
 else if(b.dataset.speech){speech(b.dataset.speech)}
 else if(b.closest('.region-picker')){const r=REGIONS[+b.dataset.i];showRegion(r[0],r[1])}
});
document.addEventListener('change',e=>{if(e.target.classList.contains('speed-sel')){prefs.speed=+e.target.value;applyPrefs()}});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&dlg.classList.contains('open'))closeDlg();
 if(e.altKey&&!e.ctrlKey&&!e.metaKey){
  if(e.code==='KeyA'){e.preventDefault();dlg.classList.contains('open')?closeDlg():openDlg()}
  const m=/^Digit([1-8])$/.exec(e.code);if(m){e.preventDefault();showScreen(SCREENS[m[1]-1])}
 }
});

/* Daily care checklist progress */
(function(){
 const checks=[...document.querySelectorAll('.routine-list input[type="checkbox"]')];
 const label=document.getElementById('routineProgress');
 const bar=document.getElementById('routineProgressBar');
 function update(){const done=checks.filter(x=>x.checked).length;if(label)label.textContent=`${done} of ${checks.length} observations completed`;if(bar)bar.style.width=(checks.length?done/checks.length*100:0)+'%';}
 checks.forEach(x=>x.addEventListener('change',update));update();
})();

/* Disease library interactions: filter, search, expand field notes, and image lightbox */
(function(){
 const grid=document.getElementById('conditionGrid');
 if(!grid)return;
 const cards=[...grid.querySelectorAll('.library-card')];
 const search=document.getElementById('conditionSearch');
 const filters=[...document.querySelectorAll('[data-library-filter]')];
 const empty=document.getElementById('libraryNoResults');
 let active='all';
 function update(){
  const q=(search?.value||'').trim().toLowerCase();let visible=0;
  cards.forEach(card=>{const category=card.dataset.class;const matchesCategory=active==='all'||active===category;const matchesSearch=!q||(card.dataset.search+' '+card.innerText).toLowerCase().includes(q);const show=matchesCategory&&matchesSearch;card.hidden=!show;if(show)visible++});
  if(empty)empty.hidden=visible!==0;
 }
 filters.forEach(btn=>btn.addEventListener('click',()=>{active=btn.dataset.libraryFilter;filters.forEach(f=>{const on=f===btn;f.classList.toggle('active',on);f.setAttribute('aria-pressed',String(on))});update()}));
 search?.addEventListener('input',update);
 grid.addEventListener('click',e=>{const more=e.target.closest('.library-more');if(more){const card=more.closest('.library-card');const expanded=card.classList.toggle('expanded');more.setAttribute('aria-expanded',String(expanded));more.querySelector('span').textContent=expanded?'−':'＋';more.firstChild.textContent=expanded?'Close field notes ':'Open field notes ';return;}
  const zoom=e.target.closest('.image-expand');if(zoom){const card=zoom.closest('.library-card');const img=card.querySelector('.library-image-wrap img');const box=document.getElementById('conditionLightbox');const big=document.getElementById('conditionLightboxImage');big.src=img.src;big.alt=img.alt;document.getElementById('conditionLightboxCaption').textContent=card.querySelector('h3').innerText+' · training photograph';box.hidden=false;document.getElementById('closeConditionImage').focus();}
 });
 const lightbox=document.getElementById('conditionLightbox');const close=document.getElementById('closeConditionImage');
 function closeBox(){lightbox.hidden=true;const last=document.querySelector('.image-expand:focus');if(last)last.focus()}
 close?.addEventListener('click',closeBox);lightbox?.addEventListener('click',e=>{if(e.target===lightbox)closeBox()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&lightbox&&!lightbox.hidden)closeBox()});
 update();
})();

