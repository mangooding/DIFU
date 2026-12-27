// 十八层器物纹。图案继承文字颜色，边框和底色由卡面决定。
function depthMark(n) {
  const path = d => '<path d="' + d + '"/>';
  const dot = (x, y, r = 1.55) =>
    '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="currentColor" stroke="none"/>';
  const pair = motif => motif + '<g transform="translate(64 0) scale(-1 1)">' + motif + '</g>';
  const quarter = motif => [0, 90, 180, 270].map(a =>
    '<g transform="rotate(' + a + ' 32 32)">' + motif + '</g>').join('');

  const marks = [
    // 一 · 编钟悬丝
    () => path('M28 14V9a4 4 0 0 1 8 0v5M18 14h28v5H18zM15 32h34M15 36h34') +
      pair(path('M20 19q-1 12-7 24 9-6 19-6M27 19l-2 12') +
        dot(22, 23) + dot(20.8, 28) + dot(30, 23) + dot(29.5, 28)) +
      path('M32 37v4l3 3-3 3-3-3 3-3M32 47q-2 7-11 8M32 47q0 7 3 11M34 46q4 6 11 5'),

    // 二 · 合股古剪
    () => pair(path('M31 28 16 10q-1 10 6 17l6 5M29 35q-5 3-7 4c-8 1-13 10-9 15 4 5 12 1 14-6l1-7 4-5') +
        path('M22 43c-4 0-8 7-5 9s8-6 5-9Z')) +
      '<circle cx="32" cy="32" r="4"/>' + dot(32, 32, 1.3),

    // 三 · 铁树铃
    () => path('M29 46q4-10 1-22L24 13l1-6M31 26l4-13 6-5M34 17l-3-6M35 45l-1-15 8-8 1-8M42 22l9-2 3-7M30 33 16 23l-4-8M16 23l-7-1M22 27l-1-8M34 35l9-6 8-1') +
      pair(path('M32 44q-5 7-14 8M32 49l-6 8M32 49v7')) +
      [ [14,23], [49,28] ].map(([x,y]) => '<g transform="translate(' + x + ' ' + y + ')">' +
        path('M0 0v6M-5 14h10Q3 13 3 10a3 3 0 0 0-6 0q0 3-2 4') + dot(0,17) + '</g>').join(''),

    // 四 · 四叶铜镜
    () => '<g transform="translate(0 -4)"><circle cx="32" cy="32" r="21.5"/><circle cx="32" cy="32" r="17.5"/>' +
      quarter(path('M32 26q-8-4 0-11 8 7 0 11ZM26 26l-4-4') + dot(26,26)) +
      '<circle cx="32" cy="32" r="4"/></g>' +
      pair(path('M28 49q-1 6-10 6v2h14M13 38q-6 0-5-6 1-3 4-1')),

    // 五 · 甑上蒸云
    () => path('M32 21c7-6-9-8 1-16M22 22c4-5-6-6-1-12M43 21c5-5-6-6 0-11M10 30a22 6 0 1 0 44 0 22 6 0 1 0-44 0ZM10 30v17a22 6 0 0 0 44 0V30M10 38a22 6 0 0 0 44 0M20 30h24M24 27l-2 6m11-6-2 6m11-6-2 6M18 35v7m13 2v9m14-18v7'),

    // 六 · 饕餮铜柱
    () => path('M17 9h30v5H17zM20 14v36h24V14M17 50h30v5H17zM26 6h12M26 58h12M32 21v13l-3 3h6l-3-3M32 41v6') +
      pair(path('M20 18h7v4h-3M20 25l9 4v4h-6l-3-3M20 36l5 5v5h-5M29 42v3') + dot(25,29.5)),

    // 七 · 刀山
    () => path('M27 41V19l5-14 5 14v22M32 15v26M22 40l10 4 10-4M29 44v8h6v-8M27 55h10') +
      pair(path('M24 37l-7-8-3-15 9 7M20 44 7 26q1 16 12 23M12 48l9 4 4-4')),

    // 八 · 锁冰
    () => path('M24 38V17l8-11 8 11v21M24 17l8 6 8-6M32 23v15') +
      pair(path('M24 33 12 17l-1 12 6 10M16 26l3 8M7 37l9 8M20 47l10 3') +
        '<rect x="12" y="40" width="13" height="7" rx="3.5" transform="rotate(32 18.5 43.5)"/>') +
      '<rect x="25.5" y="47" width="13" height="8" rx="4"/>',

    // 九 · 长明油灯
    () => path('M30 27C19 21 33 14 32 5c12 10 11 19 3 22q4-5-2-10 0 4-3 10ZM9 30h44q-6 11-21 11T9 30ZM49 36q11 2 8-7-1-3-5-3M19 35h20M27 46h10M20 55h24') +
      pair(path('M29 41v6q-1 5-9 5v3')),

    // 十 · 双角牛首
    () => pair(path('M32 21q-6-2-11 1C15 20 12 16 11 12 3 20 12 31 19 30l4 10 2 10 4 5h3M21 22l-2 8M18 30 7 29q5 7 14 7M23 30l6 4v4l-5-2M25 48l3-4h4M12 20l5 5') +
        dot(29,49)) + path('M32 25v11'),

    // 十一 · 负碑
    () => path('M17 48V19L23 9h18l6 10v29M17 20h30M23 48V25h18v23M13 48h38v6H13zM20 57h24M28 14l4-3 4 3-4 3zM32 25l-3 7 6 3-5 5 2 4M35 35l6-4M23 38l4 1') +
      pair(path('M17 32l-5 4 1 8-4 2')),

    // 十二 · 杵臼
    () => path('M28 31 40 10q3-6 9-2 6 4 1 9L36 33q-8 5-8-2ZM38 14l8 6M27 27Q11 28 11 33c0 8 42 8 42 0q0-4-10-5M11 33q2 13 12 18v4h18v-4q10-5 12-18M18 43q14 4 28 0M24 51h16') +
      path('M20 21q-6-1-6-6 6 0 6 6ZM27 16q-5-5-1-9 4 4 1 9Z') + dot(11,24),

    // 十三 · 孤舟
    () => path('M7 33q24 7 50 0l-9 9H16ZM18 35V30a9 9 0 0 1 9-9h9q9 0 9 14M27 21q9 1 9 15M23 35v-6M54 21 43 42M26 10a8 8 0 0 0 14 3q-7 2-10-7M10 48q5-4 11 0t11 0 11 0 11 0M21 54q5-4 11 0t11 0'),

    // 十四 · 夜巡灯
    () => path('M32 5v6M22 11h20v5H22zM22 40h20v5H22zM12 28h40M32 16v24M32 45v5M28 50h8M32 50v9M30 50l-2 7M34 50l2 7') +
      pair(path('M22 16C8 19 8 37 22 40M27 16c-9 5-9 19 0 24')),

    // 十五 · 断璧
    () => path('M23 10A24 24 0 0 0 10 41l10-4 1-6 3-3q2-4 7-5l-6-6 3-8ZM34 23a9 9 0 1 1-10 10l-1 7-11 5A24 24 0 1 0 33 8l-3 8ZM41 31l8-2 1-5 3-3M39 39l-1 7 8 5M30 41l-4 6 2 8') +
      path('M15 32q-1-9 6-12M46 19l-6-4M49 36q0 4-3 7M19 46l2 2') +
      dot(18,26) + dot(41,20) + dot(45,36) + dot(33,49),

    // 十六 · 焰心莲
    () => path('M26 31Q17 26 24 15q0 6 4 6-2-7 6-16-1 8 5 13t0 13q1-7-5-9l-2 6-3-3Z') +
      pair(path('M32 29q-13 13 0 22M23 38q-5-8-13-10 2 16 17 21M13 40l-6-2q6 16 25 13M20 55h12')),

    // 十七 · 石磨
    () => path('M11 25a21 7 0 1 0 42 0 21 7 0 1 0-42 0ZM11 25v10a21 7 0 0 0 42 0V25M11 35q-6 6 2 11v3a19 6 0 0 0 38 0v-3q8-5 2-11M13 46q19 7 38 0M23 30v10M32 32v10M41 31v10M15 29v10M49 29v10M42 24V10a3 2 0 0 1 6 0v14q-3 2-6 0ZM42 13h6') +
      '<ellipse cx="30" cy="25" rx="5" ry="2"/>' + dot(28,15) + dot(24,10) + dot(32,11),

    // 十八 · 判笔落墨
    () => path('M24 34 44 13l7 7-21 20ZM44 13l3-3 7 7-3 3M38 20l6 6M27 31l6 6M31 27l6 6M24 34C9 35 17 46 10 51q14 0 20-11M23 41l-7 7M27 52q9-7 24-7M33 55l11-3') +
      dot(45,38,2.4) + dot(52,34,1.35)
  ];
  if (!Number.isInteger(n) || n < 1 || n > marks.length) throw new RangeError('depthMark: 1–18');
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' +
    marks[n - 1]() + '</svg>';
}

