// 셀러리 캐러셀 v2 (2026-12-14): 아이보리 #F4F1EA · 셀러리 그린 #20301F · 연한 셀러리 #DCE8D2 · 먹색 #1D1D1B
// 그림자·그라데이션·이모지·가격표식 배치 없음. 한 장에 글자 크기 3단계(L/M/S).
// 사용: node carousel.js spec.json 저장폴더
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [, , SPEC, OUT] = process.argv;
const spec = JSON.parse(fs.readFileSync(SPEC, 'utf8'));
const base = path.dirname(path.resolve(SPEC));
const b64 = p => { const f = path.isAbsolute(p) ? p : path.join(base, p); return `data:image/png;base64,${fs.readFileSync(f).toString('base64')}`; };
const esc = s => String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const IV = '#F4F1EA', GR = '#20301F', PC = '#DCE8D2', INK = '#1D1D1B';
// 우드는 재질 색: 출처에 '나무'라고 나온 가구에만 쓴다 (12/14 리빙 인기 게시물 분석: 따뜻한 우드 85%)
const WOOD = '#B8895A';
const pngSize = p => { const b = fs.readFileSync(path.isAbsolute(p) ? p : path.join(base, p)); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
// 장면 그림: 제품 사진(실물) + 출처에 나온 위치만 평면 도형으로 (테이블·바닥·빛이 닿는 자리). 얼굴·사진 합성 없음
const scenePanel = (sc, H, sticker) => {
  const W = 912, floorY = H - 40, [nw, nh] = pngSize(sc.img), ih = sc.imgH, iw = ih * nw / nh, cx = W / 2;
  const surf = sc.anchor === 'floor' ? floorY : floorY - sc.tableTop;
  const top = sc.anchor === 'hang' ? surf - (sc.gap || 110) - ih : surf - ih;
  const y1 = top + ih * (sc.shade ?? 1), tw = iw * (sc.lightTop ?? 0.8) / 2, bw = (sc.lightW || 500) / 2;
  const mat = sc.wood ? WOOD : GR, tl = cx - (sc.tableW || 0) / 2;
  return `<div style="position:relative;height:${H}px;background:${PC};overflow:hidden">
    <div style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;background:${IV};clip-path:polygon(${cx - tw}px ${y1}px,${cx + tw}px ${y1}px,${cx + bw}px ${surf}px,${cx - bw}px ${surf}px)"></div>
    <div style="position:absolute;left:0;right:0;top:${floorY}px;border-top:2px solid ${GR}"></div>
    ${sc.anchor !== 'floor' && sc.tableW ? `<div style="position:absolute;left:${tl}px;top:${surf}px;width:${sc.tableW}px;height:14px;background:${mat}"></div>
      <div style="position:absolute;left:${tl + 34}px;top:${surf + 14}px;width:10px;height:${floorY - surf - 14}px;background:${mat}"></div>
      <div style="position:absolute;left:${tl + sc.tableW - 44}px;top:${surf + 14}px;width:10px;height:${floorY - surf - 14}px;background:${mat}"></div>` : ''}
    <img src="${b64(sc.img)}" style="position:absolute;left:${cx - iw / 2}px;top:${top}px;width:${iw}px;height:${ih}px">
    ${sc.anchor === 'hang' ? `<div style="position:absolute;left:${cx - 1}px;top:0;width:2px;height:${top + ih * (sc.cord ?? 0.39)}px;background:${INK}"></div>` : ''}
    ${sticker ? `<div class="S" style="position:absolute;left:24px;top:24px;background:${IV};border:2px solid ${GR};padding:8px 18px;font-weight:700;color:${GR}">${esc(sticker)}</div>` : ''}
  </div>`;
};
const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:'Noto Sans CJK KR',sans-serif;color:${INK};-webkit-font-smoothing:antialiased;word-break:keep-all}
.pg{width:1080px;height:1350px;padding:72px 84px 64px;display:flex;flex-direction:column}
.mono{font-family:'JetBrains Mono',monospace}.serif{font-family:'Noto Serif CJK KR',serif}
.S{font-size:25px;letter-spacing:1px;line-height:1.6}.M{font-size:36px;line-height:1.55}
.top,.bot{display:flex;justify-content:space-between;align-items:baseline}
.top{padding-bottom:18px;border-bottom:2px solid currentColor}
.bot{padding-top:18px;border-top:2px solid currentColor;margin-top:auto}
.L{font-family:'Noto Serif CJK KR',serif;font-weight:700;letter-spacing:-2px;line-height:1.22}
.ph{display:flex;align-items:center;justify-content:center}
.ph img{display:block;object-fit:contain}
table{width:100%;border-collapse:collapse}
td{padding:16px 0;border-top:1.5px solid ${GR};vertical-align:top}
tr:last-child td{border-bottom:1.5px solid ${GR}}
td.k{width:200px;color:${GR}}
`;
const top = (s, l, r) => `<div class="top mono S"><span>${esc(l)}</span><span>${esc(r)}</span></div>`;
const bot = `<div class="bot S"><span class="serif">이 사람은 왜 이 물건을 쓸까?</span><span class="mono">celeryzip.com</span></div>`;
const page = (bg, fg, inner) => `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="pg" style="background:${bg};color:${fg}">${inner}</div></body></html>`;
const R = {
  // 매거진 표지형
  cover: s => page(IV, INK, `${top(s, 'CELERY ARCHIVE · 브랜드 기록', s.page)}
    ${s.scene ? `<div style="margin:34px 0 34px">${scenePanel(s.scene, s.sceneH || 760, s.sticker)}</div>` : `<div class="ph" style="flex:1;padding:40px 0 30px"><img src="${b64(s.img)}" style="max-width:${s.imgW || 760}px;max-height:${s.imgH || 560}px"></div>`}
    <div class="L" style="font-size:76px;color:${GR}">${s.title}</div>
    <div class="mono S" style="margin:26px 0 30px;color:${GR}">${esc(s.sub)}</div>${bot}`),
  // 헤리티지 포스터형
  heritage: s => s.tone === 'light' ? page(IV, INK, `${top(s, 'CELERY ARCHIVE · 브랜드 기록', s.page)}
    <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:46px">
      ${s.lead ? `<div class="L" style="font-size:64px;color:${GR}">${s.lead}</div>` : ''}
      ${s.years.map(([y, t]) => `<div style="display:flex;align-items:baseline;gap:40px;border-top:1.5px solid ${GR};padding-top:24px"><div class="L" style="font-size:110px;letter-spacing:-3px;line-height:1;color:${GR};width:330px">${esc(y)}</div><div class="M">${esc(t)}</div></div>`).join('')}
      <div class="M serif" style="font-weight:700;color:${GR};background:${PC};padding:30px 34px">${s.principle}</div>
    </div>${bot}`) : page(GR, IV, `${top(s, 'CELERY ARCHIVE · 브랜드 기록', s.page)}
    <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:46px">
      ${s.lead ? `<div class="M serif" style="font-weight:700;color:${PC}">${s.lead}</div>` : ''}
      ${s.years.map(([y, t]) => `<div><div class="L" style="font-size:150px;letter-spacing:-4px;line-height:1">${esc(y)}</div><div class="M" style="margin-top:10px">${esc(t)}</div></div>`).join('')}
      <div class="M serif" style="font-weight:700;color:${PC};padding-top:34px;border-top:1.5px solid ${PC}">${s.principle}</div>
    </div>${bot}`),
  // 박물관 라벨형
  label: s => page(IV, INK, `${top(s, 'CELERY ARCHIVE · 소장 기록', s.page)}
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin:34px 0 26px;color:${GR}"><div class="L" style="font-size:110px;letter-spacing:-3px">No.${esc(s.no)}</div><div class="mono S">${esc(s.brand)}</div></div>
    <div class="ph" style="background:${PC};height:540px"><img src="${b64(s.img)}" style="max-width:${s.imgW || 600}px;max-height:${s.imgH || 440}px"></div>
    <table style="margin-top:34px">${s.rows.map(([k, v]) => `<tr><td class="k mono S">${esc(k)}</td><td class="${k === 'SOURCE' ? 'S' : 'M'}">${v}</td></tr>`).join('')}</table>
    ${bot}`),
  // 따뜻한 집 기록형 + 스위스 그리드
  grid: s => page(PC, INK, `${top(s, 'CELERY ARCHIVE · 브랜드 기록', s.page)}
    <div class="L" style="font-size:76px;color:${GR};margin:70px 0 60px">${s.title}</div>
    <div style="display:grid;grid-template-columns:repeat(${s.cells.length},1fr);border-top:2px solid ${GR};border-bottom:2px solid ${GR};flex:1;margin-bottom:40px">
      ${s.cells.map((c, i) => `<div style="padding:30px 22px;display:flex;flex-direction:column;${i ? `border-left:1.5px solid ${GR};` : ''}">
        <div class="mono S" style="color:${GR}">${esc(c.place)}</div>
        <div class="ph" style="flex:1;padding:24px 0"><img src="${b64(c.img)}" style="max-width:${c.imgW || 240}px;max-height:${c.imgH || 330}px"></div>
        <div class="M" style="font-weight:700">${esc(c.celeb)}</div><div class="S">${esc(c.obj)}</div></div>`).join('')}
    </div>${bot}`),
  // 방 이동 투어 (12/14 리빙 인기 게시물 100개 분석: 실제 공간·방 이동이 주류). 얼굴 대신 이름·장소·물건 라벨, 한 장에 사실 한 문장
  room: s => page(IV, INK, `${top(s, 'CELERY ARCHIVE · 집 기록', s.page)}
    <div class="mono S" style="margin-top:30px;color:${GR}">${s.tour.map(r => r === s.room ? `<b style="border-bottom:3px solid ${GR}">${esc(r)}</b>` : esc(r)).join(' → ')}</div>
    <div class="L" style="font-size:110px;letter-spacing:-3px;color:${GR};margin:10px 0 24px">${esc(s.room)}</div>
    ${scenePanel(s.scene, s.sceneH || 620, s.sticker)}
    <div class="M serif" style="font-weight:700;color:${GR};margin:36px 0 12px">${s.fact}</div>
    <div class="mono S">${esc(s.src)}</div>
    ${bot}`),
  // 요약 (저장 이유): 번호 · 브랜드 · 물건 · 장소
  summary: s => page(IV, INK, `${top(s, `CELERY ARCHIVE · INDEX`, s.page)}
    <div class="mono S" style="margin:50px 0 18px;color:${GR}">${esc(s.head)}</div>
    <table><tr>${['No.', '브랜드 · 물건', '장소'].map(h => `<td class="mono S" style="color:${GR};padding:12px 0">${h}</td>`).join('')}</tr>
    ${s.rows.map(r => `<tr><td style="width:250px;padding:26px 0"><span class="L" style="font-size:66px;color:${GR}">${esc(r.no)}</span></td><td style="padding:26px 0"><div class="M" style="font-weight:700">${esc(r.obj)}</div><div class="S">${esc(r.brand)}</div></td><td style="padding:26px 0;width:300px"><div class="M">${esc(r.place)}</div><div class="S">${esc(r.src)}</div></td></tr>`).join('')}</table>
    <div style="margin-top:auto;margin-bottom:44px"><div class="M serif" style="color:${GR};font-weight:700">${s.question}</div>
    <div class="mono S" style="margin-top:18px">${esc(s.note)}</div></div>${bot}`),
  // 인덱스형
  index: s => page(IV, INK, `${top(s, `CELERY ARCHIVE · INDEX`, s.page)}
    <div class="mono S" style="margin:56px 0 18px;color:${GR}">${esc(s.head)}</div>
    <table>${s.rows.map(r => `<tr><td style="width:270px;padding:30px 0"><span class="L" style="font-size:76px;color:${GR}">No.${esc(r.no)}</span></td><td style="padding:30px 0"><div class="M" style="font-weight:700">${esc(r.obj)}</div><div class="S">${esc(r.who)}</div></td></tr>`).join('')}</table>
    <div style="margin-top:auto;margin-bottom:44px"><div class="M serif" style="color:${GR};font-weight:700">${s.question}</div>
    <div class="mono S" style="margin-top:18px">${esc(s.note)}</div></div>${bot}`),
};
(async () => {
  const br = await chromium.launch();
  const p = await br.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const s of spec) {
    await p.setContent(R[s.type](s)); await p.waitForTimeout(250);
    const over = await p.evaluate(() => { const f = document.querySelector('.pg'); return f.scrollHeight > f.clientHeight + 1; });
    await p.screenshot({ path: path.join(OUT, s.file) }); console.log(s.file, over ? 'OVERFLOW' : 'ok');
  }
  await br.close();
})();
