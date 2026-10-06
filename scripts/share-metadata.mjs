// Keep initial HTML readable by link crawlers without executing the player.
// node scripts/share-metadata.mjs          writes managed head blocks
// node scripts/share-metadata.mjs --check [dist] checks metadata and PNG exports
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root=resolve(import.meta.dirname,'..');
const {origin,width,height,cards}=JSON.parse(readFileSync(resolve(root,'source/share-cards/cards.json'),'utf8'));
const check=process.argv.includes('--check');
const directory=resolve(root,process.argv.find(a=>a==='dist') || 'app');
const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;');
const marker=/  <!-- social-preview:start -->[\s\S]*?  <!-- social-preview:end -->\n/;
const images=new Map();
for(const card of cards){
  const page=resolve(directory,card.page), url=origin+card.route, image=origin+'/images/share/'+card.image;
  // Several movements may intentionally share the same homepage artwork.
  if(images.has(image)) assert(card.artwork && images.get(image)===card.artwork,`${card.id}: shared image must use the same artwork`);
  images.set(image,card.artwork);
  if(card.artwork) readFileSync(resolve(directory,card.artwork));
  const meta=(name,value,attr='property')=>`  <meta ${attr}="${name}" content="${escape(value)}">`;
  const block=[
    '  <!-- social-preview:start -->',
    meta('description',card.description,'name'),
    `  <link rel="canonical" href="${escape(url)}">`,
    '  <link rel="apple-touch-icon" href="/brand/mosso-bloom.png">',
    meta('og:type','website'),meta('og:site_name','Mosso'),meta('og:title',card.title),
    meta('og:description',card.description),meta('og:url',url),meta('og:image',image),
    meta('og:image:type','image/png'),meta('og:image:width',width),meta('og:image:height',height),meta('og:image:alt',card.alt),
    meta('twitter:card','summary_large_image','name'),meta('twitter:title',card.title,'name'),
    meta('twitter:description',card.description,'name'),meta('twitter:image',image,'name'),meta('twitter:image:alt',card.alt,'name'),
    '  <!-- social-preview:end -->\n',
  ].join('\n');
  const html=readFileSync(page,'utf8');
  const clean=html.replace(marker,'').replace(/^ *<meta name="description"[^>]*>\n/gm,'');
  assert(clean.includes('</head>'),`${card.id}: missing head`);
  const expected=clean.replace('</head>',block+'</head>');
  if(!check){writeFileSync(page,expected);continue;}
  assert.equal(html,expected,`${card.id}: metadata missing or stale; run node scripts/share-metadata.mjs`);
  const head=html.slice(0,html.indexOf('</head>'));
  for(const tag of ['og:title','og:description','og:url','og:image','twitter:card','twitter:title','twitter:description','twitter:image']){
    assert.equal([...head.matchAll(new RegExp(`(?:property|name)="${tag}"`,'g'))].length,1,`${card.id}: missing or duplicated ${tag}`);
  }
  assert.equal([...head.matchAll(/rel="canonical"/g)].length,1,`${card.id}: duplicate canonical`);
  const png=readFileSync(resolve(directory,'images/share',card.image));
  assert.equal(png.subarray(0,8).toString('hex'),'89504e470d0a1a0a',`${card.id}: invalid PNG`);
  assert.equal(png.readUInt32BE(16),width,`${card.id}: incorrect image width`);
  assert.equal(png.readUInt32BE(20),height,`${card.id}: incorrect image height`);
  assert(png.length<5*1024*1024,`${card.id}: PNG exceeds 5 MB`);
  console.log(`${card.id}: static metadata and ${width}×${height} image OK (${Math.round(png.length/1024)} KB)`);
}
if(!check) console.log(`Updated social metadata for ${cards.length} pages.`);
