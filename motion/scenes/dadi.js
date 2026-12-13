// "Ek roti zyada" — an original story about a grandmother's fifth roti.
'use strict';
const SCENE = {
  lines: [
    { text: 'दादी रोज़ एक रोटी ज़्यादा क्यों बनाती थी?', dur: 3.4, hook: ['दादी रोज़ एक रोटी', 'ज़्यादा क्यों बनाती थी?'], set: 'kitchen', cam: [[540, 1150, 1.25], [540, 1100, 1.12]] },
    { text: 'घर में हम चार थे... पर रोटियाँ पाँच बनती थीं', dur: 4.6, set: 'kitchen', cam: [[540, 1100, 1.12], [590, 1180, 1.35]] },
    { text: 'आख़िरी रोटी पर घी लगाकर, वो कपड़े में लपेट देतीं', dur: 4.8, set: 'wrap', cam: [[540, 1100, 1.05], [540, 1150, 1.22]] },
    { text: 'मैं पूछता, “ये किसकी है?” वो बस मुस्कुरा देतीं', dur: 4.8, set: 'ask', cam: [[540, 1060, 1.02], [540, 1010, 1.16]] },
    { text: 'फिर एक रात, मैंने छुपकर देखा...', dur: 3.8, set: 'peek', cam: [[430, 1120, 1.3], [580, 1120, 1.08]] },
    { text: 'दरवाज़े पर एक थका हुआ मुसाफ़िर बैठा था', dur: 4.6, set: 'door', cam: [[700, 1220, 1.4], [540, 1100, 1.05]] },
    { text: 'दादी बोलीं, “बेटा, भूख वक़्त पूछकर नहीं आती”', dur: 5.0, set: 'face', cam: [[540, 1040, 1.0], [540, 1000, 1.18]] },
    { text: 'आज दादी नहीं हैं...', dur: 3.4, set: 'today', cam: [[430, 930, 1.45], [470, 960, 1.35]] },
    { text: 'पर मेरे घर अब भी, एक रोटी ज़्यादा बनती है', dur: 5.6, set: 'today', cam: [[470, 960, 1.35], [540, 1100, 1.05]] },
  ],
};

const INK = '#2A1A22';
const PEOPLE = {
  dadi: { skin: '#C98F68', hair: '#E8E2DC', cloth: '#8E3B52', trim: '#E9C68C', style: 'bun', glasses: true },
  child: { skin: '#D29A72', hair: '#241A1C', cloth: '#3C7A78', trim: '#FFD36B', style: 'short' },
  guest: { skin: '#A8745A', hair: '#6D6A6E', cloth: '#6B6257', trim: '#B5A58E', style: 'turban' },
  grown: { skin: '#D29A72', hair: '#241A1C', cloth: '#3C7A78', trim: '#FFD36B', style: 'short', beard: true },
};

