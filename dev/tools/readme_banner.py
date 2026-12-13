"""Render the README artwork with Playwright Chromium at 2x resolution."""
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[2] / "docs/images/readme/banner.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
DRAW = r"""() => {
  const c=document.querySelector('canvas').getContext('2d');
  const W=1044,H=326;
  c.scale(2,2);
  c.fillStyle='#061125'; c.fillRect(0,0,W,H);
  let seed=862;
  function rand(){seed=(seed*16807)%2147483647;return seed/2147483647;}
  function light(x,y,r,color){
    let g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,color);g.addColorStop(1,'transparent');
    c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
  }
  light(820,165,410,'#122a70');
  for (let i=0;i<690;i++){
    c.fillStyle='rgba(117,192,255,'+rand()*.53+')';
    c.fillRect(rand()*W,rand()*H,1,1);
  }
  c.globalCompositeOperation='lighter';
  const pi=Math.PI;
  function thread(fn,color,width){
    c.beginPath();
    for(let x=-4;x<=1050;x+=2)c.lineTo(x,fn(x));
    c.strokeStyle=color;c.lineWidth=width;c.stroke();
  }
  // A current of fine lines leads into the illustration.
  for(let i=0;i<32;i++){
    let t=i/32;
    thread(x=>286+9*Math.sin(x/77+t*2)+
      (12+78/(1+Math.exp(-(x-535)/52)))*Math.cos(x/97+t*2.3)-88/(1+Math.exp(-(x-575)/43)),
      'hsla('+(181+t*64)+',95%,52%,.24)',.95);
  }
  // A flowing matrix. The leading edges carry the light across the columns.
  function point(i,j) {
    const x=469+31*i+5.5*j, k=i/19;
    return [x,164+10*j-55*k-90*Math.sin(k*6.4-j*.094-.86)+8*Math.cos(k*11+j*.2)];
  }
  for(let j=0;j<15;j++){
    for(let i=0;i<20;i++){
      const amp=Math.exp(-Math.pow((i-8-j*.26)/2.6,2));
      const energy=(.08+rand()**4*.39+.23*amp)*Math.min(1,(i+1)*.32);
      const hue=182+68*(j/15)+14*Math.sin(i*.52);
      c.beginPath();
      for(let [u,v] of [[0,0],[.91,0],[.91,.82],[0,.82]])c.lineTo(...point(i+u,j+v));
      c.closePath();
      c.fillStyle='hsla('+hue+',95%,54%,'+energy+')';c.fill();
      c.strokeStyle='hsla('+hue+',94%,70%,'+(.3+amp*.41)+')';c.lineWidth=.75;c.stroke();
      if(energy>.52)light(...point(i+.45,j+.41),23,'#165198');
    }
  }
  c.globalCompositeOperation='source-over';
  c.shadowColor='#418aff'; c.shadowBlur=19;
  c.font='bold 73px Arial'; c.fillStyle='#f5faff';
  c.fillText('TableEngine',30,125);
  c.shadowBlur=0;c.fillStyle='#abe1ff';c.font='21px Arial';
  c.fillText('Interactive tables for R and Python',31,182);
}"""
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1044, "height": 326}, device_scale_factor=2)
    page.set_content('<style>body{margin:0}canvas{width:1044px;height:326px}</style>'
                     '<canvas width="2088" height="652"></canvas>')
    page.evaluate(DRAW)
    page.screenshot(path=OUT)
    browser.close()
