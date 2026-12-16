const el = s => document.querySelector(s)
const roles = ['Boss','Generator A','Discriminator A']
const descriptions = ['Plans and assigns work','Implements and repairs candidates','Independently verifies frozen candidates']
let replay = null
function select(){
  const key = location.hash.slice(1) || 'floor'
  const selected = replay?.events.find(e=>key==='message'+e.seq)
  const idx = selected ? roles.indexOf(selected.actor) : roles.findIndex((_,i)=>key==='seat'+i)
  if(replay){
    const actor = roles[idx]
    const latest = selected || replay.events.filter(e=>e.actor===actor).at(-1)
    el('#selection').textContent = actor || 'Practice evidence'
    el('#detail').textContent = actor ? (latest?.action || 'Awaiting handoff') : (replay.practice || 'P04')+' / Archived BAND messages'
    el('#digest').textContent = replay.digest
    el('#room').textContent = replay.room
    el('#candidate').textContent = latest?.candidate || (actor ? 'None' : replay.events.filter(e=>e.candidate).at(-1)?.candidate || 'None')
  } else {
  el('#selection').textContent = roles[idx] || 'Input manifest'
  el('#detail').textContent = idx<0 ? 'Stage 1 source captured for review.' : descriptions[idx]+'. No assignment recorded.'
  }
  document.querySelectorAll('button.seat').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===idx)))
  document.querySelectorAll('nav a').forEach(a=>a.hash==='#'+(idx<0?key:'inputs') ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'))
  el('aside').classList.toggle('open',idx>=0)
  if(idx>=0 && innerWidth<800)el('aside').scrollIntoView()
}
function closeInspector(){location.hash='floor'; el('nav a').focus()}
try {
  const identity = await fetch('/run.json')
  if(!identity.ok)throw Error()
  const {run} = await identity.json()
  if(run===null){
    el('#mode').textContent='EMPTY'
    el('#notice').textContent='No run selected. Start the observer with a run ID to view its snapshot.'
  } else {
    await render(run)
  }
} catch {
  el('#mode').textContent='UNAVAILABLE'
  el('#notice').textContent='Snapshot unavailable. Check the local projection and reload.'
}
async function render(run){
  const response = await fetch('/api/v1/runs/'+encodeURIComponent(run)+'/snapshot')
  if(!response.ok)throw Error()
  const s = await response.json()
  if(run.startsWith('release-') && s.mode==='release' && s.run===run && s.v===1){
    return releaseView(s)
  }
  if(s.run!==run || s.v!==1 || !['mock','preflight','replay','check'].includes(s.mode) || !run.startsWith(s.mode+'-'))throw Error()
  if(s.mode==='replay' || s.mode==='check'){
    replay=s
    el('#mode').textContent='PRACTICE REPLAY'
    el('h1').textContent=(s.practice || 'P04')+' / Private practice'
    el('nav a[href="#inputs"]').textContent='Evidence'
    el('footer').firstChild.textContent='Read only / Archived BAND export '
    el('#track').textContent=s.practice==='P07'?'Toy counter / Stage 1':'Elapsed time / single stage'
    el('#digest').previousElementSibling.textContent='REPAIR PATCH SHA-256'
    for(const [id,title] of [['room','BAND ROOM'],['candidate','CANDIDATE SHA-256']]){
      const label=document.createElement('small')
      label.textContent=title
      const code=document.createElement('code')
      code.id=id
      el('aside').append(label,code)
    }
  } else {
  el('#mode').textContent=s.mode==='mock'?'MOCK':'PREFLIGHT'
  el('#run').textContent=run
  el('#track').textContent=s.track
  el('#digest').textContent=s.digest
  el('time').textContent=s.utc
  }
  roles.forEach((role,i)=>{
    const b=document.createElement('button')
    b.className='seat'
    b.textContent=role
    const state=document.createElement('span')
    state.textContent='UNASSIGNED'
    b.append(state)
    b.onclick=()=>{location.hash='seat'+i}
    el('.nodes').append(b)
  })
  const close=document.createElement('button')
  close.textContent='Close inspector'
  close.onclick=closeInspector
  el('aside').append(close)
  window.addEventListener('keydown',e=>{if(e.key==='Escape')closeInspector()})
  window.addEventListener('hashchange',select)
  el('#notice').hidden=true
  el('.layout').hidden=false
  if(replay)showReplay(s)
  if(s.mode==='check')follow(s)
  select()
}

