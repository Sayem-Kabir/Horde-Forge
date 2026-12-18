// Draw at native pixel resolution. A seeded landscape keeps the scenery stable.
function painter(canvas){
  const c = canvas.getContext('2d')
  return (color,x,y,w=1,h=1)=>{
    c.fillStyle=color
    c.fillRect(Math.floor(x),Math.floor(y),w,h)
  }
}
function landscape(){
  const r=painter(document.querySelector('#valley'))
  let seed=163
  const random=n=>Math.floor((seed=seed*16807%2147483647)/2147483647*n)
  const sky=['#89caff','#96d2ff','#a1daff','#afe0ff','#bde7ff','#d3efff']
  sky.forEach((s,i)=>r(s,0,i*14,432,15))
  function cloud(x,y,w){
    for(let i=0;i<w;i+=3){
      const h=2+2*Math.floor((Math.sin(i*.22)+1)*1.3+Math.sin(i/w*Math.PI)*4)
      r('#dff4ff',x+i,y-h,4,h)
      r('#fffdf3',x+i,y-h,4,h-3)
    }
    r('#fffdf3',x-6,y-3,w+12,1)
  }
  ;[[0,24,49],[62,38,31],[115,17,45],[230,32,41],[305,16,26],[381,31,56],[186,47,19]].forEach(a=>cloud(...a))
  for(let i=0;i<22;i++)r('#eaf9ff',random(432),random(48),3+random(10))
  for(const [x,y] of [[65,18],[72,14],[80,20],[274,13],[280,10],[366,32]]){
    r('#5378a6',x,y,2);r('#5378a6',x+2,y+1);r('#5378a6',x+3,y,2)
  }
  function mountain(x,y,w){
    for(let i=-w;i<w;i++){
      const a=Math.abs(i),h=Math.floor(a*.83+Math.sin(i*.39)*1.3+random(2))
      const b=y+h
      if(b>100)continue
      const shade=i>Math.sin(h*.2)*4
      r(shade?'#819bda':'#a0b9ec',x+i,b,1,104-b)
      if(h<14+Math.sin(i*.8)*3)r(shade?'#dceaff':'#f8fcff',x+i,b,1,Math.max(1,Math.floor(13-h+Math.sin(i*.76)*4)))
    }
  }
  ;[[25,34,90],[52,48,60],[132,39,73],[154,27,83],[183,46,74],[263,45,65],[286,34,81],[312,48,65],[375,28,92],[404,45,80]].forEach(a=>mountain(...a))
  for(let i=0;i<432;i++){
    const y=65+Math.sin(i*.052)*6+Math.sin(i*.12)*3
    r('#669cc3',i,y,1,45)
    r('#508ea4',i,77+Math.sin(i*.07)*5-random(5),1,38)
    r('#57af95',i,84+Math.sin(i*.038)*6-random(4),1,32)
  }
  function pine(x,y,h,dark,mid,light){
    r('#674456',x-1,y-6,3,7)
    for(let j=0;j<h-4;j++){
      const w=Math.floor(j*.23+(j%8)*.49)
      r(dark,x-w,y-h+j,w*2+1)
      if(j%8<6)r(mid,x-w,y-h+j,w+1+random(2))
      if(j%8<4)r(light,x-w,y-h+j,Math.ceil(w*.52))
    }
  }
  for(let i=0;i<432;i+=6)pine(i,96,12+random(19),'#398b86','#48a78c','#6bc294')
  r('#a3dd70',0,94,432,46)
  for(const x of [0,14,30,51,122,144,167,247,272,299,375,392,410,429]){
    pine(x,96,(x<40||x>390?45:24)+random(20),'#246273','#2f9278','#6bc572')
  }
  for(let i=0;i<432;i++){
    const y=98+Math.sin(i*.043)*3
    r('#83cc61',i,y,1,36)
    r('#67b955',i,119+Math.sin(i*.064)*3,1,24)
    r('#489f56',i,132+Math.sin(i*.09)*3-random(3),1,12)
  }
  for(let i=0;i<950;i++){
    const x=random(432),y=97+random(44)
    r(['#bbeb76','#61af50','#83cf56','#d7ec75'][random(4)],x,y,random(4)+1)
  }
  for(const x of [0,367]){
    for(const y of [92,99]){
      r('#845141',x,y,65,4);r('#f6b366',x,y,65,2)
    }
    for(let i=x+1;i<x+65;i+=15){
      r('#724746',i,87,5,19);r('#c47c4c',i,87,4,17);r('#ffd184',i,87,4,2)
      r('#754538',i+2,92);r('#754538',i+2,100)
    }
  }
  for(let i=0;i<87;i++){
    const x=random(432),y=104+random(36)
    r('#338354',x,y,1,4);r('#338354',x-1,y+2)
    const petal=['#fffef1','#ff8994','#ffcb38','#fff8e4'][random(4)]
    r(petal,x-1,y,3);r(petal,x,y-1,1,3);r('#f89a32',x,y)
  }
}
landscape()

// A shared chassis with a headset, construction helmet or magnifying glass.
function robot(canvas,id){
  const r=painter(canvas)
  const ink='#21223e',white='#fff9ed'
  const [base,hi,lo]=[['#9a77ff','#d4c0ff','#6244be'],['#ff9743','#ffd589','#d45423'],['#30cfb2','#98fce0','#078a85']][id]
  function plate(x,y,w,h,color,light,shade){
    r(ink,x+1,y,w-2,h);r(ink,x,y+1,w,h-2)
    r(color,x+1,y+1,w-2,h-2)
    r(light,x+2,y+1,w-4);r(shade,x+2,y+h-2,w-4)
    r(shade,x+w-2,y+2,1,h-4)
  }
  for(const x of [9,18])plate(x,26,6,6,base,hi,lo)
  plate(8,19,16,10,base,hi,lo)
  plate(4,21,6,7,base,hi,lo);plate(22,21,6,7,base,hi,lo)
  r(ink,12,22,8,4);r(hi,13,23,4,2);r(white,18,23)
  plate(2,11,28,8,base,hi,lo)
  plate(5,6,22,15,base,hi,lo)
  plate(7,9,18,10,ink,'#404564','#151629')
  for(const x of [11,19]){
    r(hi,x,12,2,4);r(white,x,12,2,2)
  }
  r(base,9,16,2);r(base,21,16,2)
  if(id===1){
    plate(7,3,18,7,base,hi,lo);plate(13,1,6,8,base,hi,lo)
    plate(4,7,24,4,base,hi,lo)
    r(hi,15,3,2,4)
  }else{
    r(ink,15,3,2,4);plate(13,0,6,5,base,hi,lo)
    if(id===0){
      r(ink,3,17,2,4);r(ink,4,20,7,2);plate(9,19,5,4,hi,white,lo)
    }else{
      for(let i=0;i<6;i++)r(ink,26+i,22+i,2,3)
      plate(21,15,10,10,'#7ecff5',white,'#519ad2')
      r(white,23,18,2,2);r(white,25,17)
    }
  }
}
robot(document.querySelector('#mark'),0)
