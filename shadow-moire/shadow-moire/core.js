/* Four-step shadow moiré, intensities on an 8-bit scale. */
const Moire = (() => {
  const tau = 2 * Math.PI;
  const wrap = t => Math.atan2(Math.sin(t), Math.cos(t));

  function phase(frames, i, threshold) {
    const a = frames[0][i], b = frames[1][i], c = frames[2][i], d = frames[3][i];
    if (Math.min(a,b,c,d) <= 0 || Math.max(a,b,c,d) >= 255 ||
        Math.hypot(a-c,d-b)/2 < threshold) return NaN;
    return Math.atan2(d-b,a-c);
  }

  function measure(frames, reference, width, height, options) {
    const {period, sign, threshold} = options;
    const size = width * height;
    if (!(period > 0 && Number.isFinite(period) && threshold > 0 && [1,-1].includes(sign)))
      throw Error('교정값과 대비 기준을 확인하세요.');
    for (const set of [frames, ...(reference ? [reference] : [])]) {
      if (set.length !== 4 || set.some(f => f.length !== size)) throw Error('동일 크기 영상 4장이 필요합니다.');
    }
    const angle = new Float32Array(size);
    const z = new Float64Array(size).fill(NaN);
    let start = -1, valid = 0;
    for (let i=0; i<size; i++) {
      angle[i] = wrap(phase(frames,i,threshold) - (reference ? phase(reference,i,threshold) : 0));
      if (Number.isFinite(angle[i])) { start=i; valid++; }
    }
    if (valid < 6) throw Error('유효 픽셀이 부족합니다. 포화·무늬 대비·ROI를 확인하세요.');
    // Integrate wrapped nearest-neighbour differences. Reject ambiguous cycles and islands.
    const queue = new Int32Array(size);
    queue[0]=start; z[start]=0;
    let tail=1;
    function visit(i,j) {
      if (!Number.isFinite(angle[j])) return;
      const next = z[i] + wrap(angle[j]-angle[i]);
      if (Number.isNaN(z[j])) { z[j]=next; queue[tail++]=j; }
      else if (Math.abs(z[j]-next)>Math.PI) throw Error('위상 경로가 일치하지 않습니다. ROI, 영상 정렬과 대비를 확인하세요.');
    }
    for (let k=0; k<tail; k++) {
      const i=queue[k], x=i%width;
      if (x>0) visit(i,i-1);
      if (x+1<width) visit(i,i+1);
      if (i>=width) visit(i,i-width);
      if (i+width<size) visit(i,i+width);
    }
    if (tail !== valid) throw Error('유효 영역이 분리되어 있습니다. 연속된 시편 영역으로 잘라 주세요.');
    let mx=0,my=0,mz=0;
    for (let k=0;k<valid;k++) {
      const i=queue[k]; z[i]*=period*sign/tau;
      mx+=i%width; my+=Math.floor(i/width); mz+=z[i];
    }
    mx/=valid; my/=valid; mz/=valid;
    let xx=0,xy=0,yy=0,xz=0,yz=0;
    for (let k=0;k<valid;k++) {
      const i=queue[k], x=i%width-mx, y=Math.floor(i/width)-my;
      xx+=x*x; xy+=x*y; yy+=y*y; xz+=x*(z[i]-mz); yz+=y*(z[i]-mz);
    }
    const det=xx*yy-xy*xy;
    if (!(det>0)) throw Error('평면을 정할 수 없는 ROI입니다.');
    const a=(xz*yy-yz*xy)/det, b=(yz*xx-xz*xy)/det;
    const residual=new Float64Array(size).fill(NaN);
    let lo=Infinity, hi=-Infinity, rawLo=Infinity, rawHi=-Infinity;
    for (let k=0;k<valid;k++) {
      const i=queue[k], r=z[i]-mz-a*(i%width-mx)-b*(Math.floor(i/width)-my);
      residual[i]=r; lo=Math.min(lo,r); hi=Math.max(hi,r);
      rawLo=Math.min(rawLo,z[i]); rawHi=Math.max(rawHi,z[i]);
    }
    return {residual,z,width,height,lo,hi,W:hi-lo,raw:rawHi-rawLo,valid};
  }
  function demo(width=161) {
    const frames=Array.from({length:4},()=>new Uint8Array(width*width));
    for(let i=0;i<width*width;i++){
      const x=2*(i%width)/(width-1)-1,y=2*Math.floor(i/width)/(width-1)-1;
      const h=0.96114*(x*x+y*y)/2+0.1725*x;
      frames.forEach((f,k)=>f[i]=Math.round(128+90*Math.cos(tau*h/0.25+k*Math.PI/2)));
    }
    return frames;
  }
  return {measure,demo};
})();
if (typeof module !== 'undefined') module.exports=Moire;
