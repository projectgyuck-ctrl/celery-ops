// 셀러리 소장품 카드 (A안) — node card.js spec.json outdir
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const [specFile, OUT] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const noise = `url("data:image/svg+xml;utf8,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .16  0 0 0 0 .28  0 0 0 0 .2  0 0 0 .55 0'/></filter><rect width='300' height='300' filter='url(#n)'/></svg>`)}")`;
const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;background:#F3F1E9;color:#284734;font-family:'Noto Sans CJK KR',sans-serif}
.paper{position:absolute;inset:0;background:${noise};opacity:.22;mix-blend-mode:multiply;pointer-events:none}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 60%,rgba(40,71,52,.07));pointer-events:none}
.frame{position:absolute;inset:44px;border:2px solid #284734;display:flex;flex-direction:column;padding:34px 44px 30px}
.frame:after{content:'';position:absolute;inset:8px;border:1px solid rgba(40,71,52,.35);pointer-events:none}
.mono{font-family:'JetBrains Mono','Noto Sans CJK KR',monospace}
.serif{font-family:'Noto Serif CJK KR',serif}
.head{display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:20px;border-bottom:2px solid #284734}
.arch{font-size:21px;letter-spacing:4px;line-height:1.7}
.arch small{display:block;font-size:19px;letter-spacing:2px;opacity:.75}
.no{font-size:92px;font-weight:600;line-height:.9;letter-spacing:-2px}
.no span{font-size:40px;letter-spacing:0;margin-right:10px;font-weight:400}
.stage{position:relative;flex:1;display:flex;align-items:center;justify-content:center;margin:18px 0 6px}
.stage img{max-width:var(--mw,640px);max-height:560px;filter:drop-shadow(0 34px 26px rgba(40,71,52,.22)) drop-shadow(0 4px 4px rgba(40,71,52,.12))}
.crop{position:absolute;width:34px;height:34px;border-color:rgba(40,71,52,.55);border-style:solid}
.c1{top:6px;left:6px;border-width:2px 0 0 2px}.c2{top:6px;right:6px;border-width:2px 2px 0 0}
.c3{bottom:6px;left:6px;border-width:0 0 2px 2px}.c4{bottom:6px;right:6px;border-width:0 2px 2px 0}
.fig{position:absolute;left:20px;bottom:18px;font-size:20px;letter-spacing:2px;opacity:.8}
.stamp{position:absolute;right:24px;top:20px;width:190px;height:190px;border-radius:50%;border:5px solid #E8799F;color:#E8799F;
  display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-13deg);opacity:.86;mix-blend-mode:multiply}
.stamp:before{content:'';position:absolute;inset:9px;border-radius:50%;border:2px solid #E8799F}
.stamp b{font-family:'Noto Serif CJK KR',serif;font-size:42px;line-height:1.1}
.stamp i{font-style:normal;font-family:'JetBrains Mono',monospace;font-size:21px;letter-spacing:1px;margin-top:6px}
.stamp u{text-decoration:none;font-family:'JetBrains Mono',monospace;font-size:16px;letter-spacing:4px;margin-top:4px}
table{width:100%;border-collapse:collapse}
td{padding:13px 0;border-top:1.5px dashed rgba(40,71,52,.45);vertical-align:top}
tr:first-child td{border-top:2px solid #284734}
td.k{width:210px;font-size:19px;letter-spacing:2px;padding-top:21px}
td.k em{font-style:normal;display:block;font-size:17px;opacity:.65;letter-spacing:1px}
td.v{font-size:33px;line-height:1.42;font-family:'Noto Serif CJK KR',serif;font-weight:500}
td.v.s{font-size:28px;font-family:'Noto Sans CJK KR',sans-serif;font-weight:400;line-height:1.5}
.foot{display:flex;justify-content:space-between;align-items:center;padding-top:16px;border-top:2px solid #284734;font-size:22px}
.foot .serif{font-size:25px}
.quote{font-family:'Noto Serif CJK KR',serif;font-weight:600;font-size:60px;line-height:1.34;letter-spacing:-1px;margin:36px 0 12px}
.qsrc{font-size:22px;letter-spacing:1px;opacity:.8;margin-bottom:34px}
.pair{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:28px;margin:26px 0 18px}
.cell{position:relative;border:1.5px solid rgba(40,71,52,.5);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:26px 18px}
.cell img{max-width:390px;max-height:300px;filter:drop-shadow(0 24px 18px rgba(40,71,52,.22))}
.cell .lab{margin-top:30px;text-align:center;font-size:23px;line-height:1.6}
.cell .lab b{display:block;font-family:'Noto Serif CJK KR',serif;font-size:31px;font-weight:600}
.att{flex:1;display:flex;align-items:center;justify-content:flex-end;gap:26px;padding:6px 10px 26px}
.photo{position:relative;background:#FBFAF5;border:1px solid rgba(40,71,52,.25);padding:22px 26px;transform:rotate(2.2deg);box-shadow:0 10px 18px rgba(40,71,52,.12)}
.photo img{display:block;max-width:280px;max-height:160px}
.tape{position:absolute;width:92px;height:28px;background:rgba(244,154,193,.55);mix-blend-mode:multiply}
.t1{top:-12px;left:-18px;transform:rotate(-24deg)}.t2{bottom:-12px;right:-18px;transform:rotate(-24deg)}
.attl{font-size:19px;letter-spacing:2px;line-height:1.7;opacity:.75;align-self:flex-end;margin-bottom:8px}
.story{font-family:'Noto Serif CJK KR',serif;font-weight:500;font-size:35px;line-height:1.66;letter-spacing:-.3px;padding:26px 0 22px;border-top:2px solid #284734}
.meta{font-size:19px;letter-spacing:1px;line-height:1.6;opacity:.72;padding:12px 0 16px;border-top:1.5px dashed rgba(40,71,52,.45)}
.tx{flex:1;display:flex;flex-direction:column;justify-content:center}
.txt{font-family:'Noto Serif CJK KR',serif;font-weight:600;font-size:78px;line-height:1.3;letter-spacing:-1.5px;margin-bottom:26px}
.lst{font-size:22px;line-height:1.9;opacity:.8;margin-top:44px;padding-top:24px;border-top:1.5px dashed rgba(40,71,52,.45)}
.title{font-family:'Noto Serif CJK KR',serif;font-weight:600;font-size:56px;line-height:1.36;letter-spacing:-1px;margin-top:40px}
`;
const header = s => `<div class="head"><div class="arch mono">CELERY ARCHIVE<small>${esc(s.headSub||'셀럽 리빙 아카이브')}</small></div><div class="no serif">${s.no?`<span>No.</span>${esc(s.no)}`:''}</div></div>`;
const rows = (r, small) => `<table>${r.map(([k,e,v,sm])=>`<tr><td class="k mono">${esc(k)}<em>${esc(e)}</em></td><td class="v${sm||small?' s':''}">${v}</td></tr>`).join('')}</table>`;
const foot = `<div class="foot"><span class="serif">이 사람은 왜 이 물건을 쓸까?</span><span class="mono">celeryzip.com</span></div>`;
const wrap = inner => `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="paper"></div><div class="vig"></div><div class="frame">${inner}</div></body></html>`;
const render = {
  cover: s => wrap(`${header(s)}
    <div class="stage"><i class="crop c1"></i><i class="crop c2"></i><i class="crop c3"></i><i class="crop c4"></i>
      <img src="${b64(s.img)}" style="${s.imgW?`width:${s.imgW}px;max-width:none`:''}${s.imgH?`height:${s.imgH}px;max-height:none`:''}"><div class="fig mono">fig. ${esc(s.fig||1)}</div>
      <div class="stamp"><b>기록</b><i>${esc(s.recorded)}</i><u>CELERY</u></div></div>
    ${rows(s.rows)}${foot}`),
  record: s => wrap(`${header(s)}
    <div class="${s.quote?'quote':'title'}">${s.quote||s.title}</div><div class="qsrc mono">${esc(s.qsrc||'')}</div>
    <div class="att"><div class="photo"><img src="${b64(s.img)}"><i class="tape t1"></i><i class="tape t2"></i></div><div class="attl mono">첨부 · fig. 1<br>No. ${esc(s.no)}</div></div>${rows(s.rows, true)}<div style="height:18px"></div>${foot}`),
  story: s => wrap(`${header(s)}
    <div class="quote">${s.quote}</div><div class="qsrc mono">${esc(s.qsrc||'')}</div>
    <div class="att"><div class="photo"><img src="${b64(s.img)}" style="max-width:${s.photoW||380}px;max-height:${s.photoH||230}px"><i class="tape t1"></i><i class="tape t2"></i></div><div class="attl mono">첨부 · fig. 1${s.no?`<br>No. ${esc(s.no)}`:''}</div></div>
    <div class="story">${s.story}</div><div class="meta mono">${esc(s.meta||'')}</div>${foot}`),
  text: s => wrap(`${header(s)}<div class="tx"><div class="txt">${s.text}</div><div class="qsrc mono">${esc(s.sub||'')}</div>${s.list?`<div class="lst mono">${s.list.map(esc).join('<br>')}</div>`:''}</div>${foot}`),
  pair: s => wrap(`${header(s)}<div class="title" style="font-size:50px;margin-top:34px">${s.title}</div>
    <div class="pair" style="grid-template-columns:repeat(${s.cells.length},1fr)">${s.cells.map(c=>`<div class="cell"><img src="${b64(c.img)}" style="${c.imgH?`max-height:${c.imgH}px;`:''}${c.imgW?`max-width:${c.imgW}px;`:''}"><div class="lab mono"><b>${esc(c.name)}</b>${esc(c.sub)}</div><div class="fig mono" style="left:14px;bottom:12px;font-size:18px">${esc(c.fig)}</div></div>`).join('')}</div>${foot}`),
};
(async () => {
  const br = await chromium.launch();
  const p = await br.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const s of spec) {
    await p.setContent(render[s.type](s)); await p.waitForTimeout(250);
    const over = await p.evaluate(() => { const f = document.querySelector('.frame'); return f.scrollHeight > f.clientHeight + 1; });
    await p.screenshot({ path: path.join(OUT, s.file) }); console.log(s.file, over ? 'OVERFLOW' : 'ok');
  }
  await br.close();
})();