// Front-facing bust with a face. mood: smile | open | tired | sad. arms: [[x,y],[x,y]] hand targets.
function character(ctx, who, x, y, size, t, { mood = 'smile', look = 0, arms = null, tilt = 0 } = {}) {
  const p = PEOPLE[who], breathe = wave(t, 1.8, x) * 3;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(size, size);
  paper(ctx, [[-150, 250], [-128, 40], [-70, -14 - breathe], [70, -14 - breathe], [128, 40], [150, 250]], p.cloth, { seed: 3, shadow: 14 });
  stroke(ctx, [[-70, -8], [10, 110], [40, 250]], p.trim, 16);
  box(ctx, -28, -52, 56, 58, p.skin, { seed: 4, shadow: 4 });
  ctx.save();
  ctx.translate(0, -130 - breathe);
  ctx.rotate(tilt + wave(t, 0.9, x) * 0.02);
  if (p.style === 'bun') { blob(ctx, 0, -96, 52, 44, p.hair); blob(ctx, 0, -8, 108, 112, p.hair); }
  blob(ctx, -92, 6, 17, 24, p.skin);
  blob(ctx, 92, 6, 17, 24, p.skin);
  blob(ctx, 0, 4, 92, 102, p.skin);
  if (p.style === 'bun') {
    paper(ctx, [[-94, 0], [-86, -70], [-36, -104], [36, -104], [86, -70], [94, 0], [62, -52], [4, -72], [-58, -52]], p.hair, { seed: 5, shadow: 3 });
    stroke(ctx, [[0, -104], [2, -72]], '#C0392B', 7);
    blob(ctx, 0, -40, 7, 7, '#C0392B');
  } else if (p.style === 'turban') {
    paper(ctx, [[-102, -34], [-80, -102], [0, -126], [84, -100], [102, -34], [40, -58], [-40, -56]], p.trim, { seed: 6, shadow: 6 });
    stroke(ctx, [[-90, -62], [0, -92], [90, -68]], 'rgba(0,0,0,0.2)', 8);
  } else {
    paper(ctx, [[-96, -8], [-90, -76], [-40, -114], [40, -112], [92, -72], [96, -10], [70, -56], [20, -66], [-30, -52], [-72, -58]], p.hair, { seed: 7, shadow: 3 });
  }
  if (p.beard || p.style === 'turban') {
    paper(ctx, [[-70, 40], [-30, 58], [30, 58], [70, 40], [46, 96], [0, 110], [-46, 96]], p.beard ? p.hair : '#8D8890', { seed: 8, shadow: 0 });
  }
  const blink = (t * 0.55 + x * 0.001) % 1 < 0.045;
  for (const side of [-1, 1]) {
    const ex = side * 34, happy = mood === 'smile';
    ctx.beginPath();
    if (happy || blink) {
      ctx.arc(ex, happy ? 4 : -2, 15, happy ? Math.PI * 1.15 : 0.15, happy ? Math.PI * 1.85 : Math.PI - 0.15);
      ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.stroke();
    } else {
      blob(ctx, ex, -2, 15, mood === 'tired' ? 7 : 17, '#FFF8EA');
      blob(ctx, ex + look * 6, mood === 'tired' ? -1 : 0, 8, mood === 'tired' ? 6 : 9, INK);
      blob(ctx, ex + look * 6 + 3, -3, 3, 3, '#FFFFFF');
    }
    const inner = mood === 'sad' || mood === 'tired' ? -36 : -28;
    stroke(ctx, [[side * 52, -26], [side * 18, inner]], p.hair === '#E8E2DC' ? '#BDB4AE' : INK, 7);
    if (p.glasses) {
      ctx.beginPath(); ctx.arc(ex, 0, 29, 0, Math.PI * 2);
      ctx.strokeStyle = '#E9C68C'; ctx.lineWidth = 5; ctx.stroke();
    }
    blob(ctx, side * 56, 32, 17, 11, 'rgba(214,80,70,0.28)');
  }
  if (p.glasses) stroke(ctx, [[-6, -2], [6, -2]], '#E9C68C', 5);
  stroke(ctx, [[0, 6], [-8, 28], [4, 30]], 'rgba(90,40,30,0.45)', 5);
  if (mood === 'open') blob(ctx, 0, 56, 17, 20, '#5A2329');
  else {
    ctx.beginPath();
    if (mood === 'smile') ctx.arc(0, 36, 32, 0.22 * Math.PI, 0.78 * Math.PI);
    else ctx.arc(0, 80, 26, 1.3 * Math.PI, 1.7 * Math.PI);
    ctx.strokeStyle = '#5A2329'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.stroke();
  }
  ctx.restore();
  if (arms) arms.forEach(([hx, hy], i) => {
    const side = i ? 1 : -1;
    stroke(ctx, [[side * 108, 62], [side * 150, 170], [hx, hy]], 'rgba(0,0,0,0.22)', 56);
    stroke(ctx, [[side * 108, 58], [side * 150, 166], [hx, hy - 4]], p.cloth, 50);
    blob(ctx, hx, hy - 4, 27, 24, p.skin);
    stroke(ctx, [[hx - 14, hy - 22], [hx + 14, hy - 22]], p.trim, 9);
  });
  ctx.restore();
}

