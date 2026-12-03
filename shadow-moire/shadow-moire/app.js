const el=id=>document.getElementById(id);
const steps=[0,62.5,125,187.5];
for(const group of ['sample','flat']){
  steps.forEach((step,k)=>{
    const label=document.createElement('label'), input=document.createElement('input');
    label.textContent=step+' μm '; input.type='file'; input.accept='image/png'; input.id=group+k;
    label.append(input); el(group).append(label);
  });
}
async function readFrame(file) {
  const header=new Uint8Array(await file.slice(0,29).arrayBuffer());
  if(header[0]!==137 || header[1]!==80 || header[24]!==8 || ![0,2].includes(header[25]))
    throw Error('8비트 흑백 또는 흑백 RGB PNG를 사용하세요 (알파 채널 제외).');
  const bitmap=await createImageBitmap(file,{colorSpaceConversion:'none'});
  const canvas=document.createElement('canvas'), w=canvas.width=bitmap.width,h=canvas.height=bitmap.height;
  const ctx=canvas.getContext('2d'); ctx.drawImage(bitmap,0,0); bitmap.close();
  const rgba=ctx.getImageData(0,0,w,h).data, data=new Uint8Array(w*h);
  for(let i=0;i<data.length;i++){
    const j=4*i;
    if(rgba[j]!==rgba[j+1] || rgba[j]!==rgba[j+2]) throw Error('컬러 영상입니다. 모노 카메라 원본을 사용하세요.');
    data[i]=rgba[j];
  }
  return {w,h,data};
}
let result=null;
function clear(){
  result=null; el('save').disabled=true; el('metric').textContent='W — mm'; el('details').textContent='';
  el('map').getContext('2d').clearRect(0,0,el('map').width,el('map').height);
  el('scale').textContent='낮음 → 높음 · 회색은 제외 픽셀';
}
function render(r){
  const canvas=el('map'); canvas.width=r.width; canvas.height=r.height;
  const ctx=canvas.getContext('2d'), pixels=ctx.createImageData(r.width,r.height);
  const colors=[[35,55,119],[60,186,186],[255,225,119]];
  r.residual.forEach((v,i)=>{
    let rgb=[170,170,170];
    if(Number.isFinite(v)){
      const t=r.W>0 ? Math.min(2,Math.max(0,2*(v-r.lo)/r.W)):1;
      const j=Math.min(1,Math.floor(t));
      rgb=colors[j].map((c,k)=>c+(t-j)*(colors[j+1][k]-c));
    }
    pixels.data.set([...rgb,255],4*i);
  });
  ctx.putImageData(pixels,0,0);
  el('metric').textContent='W '+r.W.toFixed(4)+' mm';
  el('scale').textContent=r.lo.toFixed(4)+' mm → '+r.hi.toFixed(4)+' mm · 회색은 제외 픽셀';
  el('details').textContent='평면 제거 전 높이 범위 '+r.raw.toFixed(4)+' mm · 유효 픽셀 '+r.valid.toLocaleString()+' / '+r.z.length.toLocaleString();
  el('save').disabled=false;
}
async function run(isDemo){
  clear(); el('status').textContent='위상을 계산하고 있습니다.';
  const controls=[...document.querySelectorAll('main section:first-child input, select, #run, #demo')];
  controls.forEach(c=>c.disabled=true);
  try{
    let frames,ref=null,width,height;
    let opts={period:Number(el('period').value),sign:Number(el('sign').value),threshold:Number(el('threshold').value)};
    if(isDemo){
      width=height=161; frames=Moire.demo(width); opts={period:0.25,sign:1,threshold:8};
    } else {
      async function load(group,optional){
        const files=steps.map((_,k)=>el(group+k).files[0]);
        if(optional && files.every(f=>!f)) return null;
        if(files.some(f=>!f)) throw Error('각 영상 세트의 네 위상을 모두 지정하세요.');
        const stack=[];
        for(const file of files){
          const f=await readFrame(file);
          if(width===undefined){width=f.w;height=f.h;}
          if(width!==f.w || height!==f.h) throw Error('영상 크기가 서로 다릅니다.');
          stack.push(f.data);
        }
        return stack;
      }
      frames=await load('sample',false); ref=await load('flat',true);
    }
    const r=Moire.measure(frames,ref,width,height,opts);
    result={...r,source:isDemo?'synthetic':'camera_C',temp:isDemo?'':el('temp').value,...opts,flat:Boolean(ref)};
    render(r);
    el('status').textContent=isDemo?'합성 예제 · 설계 조건 0.25 mm/차수 · 입력 휨 0.96114 mm':'카메라 C · '+(ref?'평판 기준 위상 보정 적용':'평판 기준 위상 보정 생략');
  } catch(e){clear();el('status').textContent=e.message;}
  finally{controls.forEach(c=>c.disabled=false);}
}
el('run').onclick=()=>run(false); el('demo').onclick=()=>run(true);
document.querySelector('section').addEventListener('input',()=>{clear();el('status').textContent='변경한 조건으로 영상을 분석하세요.';});
el('save').onclick=()=>{
  if(!result) return;
  const r=result, chunks=['# source='+r.source+',temperature_C='+r.temp+',period_mm='+r.period+',sign='+r.sign+',min_amplitude_DN='+r.threshold+',flat_reference='+r.flat+',W_mm='+r.W+',raw_range_mm='+r.raw+'\n','x_px,y_px,relative_z_mm,plane_corrected_z_mm,valid\n'];
  for(let y=0;y<r.height;y++){
    const row=[];
    for(let x=0;x<r.width;x++){
      const i=y*r.width+x, valid=Number.isFinite(r.z[i]);
      row.push([x,y,valid?r.z[i].toFixed(7):'',valid?r.residual[i].toFixed(7):'',Number(valid)].join(','));
    }
    chunks.push(row.join('\n')+'\n');
  }
  const url=URL.createObjectURL(new Blob(chunks,{type:'text/csv'})), a=document.createElement('a');
  a.href=url; a.download=r.source+'-warpage.csv'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),10000);
};