function showReplay(s){
  replay=s
  const last=s.events.at(-1)
  el('#floor .bar span').textContent=last.action
  el('.gate').textContent='Kernel / Verified archive'
  document.querySelectorAll('.gate')[1].textContent=s.offline_passed && s.as_of_seq===6 ? 'Offline build and restart passed / Practice only' : 'Practice only / No release'
  document.querySelectorAll('.seat span').forEach((n,i)=>{
    n.textContent=s.events.filter(e=>e.actor===roles[i]).at(-1)?.action || 'Waiting'
  })
  const log=el('#events')
  log.querySelectorAll('.event,p,button').forEach(n=>n.remove())
  log.querySelector('.bar span').textContent=s.as_of_seq+' / 6 archived messages'
  for(const e of s.events){
    const a=document.createElement('a')
    a.className='event'
    a.href='#message'+e.seq
    a.textContent=e.seq+' · '+e.actor+' / '+e.action
    for(const value of [e.utc,e.message,e.candidate]){
      if(!value)continue
      const c=document.createElement('code')
      c.textContent=value
      a.append(c)
    }
    log.append(a)
  }
  if(s.mode==='check'){
    log.querySelector('.bar span').textContent='6 archived BAND messages'
  } else if(s.as_of_seq===6){
    const play=document.createElement('button')
    play.textContent='Replay handoffs'
    play.onclick=()=>playArchive(s)
    log.append(play)
  }
  select()
}

function playArchive(snapshot){
  el('#events button').remove()
  let cursor=0, retries=0
  const queue=[]
  const restore=()=>{
    clearInterval(timer)
    showReplay(snapshot)
    el('#notice').hidden=false
    el('#notice').textContent='Replay interrupted. Showing the saved snapshot.'
  }
  const timer=setInterval(()=>{
    if(queue.length)showReplay(queue.shift())
    if(cursor===6 && !queue.length)clearInterval(timer)
  },700)
  function connect(){
    const stream=new EventSource('/api/v1/runs/'+snapshot.run+'/events?after='+cursor)
    stream.onmessage=event=>{
      try{
        const s=JSON.parse(event.data)
        if(s.v!==1 || s.run!==snapshot.run || s.mode!=='replay' || s.as_of_seq!==Number(event.lastEventId))throw Error()
        if(s.as_of_seq<=cursor)return
        if(s.as_of_seq!==cursor+1 || JSON.stringify(s.events)!==JSON.stringify(snapshot.events.slice(0,cursor+1)))throw Error()
        queue.push({...snapshot,events:s.events,as_of_seq:++cursor})
        if(cursor===6)stream.close()
      }catch{
        stream.close()
        restore()
      }
    }
    stream.onerror=()=>{
      stream.close()
      if(++retries>3)restore()
      else setTimeout(connect,250*2**retries)
    }
  }
  el('#notice').hidden=true
  connect()
}