function spiritMark(r){
  if(r.n<=18)return depthMark(r.n);
  const symbols=[
    'M12 37h40v13H12zM16 44h32M20 37V25h24v12M26 25v-9l6-7 6 7v9M32 12v8',
    'M20 25a12 12 0 1 0 24 0 12 12 0 1 0-24 0M26 23q1-4 5-5M9 42q6-6 12 0t12 0t12 0t11 0M9 50q6-6 12 0t12 0t12 0t11 0',
    'M14 14h35v34H14a4 4 0 0 1 0-8h35M14 14a4 4 0 0 0-4 4v26M21 21h20M21 27h20M21 33h10M49 14a4 4 0 0 1 4 4v27a4 4 0 0 1-4 4',
    'M32 10v40M11 19h42M17 19 7 39h20L17 19M47 19 37 39h20L47 19M8 39q9 13 18 0m12 0q9 13 18 0M20 53h24M27 14l5-6 5 6',
    'M24 53 21 15q11-12 22 0l-3 38ZM25 42h14M26 47h12M32 17v18m-5-6 5 6 5-6',
    'M9 51V24h6v6h6v-6h6v6h10v-6h6v6h6v-6h6v27ZM26 51V41q6-10 12 0v10M16 39h3m26 0h3M14 18q15 0 18-10 3 10 18 10Z',
    'M9 48l12-22 5 8 9-24 11 22 4-5 6 21ZM18 41l5-7m7-9 7 4 5-6M13 54h39',
    'M20 15h24M32 7v8M22 15c-16 7-16 24 0 31h20c16-7 16-24 0-31M24 15q-11 16 0 31m16-31q11 16 0 31M32 15v31m-12 4h24M32 50v8',
    'M32 49Q9 34 32 9q23 25 0 40ZM32 49Q6 49 7 22q11 1 15 8m10 19q26 0 25-27-11 1-15 8M15 53h34M32 26v23',
    'M9 32a23 23 0 1 0 46 0 23 23 0 1 0-46 0M25 32a7 7 0 1 0 14 0 7 7 0 1 0-14 0M25 32H9m30 0h16M29 26 20 12m15 14 9-14M29 38 20 52m15-14 9 14'
  ];
  const mark=symbols[r.n-19];
  return '<svg viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">'+
    (mark?'<path d="'+mark+'"/>':'<path d="M14 19 32 8l18 11v26L32 56 14 45Z"/><text x="32" y="41" fill="currentColor" stroke="none" text-anchor="middle" font-size="25" font-family="STKaiti,KaiTi,serif">'+r.relic[0]+'</text>')+'</svg>';
}
