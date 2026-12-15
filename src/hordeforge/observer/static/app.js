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
    el('#detail').textContent = actor ? (latest?.action || 'Awaiting handoff') : 'P04 / Archived BAND messages'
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
  if(s.run!==run || s.v!==1 || !['mock','preflight','replay'].includes(s.mode) || !run.startsWith(s.mode+'-'))throw Error()
  if(s.mode==='replay'){
    replay=s
    el('#mode').textContent='PRACTICE REPLAY'
    el('h1').textContent='P04 / Private practice'
    el('nav a[href="#inputs"]').textContent='Evidence'
    el('footer').firstChild.textContent='Read only / Archived BAND export '
    el('#track').textContent='Elapsed time / single stage'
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
  select()
}

function showReplay(s){
  replay=s
  const last=s.events.at(-1)
  el('#floor .bar span').textContent=last.action
  el('.gate').textContent='Kernel / Verified archive'
  document.querySelectorAll('.gate')[1].textContent='Practice only / No release'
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
  if(s.as_of_seq===6){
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