function follow(initial){
  const base='/api/v1/runs/'+initial.run
  const panel=document.createElement('section')
  panel.id='verification'
  const bar=document.createElement('div')
  bar.className='bar'
  const status=document.createElement('h2')
  status.setAttribute('role','status')
  const freshness=document.createElement('span')
  const detail=document.createElement('p')
  bar.append(status,freshness)
  panel.append(bar,detail)
  const lab=document.createElement('section')
  lab.id='lab'
  el('#floor').before(panel,lab)
  lab.hidden=true
  el('#mode').textContent=initial.fixture?'MOCK':'PRACTICE CHECK'
  el('#run').textContent=initial.run
  el('footer').firstChild.textContent='Read only / Local verification '
  el('#floor h2').textContent=initial.fixture?'Synthetic activity':'BAND history / P04'
  if(initial.fixture)el('h1').textContent='Observer load test'
  let seq=0, stream, retry, last=0, delay=500, stopped=false, generation=0
  function apply(s){
    if(s.run!==initial.run || s.v!==1 || s.mode!=='check' || s.digest!==initial.digest ||
       !Number.isInteger(s.as_of_seq) || s.as_of_seq<seq)throw Error()
    if(s.budget)drawLab(lab,s)
    seq=s.as_of_seq
    panel.dataset.sequence=String(seq)
    status.textContent=s.status==='Evidence returned'?'Independent check passed':s.status
    detail.textContent=s.report?'Report SHA-256 '+s.report:
      s.status==='Blocked'?'Verification stopped. No passing report.':'Stage 1 / Offline verification of the archived patch'
    detail.style.overflowWrap='anywhere'
  }
  function contact(){
    last=Date.now()
    delay=500
    freshness.textContent='Connected / 0s'
  }
  function recover(){
    if(stopped || retry)return
    generation++
    stream?.close()
    last=0
    freshness.textContent='Stale / reconnecting'
    retry=setTimeout(async()=>{
      retry=null
      if(stopped)return
      try{
        const r=await fetch(base+'/snapshot',{signal:AbortSignal.timeout(5000)})
        if(!r.ok)throw Error()
        const item=await r.json()
        if(stopped)return
        apply(item)
        open()
      }catch{recover()}
    },delay)
    delay=Math.min(8000,delay*2)
  }
  function open(){
    const id=++generation
    stream=new EventSource(base+'/stream?after='+seq)
    stream.onopen=()=>{if(id===generation)contact()}
    stream.addEventListener('heartbeat',()=>{if(id===generation)contact()})
    stream.addEventListener('reset',()=>{if(id===generation)recover()})
    stream.onerror=()=>{if(id===generation)recover()}
    stream.onmessage=e=>{
      if(id!==generation)return
      try{
        const s=JSON.parse(e.data)
        if(s.run!==initial.run || s.v!==1 || Number(e.lastEventId)!==s.as_of_seq)throw Error()
        if(s.as_of_seq<=seq)return
        if(s.as_of_seq!==seq+1)throw Error()
        apply(s)
        contact()
      }catch{recover()}
    }
  }
  window.addEventListener("offline",recover)
  const clock=setInterval(()=>{
    if(!last)return
    const age=Math.floor((Date.now()-last)/1000)
    if(age>32)recover()
    else freshness.textContent='Connected / '+age+'s'
  },1000)
  window.addEventListener('pagehide',()=>{
    stopped=true
    clearTimeout(retry)
    clearInterval(clock)
    stream?.close()
  },{once:true})
  apply(initial)
  freshness.textContent="Connecting"
  open()
}

function drawLab(lab,s){
  const b=s.budget
  if(b.cap-b.hold-b.spent-b.reserved!==b.available)throw Error()
  lab.hidden=false
  lab.replaceChildren()
  function line(tag,text,parent=lab){
    const node=document.createElement(tag)
    node.textContent=text
    parent.append(node)
    return node
  }
  const header=line('div','')
  header.className='bar'
  line('h2','Evidence lab',header)
  line('span','Stage 1 / Archived repair',header)
  for(const [label,index,count] of [['Baseline',1,s.baseline_failures],['Repair',3,s.repaired_failures]]){
    const link=line('a',label+' / '+(count==null?'Unverified':count.toLocaleString('en-US')+' failures'))
    const verdict=index===1?s.baseline_verdict:s.repair_verdict
    if(verdict && (count==null || verdict!=='UNTESTED'))link.append(' / '+verdict)
    link.className='event'
    link.href='#message'+s.events[index].seq
    line('code',s.events[index].candidate,link)
  }
  line('p','Local checks / '+b.spent+' spent / '+b.reserved+' reserved / '+b.hold+
       ' held for release / '+b.available+' available / '+b.cap+' total')
  line('p','Provider tokens / Unknown')
}

