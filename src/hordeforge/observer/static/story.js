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
const steps=[
  [0,'plan','Plan','Making a plan','The planner gives the builder a job and asks the checker to test it independently.'],
  [1,'build','Build','Building the first version','The builder creates a tool that finds risky software and recommends upgrades.'],
  [2,'check','Check','Two problems found','All eight standard tests pass, but the checker finds two kinds of bad data the tool accepts.'],
  [1,'fix','Repair','Fixing both problems','The builder makes the tool reject broken page requests and invalid saved records.'],
  [2,'pass','Retest','Both fixes work','The checker tries both bad inputs again. The tool rejects them and keeps the previous data safe.'],
  [0,'flag','Finish','Stage 1 complete','The planner reports success. Separate tests confirm all eight checks pass.']
]
let step=0,timer=null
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
  steps.forEach(([actor,key,label,title],j)=>{
    if(actor!==i)return
    const action=document.createElement('button')
    action.innerHTML=icon(key)+title+' →'
    action.onclick=()=>{$('dialog').close();location.hash='story';seek(j);$('#play').focus()}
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
steps.forEach(([,key,label],i)=>{
  const b=document.createElement('button')
  b.innerHTML='<span>'+icon(key)+'</span>'+label
  b.onclick=()=>seek(i)
  $('#steps').append(b)
})
const last=steps.length-1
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
  $('#count').textContent='Step '+(step+1)+' of '+steps.length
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
  $('#play').innerHTML=timer?icon('pause')+'Pause':icon('play')+(step===last?'Replay':step?'Resume':'Play story')
}
function stop(){
  clearInterval(timer)
  timer=null
  display()
}
function seek(i){step=i;stop()}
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
  const [title,line,label]=demo[i]
  $('#example').innerHTML='<strong>'+title+'</strong><p>'+line+'</p>'
  $('#demo').textContent=label
  $('#demo').onclick=()=>example((i+1)%demo.length)
}
$('#example').setAttribute('aria-live','polite')
example(0)
function route(){
  const hash=['#agents','#results'].includes(location.hash)?location.hash:'#story'
  stop()
  document.querySelectorAll('section').forEach(el=>el.hidden=el!==$(hash))
  document.querySelectorAll('nav a').forEach(el=>el.setAttribute('aria-current',el.hash===hash?'page':'false'))
  requestAnimationFrame(()=>window.scrollTo(0,0))
}
window.addEventListener('hashchange',route)
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
route()
