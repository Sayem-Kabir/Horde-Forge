const $ = selector => document.querySelector(selector)
const icons = {
  screen:'M3 4h18v13H3z M9 21h6m-3 0v-4 M10 8l4 2.5-4 2.5z',
  team:'M3 20v-1a6 5 0 0 1 12 0v1 M9 11a4 4 0 1 1 0-8 4 4 0 1 1 0 8 M16 4a4 4 0 0 1 0 7m1 4q4 0 4 5',
  chart:'M4 20v-6h3v6z M11 20V9h3v11z M18 20V4h3v16z',
  history:'M3 5v5h5 M3 10a9 9 0 1 1 1 7 M12 7v5l3 2',
  clock:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18 M12 7v5l3 2',
  motion:'M2 9h6m-4 6h4m2-3h2m2-7 7 7-7 7',
  back:'M6 5v14 M18 5 8 12l10 7z',next:'M18 5v14 M6 5l10 7-10 7z',
  play:'M6 4v16l13-8z',pause:'M6 5h4v14H6z M14 5h4v14h-4z',
  close:'M5 5l14 14M5 19 19 5',sliders:'M3 7h5m4 0h9M3 17h10m4 0h4M8 5h4v4H8z M13 15h4v4h-4z',
  plan:'M9 5H5v16h14V5h-4 M9 3h6v4H9z M9 12h6m-6 4h4',
  build:'M8 7l-6 5 6 5m8-10 6 5-6 5M14 4l-4 16',
  check:'M10 3a7 7 0 1 0 0 14 7 7 0 1 0 0-14M15 15l6 6',
  fix:'M14 6a5 5 0 0 0-2 6l-9 7 3 3 8-8a6 6 0 0 0 7-8l-4 4-3-3 3-4z',
  pass:'M12 2l9 4v6q-1 6-9 10-8-4-9-10V6z M8 12l3 3 5-6',
  flag:'M5 21V4q4-3 8 0t7 0v10q-3 3-7 0t-8 0'
}
function icon(key){
  return '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24"><path d="'+icons[key]+'"/></svg>'
}
document.querySelectorAll('[data-icon]').forEach(node=>node.insertAdjacentHTML('afterbegin',icon(node.dataset.icon)))

