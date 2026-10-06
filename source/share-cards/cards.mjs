// Offline artwork source. The site serves only the exported PNGs and static metadata.
const manifest = await (await fetch('./cards.json')).json();
const selected = new URLSearchParams(location.search).get('card');
const cards = selected ? manifest.cards.filter(c => c.id === selected) : manifest.cards;
const grid = document.querySelector('.grid');
const escape = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
if (selected) document.body.classList.add('export');
for (const c of cards) {
  const section = document.createElement('section');
  section.className = 'study';
  section.innerHTML = `<h2>${escape(c.label)}</h2><div class="frame">${selected ? `
    <article class="card ${c.id}${c.artwork ? ' homepage-art' : ''}" aria-label="${escape(c.alt)}">
      ${c.artwork ? `<img class="artwork" src="../../app/${escape(c.artwork)}" alt="${escape(c.alt)}">` : `
      <canvas width="2400" height="1260" id="${c.id}-score"></canvas>
      <div class="brand"><img src="../../app/brand/mosso-bloom.png" alt=""><p class="brand-name">mosso</p></div>
      <div class="copy">${c.composer ? `<p class="composer">${escape(c.composer)}</p>` : ''}<h2>${escape(c.heading)}</h2>
      ${c.movement ? `<p class="movement">${escape(c.movement)}</p>` : ''}</div>`}
    </article>` : `<img class="exported" src="../../app/images/share/${escape(c.image)}" alt="${escape(c.alt)}" width="1200" height="630">`}</div>
    <div class="preview"><small>PLAYMOSSO.COM</small><h3>${escape(c.title)}</h3><p>${escape(c.description)}</p></div>
    <p class="notes"><a href="../../app/images/share/${escape(c.image)}" target="_blank">Exported image ↗</a> · <a href="?card=${c.id}" target="_blank">Artwork source ↗</a><br>${c.artwork ? `Homepage artwork: ${escape(c.artwork)}.` : `Score passage begins at ${c.start} seconds. Staff ${c.staffRange[0]+1}–${c.staffRange[1]+1} from the prepared score.`}</p>`;
  grid.append(section);
}
const loadImage = src => new Promise((resolve,reject) => {
  const im = new Image(); im.onload=()=>resolve(im); im.onerror=()=>reject(new Error(`Could not load ${src}`)); im.src=src;
});
async function paint(c) {
  const root = '../../app/'+c.assets+'/';
  const data = await (await fetch(root+'score.json')).json();
  if (data.assetRevision !== c.assetRevision) throw new Error(`${c.id}: score revision changed; review the passage before exporting`);
  const L=data.layout, canvas=document.getElementById(c.id+'-score'), ctx=canvas.getContext('2d');
  const centres=L.SCY || L.CY, [lo,hi]=c.staffRange, scale=c.scale, start=c.start;
  const x0=420, y0=(630-(centres[hi]-centres[lo])*scale)/2;
  const sourceStart=L.PAD+start*L.SPEED, sourceWidth=(1200-x0)/scale;
  const first=Math.floor(sourceStart/L.TW),last=Math.min(data.tiles.length-1,Math.floor((sourceStart+sourceWidth)/L.TW));
  const notes=data.notes.filter(n=>n.start>=start-.5 && n.start<=start+sourceWidth/L.SPEED+.5);
  const sheets=[...new Set(notes.map(n=>data.sprites[n.glyph][0]))];
  const atlases=new Map(await Promise.all(sheets.map(async s=>[s,await loadImage(root+data.atlases[s])])));
  const tiles=await Promise.all(Array.from({length:last-first+1},(_,n)=>loadImage(root+data.tiles[first+n])));
  ctx.scale(2,2); ctx.fillStyle='#101211'; ctx.fillRect(0,0,1200,630);
  // Lift only the engraving; preserve the dark background and all musical data.
  ctx.filter=`brightness(${c.notationBrightness || 1})`;
  // Crop between complete staves, retaining original spacing and uniform scale.
  const y=(value)=>y0+(value-centres[lo])*scale;
  const cropTop=lo===0 ? 0 : y((centres[lo-1]+centres[lo])/2);
  const cropBottom=hi===centres.length-1 ? 630 : y((centres[hi]+centres[hi+1])/2);
  ctx.save(); ctx.beginPath(); ctx.rect(0,Math.max(0,cropTop),1200,Math.min(630,cropBottom)-Math.max(0,cropTop)); ctx.clip();
  ctx.lineWidth=.75;
  for (let staff=lo;staff<=hi;staff++) {
    const part=L.STAVES ? L.STAVES[staff][0] : staff;
    ctx.strokeStyle=data.piece.parts[part].color+'25';
    const lines=data.piece.parts[part].clef==='percussion' ? [0] : [-2,-1,0,1,2];
    for (const i of lines) {ctx.beginPath();ctx.moveTo(x0,y(centres[staff])+i*18*L.K*scale);ctx.lineTo(1200,y(centres[staff])+i*18*L.K*scale);ctx.stroke();}
  }
  // Keep the real beams, accidentals, rests, and spacing from the engraving.
  ctx.globalAlpha=.46;
  tiles.forEach((tile,n)=>ctx.drawImage(tile,x0+((first+n)*L.TW-sourceStart)*scale,y(L.SCORETOP),L.TW*scale,L.CH*scale));
  ctx.globalAlpha=1;
  const sprite=(index,x,ny,alpha=1)=>{
    const [sheet,sx,sy,w,h,dx,dy]=data.sprites[index];
    ctx.globalAlpha=alpha;ctx.drawImage(atlases.get(sheet),sx,sy,w,h,x+dx*scale,ny+dy*scale,w/data.assetScale*scale,h/data.assetScale*scale);ctx.globalAlpha=1;
  };
  // Poster treatment: true part colours held over a passage, not simultaneous attacks.
  for (const n of notes) {
    const x=x0+(n.start-start)*L.SPEED*scale,ny=y(n.y),color=data.piece.parts[n.part].color;
    sprite(n.glyph,x,ny,.54+.22*Math.sin((n.start-start)*2.5+n.part*.62));
    if(n.attack && Math.sin((n.start-start)*3.9+n.part*.45)>.86){
      ctx.save();ctx.globalCompositeOperation='screen';const g=ctx.createRadialGradient(x,ny,1,x,ny,24);
      g.addColorStop(0,color+'8a');g.addColorStop(.3,color+'30');g.addColorStop(1,color+'00');ctx.fillStyle=g;ctx.fillRect(x-24,ny-24,48,48);ctx.restore();
      sprite(n.glyph,x,ny,.98);
    }
  }
  ctx.restore();
  canvas.dataset.notes=notes.length; canvas.dataset.sourceStart=start; canvas.dataset.ready='true';
}
try {
  if (!cards.length) throw new Error('Unknown card');
  if (selected && !cards[0].artwork) await paint(cards[0]);
  await Promise.all([...document.images].map(im=>im.decode()));
  await document.fonts.ready;
  document.getElementById('status').textContent='Ready · homepage artwork for pieces and the Four Seasons collection · 1200 × 630 PNGs';
  document.body.dataset.ready='true';
} catch(error) {
  document.getElementById('status').textContent='Could not prepare artwork: '+error.message;
  document.body.dataset.error=error.message;
  throw error;
}