function roti(ctx, x, y, r, puff = 0, seed = 1) {
  blob(ctx, x, y + 6, r, r * 0.36 + puff * 16, 'rgba(0,0,0,0.25)');
  blob(ctx, x, y - puff * 14, r, r * 0.34 + puff * 24, '#E8C07D');
  const n = rng(seed * 31 + 5);
  for (let i = 0; i < 8; i++) blob(ctx, x + (n() - 0.5) * r * 1.4, y - puff * 18 + (n() - 0.5) * r * 0.35, 5 + n() * 8, 3 + n() * 3, 'rgba(120,70,30,0.6)');
}
function flame(ctx, x, y, t, s = 1) {
  glow(ctx, x, y - 30, 280 * s, '255,150,50', 0.4 + 0.05 * wave(t, 11));
  for (let i = 0; i < 5; i++) {
    const fx = x + (i - 2) * 30 * s, h = (62 + wave(t, 9 + i, i * 2) * 22) * s;
    paper(ctx, [[fx - 22 * s, y], [fx + wave(t, 7, i) * 9, y - h], [fx + 22 * s, y]], '#F2812E', { seed: i + 2, jitter: 1, shadow: 0 });
    paper(ctx, [[fx - 11 * s, y], [fx + wave(t, 8, i) * 6, y - h * 0.55], [fx + 11 * s, y]], '#FFD36B', { seed: i + 9, jitter: 1, shadow: 0 });
  }
}
function lantern(ctx, x, y, t) {
  const sway = wave(t, 1.1) * 0.05;
  ctx.save();
  ctx.translate(x, y - 260);
  ctx.rotate(sway);
  stroke(ctx, [[0, -200], [0, 200]], INK, 5);
  glow(ctx, 0, 260, 380, '255,196,100', 0.45);
  box(ctx, -38, 215, 76, 92, '#FFE3A0', { seed: 12 });
  box(ctx, -52, 196, 104, 24, '#5A3A32', { seed: 13 });
  box(ctx, -48, 304, 96, 22, '#5A3A32', { seed: 14 });
  ctx.restore();
}
function wall(ctx, top, bottom, floor) {
  const g = ctx.createLinearGradient(0, 0, 0, 1700);
  g.addColorStop(0, top);
  g.addColorStop(1, bottom);
  ctx.fillStyle = g;
  ctx.fillRect(-400, -400, 1900, 2800);
  if (floor) box(ctx, -400, 1500, 1900, 900, floor, { seed: 15, jitter: 6, shadow: 26 });
}
function shelf(ctx, x, y) {
  box(ctx, x, y, 320, 24, '#6E4034', { seed: 16 });
  [['#C9A46E', 70], ['#A9572F', 100], ['#D9B16A', 58]].forEach(([c, h], i) => {
    box(ctx, x + 24 + i * 100, y - h, 70, h, c, { seed: 17 + i, shadow: 8 });
    box(ctx, x + 34 + i * 100, y - h - 16, 50, 18, '#5A3A32', { seed: 20 + i, shadow: 4 });
  });
}

// With narration, the mouth follows the spoken stretches; without it, a fixed window.
const talking = (line, t, fallback) => line.talk ? line.talk.some(([a, b]) => t >= a && t < b) : fallback;