// Plain-language summaries of the archived Stage 1 run in PHASE6.md and PHASE7.md.
const agents=[
  ['Planner','Boss','Divides the work and reports the final result.'],
  ['Builder','Generator A','Writes the software and fixes problems.'],
  ['Checker','Discriminator A','Tests the work independently and flags mistakes.']
]
const archiveSteps=[
  [0,'plan','Plan','Making a plan','The planner gives the builder a job and asks the checker to test it independently.'],
  [1,'build','Build','Building the first version','The builder creates a tool that finds risky software and recommends upgrades.'],
  [2,'check','Check','Two problems found','All eight standard tests pass, but the checker finds two kinds of bad data the tool accepts.'],
  [1,'fix','Repair','Fixing both problems','The builder makes the tool reject broken page requests and invalid saved records.'],
  [2,'pass','Retest','Both fixes work','The checker tries both bad inputs again. The tool rejects them and keeps the previous data safe.'],
  [0,'flag','Finish','Stage 1 complete','The planner reports success. Separate tests confirm all eight checks pass.']
]
let steps=archiveSteps,step=0,timer=null,last=steps.length-1,stamps=[]
const motion=$('#motion')
function setMotion(value){
  if(!value)$('#parcel')?.remove()
  document.body.classList.toggle('still',!value)
  motion.innerHTML=icon('motion')+'Motion '+(value?'on':'off')
  motion.setAttribute('aria-pressed',String(value))
}
setMotion(!matchMedia('(prefers-reduced-motion: reduce)').matches)
motion.onclick=()=>setMotion(document.body.classList.contains('still'))
function portrait(i){
  const c=document.createElement('canvas')
  c.width=c.height=32
  c.setAttribute('aria-hidden','true')
  robot(c,i)
  return c
}
function bio(i){
  const [name,role,desc]=agents[i]
  $('#bio').innerHTML='<h2 id="name">'+name+'</h2><p>'+desc+'</p><small>Recorded as '+role+'</small>'
  $('#bio').prepend(portrait(i))
  if(!steps.some(([actor])=>actor===i)){
    const empty=document.createElement('p')
    empty.textContent='No handoffs recorded for this role.'
    $('#bio').append(empty)
  }
  steps.forEach(([actor,key,label,title],j)=>{
    if(actor!==i)return
    const action=document.createElement('button')
    action.innerHTML=icon(key)+title+' →'
    action.onclick=()=>{
      $('dialog').close()
      location.hash='story'
      seek(j)
      requestAnimationFrame(()=>$('#steps').children[j].focus({preventScroll:true}))
    }
    $('#bio').append(action)
  })
  stop()
  $('dialog').showModal()
}
$('#close').onclick=()=>$('dialog').close()
agents.forEach(([name,role,desc],i)=>{
  const actor=document.createElement('button')
  actor.className='agent'
  actor.innerHTML='<span>'+name+'</span>'
  actor.append(portrait(i))
  actor.onclick=()=>bio(i)
  $('#cast').append(actor)
  const card=document.createElement('button')
  card.innerHTML='<strong>'+name+'</strong><p>'+desc+'</p><b>View work →</b>'
  card.prepend(portrait(i))
  card.onclick=()=>bio(i)
  $('#team').append(card)
})
function timeline(){
  $('#steps').replaceChildren()
  $('#steps').style.gridTemplateColumns='repeat('+steps.length+',1fr)'
  steps.forEach(([,key,label],i)=>{
  const b=document.createElement('button')
  b.innerHTML='<span>'+icon(key)+'</span>'+label
  b.onclick=()=>seek(i)
  $('#steps').append(b)
  })
  last=steps.length-1
}
function handoff(from,to){
  $('#parcel')?.remove()
  if(document.body.classList.contains('still'))return
  const parcel=document.createElement('span')
  parcel.id='parcel'
  parcel.setAttribute('aria-hidden','true')
  $('#world').append(parcel)
  const offset=index=>$('#cast').clientWidth*(index-1)/3
  const start=offset(steps[from][0]),end=offset(steps[to][0])
  const flight=parcel.animate([
    {transform:'translate('+start+'px,0) scale(.5)',opacity:0},
    {transform:'translate('+(start+end)/2+'px,-32px)',opacity:1,offset:.46},
    {transform:'translate('+end+'px,0) scale(.7)',opacity:0}
  ],{duration:930,easing:'ease-in-out'})
  flight.onfinish=()=>parcel.remove()
}
let shown=0
function display(){
  if(step===shown+1)handoff(shown,step)
  else if(step!==shown)$('#parcel')?.remove()
  shown=step
  const [active,,,heading,line]=steps[step]
  $('#count').textContent='Step '+(step+1)+' of '+steps.length+(stamps[step]?' · '+stamps[step]:'')
  $('#heading').textContent=heading
  $('#line').textContent=line
  if(step===last)$('#line').insertAdjacentHTML('beforeend',' <a href="#results">See results →</a>')
  Array.from($('#cast').children).forEach((el,i)=>{
    el.classList.toggle('active',i===active)
    el.setAttribute('aria-label',agents[i][0]+(i===active?', active':'')+', view work')
  })
  Array.from($('#steps').children).forEach((el,i)=>{
    el.setAttribute('aria-current',i===step?'step':'false')
    el.classList.toggle('past',i<step)
  })
  $('#prev').disabled=step===0
  $('#next').disabled=step===last
  $('#play').disabled=last===0
  $('#play').innerHTML=timer?icon('pause')+'Pause':icon('play')+(step===last?'Replay':step?'Resume':'Play story')
}
function stop(){
  clearInterval(timer)
  timer=null
  display()
}
function seek(i){step=Math.min(last,Math.max(0,i));stop()}
$('#prev').onclick=()=>seek(step-1)
$('#next').onclick=()=>seek(step+1)
$('#play').onclick=()=>{
  if(timer)return stop()
  if(step===last)step=0
  timer=setInterval(()=>{
    if(++step===last)stop()
    else display()
  },6200)
  display()
}
const demo=[
  ['One risk found','Billing uses version 1.0.0 of a vulnerable library. The team has one upgrade slot.','Find an upgrade'],
  ['Upgrade recommended','The tool picks version 1.10.0. The risk stays open until a new scan confirms the upgrade.','Check the next scan'],
  ['No open risks','The next scan confirms billing uses version 1.10.0. The tool clears the warning.','Try again']
]
function example(i){
  document.querySelectorAll('#journey li').forEach((el,j)=>{
    el.setAttribute('aria-current',i===j?'step':'false')
    el.classList.toggle('done',j<i)
  })
  const [title,line,label]=demo[i]
  const heading=document.createElement('strong')
  heading.textContent=title
  const text=document.createElement('p')
  text.textContent=line
  $('#example').replaceChildren(heading,text)
  $('#demo').textContent=label
  $('#demo').onclick=()=>offline?example((i+1)%demo.length):loadBilling((i+1)%demo.length)
}
$('#example').setAttribute('aria-live','polite')
function route(){
  if($('main').hidden)return
  const hash=['#agents','#results'].includes(location.hash)?location.hash:'#story'
  stop()
  document.querySelectorAll('section').forEach(el=>el.hidden=el!==$(hash))
  document.querySelectorAll('nav a').forEach(el=>el.setAttribute('aria-current',el.hash===hash?'page':'false'))
  if(!runId){
    $('#more').href=hash==='#results'?'#story':'#results'
    $('#more').textContent=hash==='#results'?'Back to project →':'Explore results →'
    if(hash==='#results' && !offline)loadBilling(0)
    if(hash!=='#results')++billingRequest
  }
  requestAnimationFrame(()=>window.scrollTo(0,0))
}
window.addEventListener('hashchange',route)
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
// The file export is deliberately independent of the loopback observer.
const offline=document.body.hasAttribute('data-export')||location.protocol==='file:'
let runId=null, previous='', billingRequest=0
async function get(path){
  const res=await fetch(path,{cache:'no-store',signal:AbortSignal.timeout(3500)})
  if(!res.ok)throw Error(String(res.status))
  return res.json()
}
async function loadBilling(i){
  const request=++billingRequest
  $('#demo').disabled=true
  const label=$('#results .box p')
  try{
    const b=await get('/api/v1/workshop/billing')
    if(request!==billingRequest)return
    label.textContent=b.connected?'Connected to Exposure · Sample billing data':'Recorded Docker responses · Sample billing data'
    demo[0][1]='Billing uses version '+b.current+' of a vulnerable library. The team has one upgrade slot.'
    demo[1][1]='The tool picks version '+b.upgrade+'. A new scan must confirm the upgrade.'
    demo[2]=b.remaining===0
      ?['No open risks','The next scan confirms version '+b.upgrade+'. The tool clears the warning.','Try again']
      :['Risks remain','Open risks after the new scan: '+b.remaining,'Try again']
    example(i)
  }catch{
    if(request!==billingRequest)return
    label.textContent='Service unavailable'
    $('#example').textContent='The billing example could not be refreshed.'
    $('#demo').textContent='Retry'
    $('#demo').onclick=()=>loadBilling(i)
  }finally{
    if(request===billingRequest)$('#demo').disabled=false
  }
}
function clock(utc){return new Date(utc).toISOString().slice(11,19)+' UTC'}
function duration(times){
  const seconds=Math.round((Date.parse(times.at(-1))-Date.parse(times[0]))/1000)
  $('.row span').innerHTML=icon('clock')+Math.floor(seconds/60)+' min '+seconds%60+' sec'
}
function exposure(data){
  stamps=data.times.slice(1).map(clock)
  duration(data.times)
  $('.stats strong').textContent=data.passed+' / '+data.total
  $('#results details p:last-child').textContent='Exposure · Stage 1 · Revision '+data.revision.slice(0,7)+' · No hidden score available'
  $('#source').textContent='Exposure · Stage 1 · '+new Date(data.times[0]).toLocaleDateString('en-GB',{timeZone:'UTC'})
  $('.badge').innerHTML=icon('history')+'Run replay'
  $('#scope').textContent=(data.probe_failed?'The Stage 2 probe failed. ':'')+'Stages 2–4 remain unclaimed.'
}
const actions={
  Assigned:['plan','Plan','Work assigned','The planner divided the task between the builder and checker.'],
  Submitted:['build','Build','Ready for review','The builder sent the first version for testing.'],
  'Repair requested':['check','Check','Changes needed','The checker asked the builder for a repair.'],
  Resubmitted:['fix','Repair','Repair delivered','The builder sent the revised version for another check.'],
  Passed:['pass','Retest','Review passed','The checker approved the revised work.'],
  Unresolved:['check','Retest','Review incomplete','The checker could not confirm the repair.'],
  Reported:['flag','Finish','Outcome reported','The planner reported the result.'],
  'Reported unresolved':['flag','Report','Review incomplete','The planner reported that verification was still unresolved.']
}
function selectedRun(data){
  const mode=data.mode
  const label=({mock:'MOCK',preflight:'Preflight',replay:'Practice replay',check:'Practice check',release:'Practice release'})[mode]
  $('#story h1').textContent='Agent workshop'
  $('#more').href='/control'
  $('#more').textContent='Technical view →'
  const events=data.events||[]
  steps=events.map(e=>[agents.findIndex(a=>a[1]===e.actor),...actions[e.action]])
  const status=data.state||data.status||events.at(-1)?.action||'Inputs captured'
  if(!steps.length)steps=[[-1,'plan','Status',status,mode==='release'?'Package verification · '+data.recovery:'No agent handoffs recorded.']]
  stamps=events.map(e=>clock(e.utc))
  if(events.length>1)duration(events.map(e=>e.utc))
  else $('.row span').textContent=clock(data.utc||events[0].utc)
  $('.badge').textContent=label
  $('#source').textContent=label+' · '+(data.practice||data.run.split('-')[1].slice(0,6))
  $('#story>p').textContent=events.length?'Follow the recorded handoffs for this practice run.':'Observer status for the selected run.'
  $('#agents>p').textContent=events.length?'Pick an agent to inspect recorded work.':'No agent work has been recorded.'
  $('#results h1').textContent=label
  $('#results>p').textContent='Current status · '+status
  $('#results .box').hidden=true
  const results=$('#results .box:last-child')
  results.replaceChildren()
  const details=mode==='check'?['Original check · '+data.baseline_verdict,'Repair check · '+data.repair_verdict]:
    mode==='release'?['Recovery · '+data.recovery,'Recorded checks · '+(data.checks.join(', ')||'Pending')]:
    events.length?['Recorded handoffs · '+events.length,data.offline_passed?'Offline verification passed':'No offline pass recorded']:
    ['Inputs captured · '+data.track,'No checks recorded']
  for(const text of details){
    const line=document.createElement('p')
    line.textContent=text
    results.append(line)
  }
}
async function refresh(){
  try{
    const {run,studio}=await get('/run.json')
    if(!run && (studio || location.port==='8794')){
      $('.create-link').href=studio?'/studio/':'http://127.0.0.1:8795/'
      $('.create-link').hidden=false
    }
    if(previous && run!==runId){location.reload();return}
    const data=await get(run?'/api/v1/runs/'+encodeURIComponent(run)+'/snapshot':'/api/v1/workshop')
    if(run && data.run!==run)throw Error()
    const signature=JSON.stringify(data)
    const recovering=previous && $('#connection').textContent
    if(previous!==signature){
      const initial=!previous
      runId=run
      if(run)selectedRun(data)
      else exposure(data)
      timeline()
      step=run?last:0
      $('main').hidden=false
      if(initial)route()
      else stop()
      previous=signature
    }
    if(recovering && !run && !$('#results').hidden)loadBilling(0)
    $('#connection').textContent=''
  }catch(error){
    if(previous){
      stop()
      ++billingRequest
      $('#demo').disabled=true
    }
    $('#connection').textContent=previous?'Disconnected · Showing the last saved view. Retrying…':'Run unavailable · Retrying…'
    if(error.message==='404' && !previous){
      $('#connection').textContent='This observer has no workshop data. Select a saved run or open the offline replay.'
    }else if(!previous){
      $('#connection').textContent='The local run could not be verified. Check the observer and archive. Retrying…'
    }
  }finally{
    setTimeout(refresh,3000)
  }
}
if(offline){
  $('#connection').textContent=''
  $('.badge').innerHTML=icon('history')+'Offline replay'
  if(document.body.dataset.local){
    $('.create-link').href='http://127.0.0.1:8795/'
    $('.create-link').hidden=false
  }
  timeline()
  example(0)
  $('main').hidden=false
  route()
}else refresh()
