// The schedule is a view over the original tasks. Never renumber the stored course records.
function installSchedule(tasks,defaults,returnHome){
 if(!tasks.length)return
 const total=tasks.reduce((n,t)=>n+t.minutes,0)
 const trigger=document.createElement('button')
 trigger.textContent='调整时间';trigger.id='chooseTime'
 document.querySelector('header .tools').before(trigger)
 document.body.insertAdjacentHTML('beforeend',`
 <style>
 #timePanel{width:min(94%,620px);max-height:90dvh}#timePanel button{display:inline-block;width:auto;text-align:center}
 #timePanel input,#timePanel select{max-width:100%;min-width:0;border:1px solid var(--line);padding:7px;border-radius:8px;background:var(--bg);color:var(--ink);font:inherit}
 #timePanel label{display:flex;flex-direction:column;gap:6px;font-size:14px}
 #clockFields{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:10px}
 #slotList{max-height:43vh;overflow:auto}#slotList section{border-top:1px solid var(--line);padding:10px 0}
 #slotList .slotrow{display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:14px}
 #slotList button{flex-shrink:0;background:var(--mint);color:var(--accent)}
 #timePanel .goTime{background:var(--accent);color:var(--paper)}
 #timePanel h2{margin:0;font-size:20px}#budgetInfo{font-size:14px;margin:12px 0;padding:10px 14px}
 #timePanel .clockActions{display:flex;gap:5px;flex-wrap:wrap;justify-content:space-between;margin-top:10px}
 #timePanel #closeTime{float:right}#timePanel .meta{margin:6px 0}
 @media(max-width:480px){#clockFields{grid-template-columns:1fr 1fr}#clockFields label:last-child{grid-column:1/-1}#timePanel{padding:14px}#slotList{max-height:33vh}}
 </style>
 <dialog id="timePanel"><button id="closeTime">关闭</button><h2>我的学习时间</h2>
 <p class="meta">按原顺序分配全部任务。时刻不含休息，跨天的单元从上次进度继续。</p>
 <div id="clockFields"><label>学习天数<input type="number" id="spanDays" min="1" max="365" step="1"></label>
 <label>每天几分钟<input type="number" id="spanMinutes" min="1" max="1440" step="1"></label>
 <label>开始时间（可空）<input type="time" id="startClock"></label></div>
 <div class="tip" id="budgetInfo" aria-live="polite"></div><div class="bar"><select id="whichDay" aria-label="查看第几天"></select><span class="meta" id="isPreview"></span></div>
 <div id="slotList"></div><div class="clockActions"><button id="resetTime">预览原时长</button><button id="basePlan">原计划</button><button class="goTime" id="applyTime">应用并保存</button></div></dialog>`)
 const panel=$('timePanel'),dd=$('spanDays'),mm=$('spanMinutes'),cc=$('startClock'),choose=$('whichDay')
 let preview=[],changed=false,sel=0
 function fmt(n){return (Math.round(n/6)/10)+' 小时'}
 function clock(n){
  let offset=cc.value?cc.value.split(':').map(Number):[0,0]
  let m=n+offset[0]*60+offset[1]
  return (m>=1440?'次日 ':'')+String(Math.floor(m/60)%24).padStart(2,'0')+':'+String(m%60).padStart(2,'0')
 }
 function paint(){
  let slots=preview[sel]||[]
  $('isPreview').textContent=changed?'未应用的预览':state.clock?'已保存 · '+mm.value+' 分钟':'原始预算'
  $('slotList').innerHTML=slots.map((s,i)=>'<section><div class="meta">'+clock(s.start)+' – '+clock(s.end)+'　'+(s.end-s.start)+' 分钟</div><div class="slotrow"><span>'+esc(s.task.title)+(s.parts>1?' · 第 '+s.part+' / '+s.parts+' 段':'')+(s.task.done?.()?' ✓':'')+'</span><button data-open="'+i+'" '+(changed?'disabled':'')+'>打开 →</button></div></section>').join('')
  $('slotList').scrollTop=0
 }
 function calculate(edit){
  changed=edit
  const days=dd.valueAsNumber,minutes=mm.valueAsNumber,valid=dd.value&&mm.value&&dd.checkValidity()&&mm.checkValidity()&&cc.checkValidity()
  $('applyTime').disabled=!valid
  if(!valid){$('budgetInfo').textContent='请填写 1–365 天、每天 1–1440 分钟的整数。';choose.innerHTML='';$('slotList').innerHTML='';$('isPreview').textContent='';return}
  let cap=days*minutes,diff=cap-total
  $('budgetInfo').textContent=days+' 天 × '+minutes+' 分钟，共 '+fmt(cap)+'。'+(diff<0?'比原预算少 '+fmt(-diff)+'，同样内容需要约 '+(total/cap).toFixed(2)+' 倍的速度。按原速度约需 '+Math.ceil(total/minutes)+' 天。':diff>0?'比原预算多 '+fmt(diff)+'，可用于复述和订正。':'与原预算相同。')+(cc.value?' 每天 '+cc.value+' 开始。':' 时刻从 0:00 起算。')
  preview=Array.from({length:days},()=>[])
  let elapsed=0
  for(let t of tasks){
   let begin=elapsed,finish=elapsed+=t.minutes,segments=[]
   for(let n=Math.floor(begin*days/total);n<days&&n*total<finish*days;n++){
    let a=Math.max(0,Math.round((begin*days-n*total)*minutes/total))
    let b=Math.min(minutes,Math.round((finish*days-n*total)*minutes/total))
    if(b>a){let s={start:a,end:b,task:t,part:segments.length+1};segments.push(s);preview[n].push(s)}
   }
   for(let s of segments)s.parts=segments.length
   if(!segments.length){$('budgetInfo').textContent+=' 时间不足以给每项任务分配一分钟，请增加预算。';$('applyTime').disabled=true;choose.innerHTML='';$('slotList').innerHTML='';return}
  }
  sel=Math.min(sel,days-1)
  choose.innerHTML=preview.map((_,i)=>'<option value="'+i+'">第 '+(i+1)+' 天</option>').join('')
  choose.value=sel;paint()
 }
 function loadClock(cfg,dirty){
  dd.value=cfg.days;mm.value=cfg.minutes;cc.value=cfg.start||'';sel=cfg.selected??Math.min(state.day||0,cfg.days-1);calculate(dirty)
 }
 function open(){loadClock(state.clock||defaults,false);panel.showModal();panel.scrollTop=0}
 trigger.onclick=open
 $('closeTime').onclick=()=>panel.close()
 $('basePlan').onclick=()=>{panel.close();returnHome()}
 $('resetTime').onclick=()=>loadClock(defaults,true)
 for(let field of [dd,mm,cc])field.oninput=()=>calculate(true)
 choose.onchange=()=>{sel=Number(choose.value);if(!changed&&state.clock){state.clock.selected=sel;save()}paint()}
 $('applyTime').onclick=()=>{
  if($('applyTime').disabled)return
  state.clock={days:+dd.value,minutes:+mm.value,start:cc.value,selected:sel}
  changed=false;trigger.textContent='我的日程';save();paint()
 }
 $('slotList').onclick=e=>{
  const b=e.target.closest('button[data-open]')
  if(!b||changed)return
  let task=preview[sel][Number(b.dataset.open)].task
  panel.close();task.open()
 }
 if(state.clock){trigger.textContent='我的日程';open()}
}