const SETS = {
  kitchen(ctx, t, u) {
    wall(ctx, '#3A2440', '#8A4A3C', '#5C332C');
    shelf(ctx, 90, 760);
    lantern(ctx, 830, 760, t);
    character(ctx, 'child', 300, 1230, 0.9, t, { mood: 'open', look: 1 });
    character(ctx, 'dadi', 640, 1140, 1.25, t, { mood: 'smile', arms: [[-115 + wave(t, 4) * 26, 190], [115 + wave(t, 4) * 26, 190]] });
    box(ctx, 420, 1490, 440, 150, '#8B4B36', { seed: 22 });
    flame(ctx, 640, 1560, t);
    blob(ctx, 640, 1465, 190, 44, '#2E2630');
    roti(ctx, 640, 1452, 120, Math.max(0, wave(t, 1.4)), 2);
    blob(ctx, 930, 1560, 140, 40, '#C9A46E');
    for (let i = 0; i < 5; i++) {
      const drop = ramp(u, 0.5 + i * 0.45, 0.95 + i * 0.45);
      if (drop > 0) roti(ctx, 930, 1545 - i * 24 - (1 - drop) * 160, 108, 0, i + 3);
    }
  },
  wrap(ctx, t, u) {
    wall(ctx, '#5C332C', '#7A4636');
    for (let y = 250; y < 2100; y += 190) stroke(ctx, [[-300, y], [1400, y + 14]], 'rgba(40,15,10,0.25)', 6);
    glow(ctx, 540, 1100, 700, '255,190,100', 0.35);
    paper(ctx, [[540, 690], [950, 1110], [540, 1530], [130, 1110]], '#C0463C', { seed: 23, shadow: 30 });
    paper(ctx, [[540, 750], [890, 1110], [540, 1470], [190, 1110]], '#D9604C', { seed: 24, shadow: 0 });
    ctx.save();
    ctx.translate(540, 1110);
    ctx.scale(1, 2.1);
    roti(ctx, 0, 0, 260, 0, 9);
    ctx.restore();
    const spread = ramp(u, 0.2, 2.0);
    ctx.save();
    ctx.globalAlpha = 0.55 * spread;
    blob(ctx, 540, 1100, 170 * spread, 120 * spread, '#FFD35A');
    ctx.restore();
    const fold = ramp(u, 2.4, 3.8);
    if (fold > 0) {
      paper(ctx, [[130, 1110], [130 + 500 * fold, 900], [130 + 540 * fold, 1110], [130 + 500 * fold, 1320]], '#B33E36', { seed: 25 });
      paper(ctx, [[950, 1110], [950 - 500 * fold, 920], [950 - 540 * fold, 1110], [950 - 500 * fold, 1300]], '#C9503F', { seed: 26 });
    }
    const hx = 540 + wave(t, 3) * 90 * (1 - fold), hy = 1130 + wave(t, 6) * 24 * (1 - fold);
    stroke(ctx, [[1150, 1750], [hx + 150, hy + 170]], PEOPLE.dadi.cloth, 150);
    stroke(ctx, [[hx + 170, hy + 190], [hx + 30, hy + 40]], PEOPLE.dadi.skin, 92);
    blob(ctx, hx + 10, hy + 20, 72, 58, PEOPLE.dadi.skin, 0.7);
    stroke(ctx, [[hx + 130, hy + 120], [hx + 185, hy + 175]], '#E9C68C', 24);
  },
  ask(ctx, t, u) {
    wall(ctx, '#3A2440', '#9A5540', '#5C332C');
    lantern(ctx, 540, 660, t);
    const asking = u < 2.4;
    character(ctx, 'child', 300, 1270, 1.2, t, { mood: asking && wave(t, 12) > -0.2 ? 'open' : 'sad', look: 1, tilt: -0.08, arms: asking ? [[-90, 210], [175, 40 + wave(t, 3) * 8]] : null });
    character(ctx, 'dadi', 790, 1160, 1.35, t, { mood: u < 2.3 ? 'sad' : 'smile', look: -1, tilt: 0.1 * ramp(u, 2.2, 3.0), arms: [[-110, 235], [60, 250]] });
    box(ctx, 690, 1500, 250, 60, '#D9604C', { seed: 27 });
  },
  peek(ctx, t, u) {
    wall(ctx, '#141634', '#2B2A52', '#1F1A36');
    glow(ctx, 770, 1100, 620, '255,180,90', 0.5);
    box(ctx, 590, 640, 380, 880, '#F2B661', { seed: 28, shadow: 30 });
    character(ctx, 'dadi', 800, 1190, 0.92, t, { mood: 'smile', look: 1, arms: [[-40, 190], [150, 170]] });
    roti(ctx, 938, 1340, 62, 0, 4);
    box(ctx, -300, 420, 640, 1500, '#231C3C', { seed: 29, jitter: 5, shadow: 34 });
    const out = ramp(u, 0.3, 1.5);
    character(ctx, 'child', lerp(170, 350, out), 1330, 1.0, t, { mood: 'open', look: 1, tilt: 0.14 * out });
    box(ctx, -300, 420, 590, 1500, '#2F2650', { seed: 30, jitter: 5, shadow: 34 });
    stroke(ctx, [[290, 1210], [300, 1290]], PEOPLE.child.skin, 36);
  },
  door(ctx, t, u) {
    wall(ctx, '#111436', '#38376B', '#241F42');
    const r = rng(8);
    for (let i = 0; i < 50; i++) { ctx.globalAlpha = 0.4 + 0.5 * Math.abs(wave(t, 1, i)); blob(ctx, r() * 1100, 300 + r() * 500, 3, 3, '#FFF4DF'); }
    ctx.globalAlpha = 1;
    box(ctx, 40, 640, 520, 880, '#8A5446', { seed: 31, shadow: 24 });
    box(ctx, 150, 760, 300, 760, '#F2B661', { seed: 32 });
    glow(ctx, 300, 1150, 520, '255,190,100', 0.45);
    const give = ramp(u, 1.2, 3.0);
    character(ctx, 'guest', 800, 1280, 1.02, t, { mood: give > 0.85 ? 'smile' : 'tired', look: -1, tilt: -0.1 * (1 - give), arms: [[lerp(-60, -175, give), lerp(230, 110, give)], [70, 240]] });
    character(ctx, 'dadi', 300, 1180, 1.05, t, { mood: 'smile', look: 1, arms: [[-60, 230], [lerp(70, 285, give), lerp(210, 140, give)]] });
    roti(ctx, 300 + lerp(70, 285, give) * 1.05, 1180 + lerp(210, 140, give) * 1.05 - 30, 70, 0, 6);
  },
  face(ctx, t, u) {
    wall(ctx, '#5A2F3C', '#C9774A');
    glow(ctx, 540, 1000, 800, '255,205,130', 0.55);
    for (let i = 0; i < 30; i++) {
      const r = rng(i * 77 + 3);
      blob(ctx, r() * 1100 + wave(t, 0.6, i) * 30, 400 + ((r() * 1500 - t * (20 + r() * 30)) % 1500 + 1500) % 1500, 5, 5, 'rgba(255,225,170,0.6)');
    }
    character(ctx, 'dadi', 540, 1270, 2.25, t, { mood: talking(SCENE.lines[6], t, u < 3.1) && wave(t, 11) > 0 ? 'open' : 'smile' });
  },
  today(ctx, t, u) {
    const later = SCENE.lines[8].start;
    const warm = ramp(t, later - 0.2, later + 2.2);
    wall(ctx, warm > 0.5 ? '#3A2C48' : '#2A3050', warm > 0.5 ? '#B06A48' : '#56637E', '#4A3440');
    box(ctx, 180, 700, 380, 450, '#E9C68C', { seed: 33, shadow: 24 });
    box(ctx, 210, 730, 320, 390, '#6E3B4C', { seed: 34, shadow: 0 });
    character(ctx, 'dadi', 370, 1020, 0.72, 0.3, { mood: 'smile' });
    for (let x = 190; x < 570; x += 38) blob(ctx, x, 705 + Math.sin((x - 190) / 380 * Math.PI) * 80 + wave(t, 1.5, x) * 2, 24, 24, x % 76 ? '#F29B38' : '#FFD36B');
    const come = ramp(t, later, later + 1.4);
    if (come > 0) {
      ctx.save();
      ctx.globalAlpha = come;
      glow(ctx, 760, 1350, 620, '255,180,90', 0.5);
      character(ctx, 'grown', 760, 1240, 1.2, t, { mood: 'smile', look: -1, arms: [[-110 + wave(t, 4) * 24, 180], [105 + wave(t, 4) * 24, 180]] });
      ctx.restore();
    }
    box(ctx, -300, 1520, 1700, 90, '#7A4A3C', { seed: 35 });
    flame(ctx, 760, 1640, t, 0.7);
    blob(ctx, 760, 1520, 170, 38, '#2E2630');
    roti(ctx, 760, 1508, 108, Math.max(0, wave(t, 1.4)), 2);
    blob(ctx, 310, 1530, 150, 36, '#C9A46E');
    for (let i = 0; i < 5; i++) {
      const drop = i < 4 ? 1 : ramp(t, later + 2.0, later + 2.6);
      if (drop > 0) roti(ctx, 310, 1515 - i * 24 - (1 - drop) * 190, 115, 0, i + 3);
    }
  },
};