function releaseView(initial){
  const layout=el('.layout')
  const main=el('main')
  function add(parent,tag,text,id){
    const node=document.createElement(tag)
    node.textContent=text
    if(id)node.id=id
    parent.append(node)
    return node
  }
  layout.classList.add('release')
  el('#mode').textContent='TOY PRACTICE'
  el('#notice').hidden=true
  el('footer').firstChild.textContent='Read only / Local release check '
  el('footer span').textContent='No competition submission'
  const nav=el('nav')
  nav.replaceChildren()
  add(nav,'small','RELEASE')
  for(const [id,title] of [['gate','Readiness'],['refs','Git evidence'],['files','Package']]){
    add(nav,'a',title).href='#'+id
  }
  main.replaceChildren()
  add(main,'small',initial.run)
  add(main,'h1','Toy counter / Stage 1')
  function card(id,title){
    const section=add(main,'section','',id)
    const heading=add(section,'div','')
    heading.className='bar'
    add(heading,'h2',title)
    return section
  }
  const gate=card('gate','Release checks')
  const state=add(gate,'p','','release-state')
  state.setAttribute('role','status')
  const checks=add(gate,'p','','suite')
  const refs=card('refs','Accepted Git tree')
  const files=card('files','Practice package')
  const meta=el('aside')
  meta.replaceChildren()
  const freshness=add(meta,'p','','freshness')
  freshness.setAttribute('role','status')
  add(meta,'small','JOURNAL RECOVERY')
  const recovery=add(meta,'p','','recovery')
  add(meta,'small','REHEARSAL EVIDENCE')
  add(meta,'p','No live room linked to this fixture','entry-evidence')
  add(meta,'small','SUBMISSION')
  add(meta,'p','Unscored practice / Not submitted','submission')
  add(meta,'small','RELEASE REPORT / SHA-256')
  const report=add(meta,'code','','report')
  add(meta,'small','SCOPE')
  add(meta,'p','Local fixture. Official Toy Stage 1 tests only.')
  let seq=0,stopped=false
  function update(s){
    if(s.run!==initial.run || s.v!==1 || s.mode!=='release' || s.seq<seq)throw Error()
    seq=s.seq
    freshness.textContent='Connected / '+new Date().toLocaleTimeString()
    layout.classList.remove('stale')
    state.textContent=s.state
    checks.textContent=s.checks.length===2 ?
      'Fresh build / '+s.checks[0]+' passed     ·     Clean restart / '+s.checks[1]+' passed' :
      'Final suite pending'
    recovery.textContent=s.recovery
    report.textContent=s.report || 'Pending'
    for(const node of [refs,files])node.querySelectorAll('p,code').forEach(child=>child.remove())
    for(const [key,label] of [['revision','Commit'],['tree','Tree'],['evidence','Integration evidence']]){
      add(refs,'p',label)
      add(refs,'code',s[key] || 'Pending',key)
    }
    add(files,'p',s.package?'ZIP verified against accepted files':'Package pending')
    add(files,'code',s.package || 'Pending','package')
  }
  async function poll(){
    try{
      const response=await fetch('/api/v1/runs/'+initial.run+'/snapshot',{signal:AbortSignal.timeout(3500)})
      if(!response.ok)throw Error()
      const s=await response.json()
      if(s.seq!==seq || layout.classList.contains('stale'))update(s)
      else freshness.textContent='Connected / '+new Date().toLocaleTimeString()
    }catch{
      layout.classList.add('stale')
      freshness.textContent='Stale / reconnecting'
      state.textContent='Stale / last known result only'
    }
    if(!stopped)setTimeout(poll,2000)
  }
  window.addEventListener('pagehide',()=>{stopped=true},{once:true})
  layout.hidden=false
  update(initial)
  setTimeout(poll,2000)
}