// Each line has its own set and camera move; a change of set cross-fades.
function frame(ctx, t, i) {
  const line = SCENE.lines[i];
  let first = i;
  while (first > 0 && SCENE.lines[first - 1].set === line.set) first--;
  const k = ease((t - line.start) / (line.end - line.start));
  const [a, b] = line.cam;
  ctx.clearRect(0, 0, W, H);
  withCamera(ctx, { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), z: lerp(a[2], b[2], k) }, 1,
    () => SETS[line.set](ctx, t, t - SCENE.lines[first].start));
}
const BUFFER = document.createElement('canvas');
BUFFER.width = W;
BUFFER.height = H;

SCENE.draw = function (ctx, t) {
  let i = 0;
  while (i + 1 < SCENE.lines.length && t >= SCENE.lines[i + 1].start) i++;
  const line = SCENE.lines[i], fade = clamp((t - line.start) / 0.45);
  if (i && fade < 1 && SCENE.lines[i - 1].set !== line.set) {
    frame(ctx, t, i - 1);
    frame(BUFFER.getContext('2d'), t, i);
    ctx.save();
    ctx.globalAlpha = fade;
    ctx.drawImage(BUFFER, 0, 0);
    ctx.restore();
  } else frame(ctx, t, i);
  finish(ctx, t);
  captions(ctx, t, SCENE.lines);
  const last = SCENE.lines[SCENE.lines.length - 1];
  const end = ramp(t, last.end - 2.2, last.end - 1.6);
  if (end > 0) {
    ctx.save();
    ctx.globalAlpha = end;
    box(ctx, 130, 1650, 820, 120, '#FFF4DF', { seed: 90, shadow: 26 });
    ctx.fillStyle = INK;
    ctx.font = '48px Story';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('आपके घर में ऐसा कौन करता था?', 540, 1712);
    ctx.restore();
  }
};
