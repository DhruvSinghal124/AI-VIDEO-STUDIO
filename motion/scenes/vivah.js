// "Vivah Panchami" — the bow of Shiva and the garland. Original paper-puppet telling.
// Note: the bow breaking follows Valmiki's Bal Kand; the garland scene follows Ramcharitmanas.
'use strict';
const SCENE = {
  lines: [
    { text: 'जिस धनुष को कोई हिला भी न सका...', dur: 2.8, hook: ['जिस धनुष को कोई', 'हिला भी न सका...'], set: 'strain' },
    { text: 'बड़े-बड़े राजा ज़ोर लगाकर हार गए', dur: 3.2, set: 'kings' },
    { text: 'राजा जनक का प्रण था, जो इस पर डोरी चढ़ाएगा, सीता उसी की होंगी', dur: 5.8, set: 'pledge' },
    { text: 'तब एक शांत राजकुमार उठे... श्री राम', dur: 3.8, set: 'rise' },
    { text: 'उन्होंने धनुष उठाया... और वह टूट गया!', dur: 4.0, set: 'snap' },
    { text: 'सीता जी ने श्री राम के गले में वरमाला डाल दी', dur: 4.2, set: 'garland' },
    { text: 'आज वही शुभ दिन है... विवाह पंचमी', dur: 3.6, set: 'today' },
    { text: 'कमेंट में लिखिए जय सियाराम, और अपनों को भेजिए', dur: 4.6, set: 'today' },
  ],
};

const INK = '#2A1A22';
const WHO = {
  ram: { skin: '#7FA6CC', hair: '#1E1830', cloth: '#E8A23A', trim: '#FFE08A', crown: '#FFD15C' },
  sita: { skin: '#E0A87E', hair: '#1E1418', cloth: '#C0303F', trim: '#FFD15C', crown: '#FFD15C', long: true },
  janak: { skin: '#B9825E', hair: '#E6E0D8', cloth: '#5B3A78', trim: '#E9C68C', crown: '#E8B44A', beard: true },
  king1: { skin: '#B07552', hair: '#241A1C', cloth: '#2F6F6A', trim: '#E9C68C', crown: '#C9A46E', moustache: true },
  king2: { skin: '#C98F68', hair: '#3A2A20', cloth: '#8E3B52', trim: '#E9C68C', crown: '#B8C4D0', moustache: true },
  king3: { skin: '#9A6448', hair: '#1E1830', cloth: '#3E5A9A', trim: '#E9C68C', crown: '#D9704C', moustache: true },
};

// mood: smile | calm | strain | wow
function puppet(ctx, name, x, y, s, t, { mood = 'calm', look = 0, hands = null, tilt = 0 } = {}) {
  const p = WHO[name], b = wave(t, 1.8, x) * 3;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  if (p.long) paper(ctx, [[-108, -190], [-40, -250], [40, -250], [108, -190], [132, 70], [-132, 70]], '#8E1F33', { seed: 2 });
  paper(ctx, [[-150, 330], [-126, 40], [-68, -14 - b], [68, -14 - b], [126, 40], [150, 330]], p.cloth, { seed: 3, shadow: 14 });
  stroke(ctx, [[-70, -6], [20, 130], [48, 330]], p.trim, 20);
  box(ctx, -28, -52, 56, 58, p.skin, { seed: 4, shadow: 4 });
  ctx.save();
  ctx.translate(0, -128 - b);
  ctx.rotate(tilt + wave(t, 0.9, x) * 0.015);
  blob(ctx, 0, -12, 102, 108, p.hair);
  blob(ctx, 0, 6, 88, 98, p.skin);
  blob(ctx, -90, 24, 11, 22, p.trim);
  blob(ctx, 90, 24, 11, 22, p.trim);
  paper(ctx, [[-90, -10], [-80, -68], [0, -96], [80, -68], [90, -10], [52, -52], [0, -60], [-52, -52]], p.hair, { seed: 5, shadow: 3 });
  paper(ctx, [[-72, -74], [-84, -140], [-42, -112], [0, -172], [42, -112], [84, -140], [72, -74], [0, -90]], p.crown, { seed: 6, jitter: 1, shadow: 8 });
  blob(ctx, 0, -112, 11, 15, '#D6404A');
  if (name === 'ram') stroke(ctx, [[-9, -56], [0, -30], [9, -56]], '#FFF4DF', 6);
  else blob(ctx, 0, -34, 7, 8, '#C0303F');
  for (const side of [-1, 1]) {
    const ex = side * 33;
    if (mood === 'smile' || mood === 'strain') {
      ctx.beginPath();
      ctx.arc(ex, mood === 'smile' ? 4 : -6, 15, mood === 'smile' ? Math.PI * 1.15 : 0.15, mood === 'smile' ? Math.PI * 1.85 : Math.PI - 0.15);
      ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.stroke();
    } else {
      blob(ctx, ex, -2, 16, mood === 'wow' ? 19 : 13, '#FFF8EA');
      blob(ctx, ex + look * 6, -1, 8, 9, INK);
      blob(ctx, ex + look * 6 + 3, -4, 3, 3, '#FFFFFF');
    }
    stroke(ctx, [[side * 52, mood === 'strain' ? -34 : -25], [side * 16, mood === 'strain' ? -16 : -29]], INK, 7);
    blob(ctx, side * 54, 32, 16, 10, 'rgba(214,80,70,0.25)');
  }
  stroke(ctx, [[0, 6], [-7, 28], [4, 30]], 'rgba(60,30,30,0.4)', 5);
  if (mood === 'wow') blob(ctx, 0, 58, 15, 18, '#5A2329');
  else if (mood === 'strain') box(ctx, -30, 48, 60, 18, '#FFF8EA', { seed: 9, shadow: 0 });
  else {
    ctx.beginPath();
    ctx.arc(0, 36, 30, 0.25 * Math.PI, 0.75 * Math.PI);
    ctx.strokeStyle = '#5A2329'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.stroke();
  }
  if (p.moustache) stroke(ctx, [[-52, 40], [-12, 42], [0, 36], [12, 42], [52, 40]], p.hair, 13);
  if (p.beard) paper(ctx, [[-72, 38], [-24, 54], [24, 54], [72, 38], [50, 110], [0, 150], [-50, 110]], p.hair, { seed: 8, shadow: 4 });
  if (mood === 'strain') for (const d of [-1, 1]) {
    const k = (t * 1.6 + (d > 0 ? 0.5 : 0)) % 1;
    blob(ctx, d * (108 + k * 50), -50 + k * 90, 9, 16, `rgba(160,220,255,${1 - k})`);
  }
  ctx.restore();
  if (hands) hands.forEach(([hx, hy], i) => {
    const side = i ? 1 : -1;
    stroke(ctx, [[side * 104, 62], [side * 152, 160], [hx, hy]], 'rgba(0,0,0,0.22)', 54);
    stroke(ctx, [[side * 104, 58], [side * 152, 156], [hx, hy - 4]], p.cloth, 48);
    blob(ctx, hx, hy - 4, 26, 23, p.skin);
    stroke(ctx, [[hx - 13, hy - 22], [hx + 13, hy - 22]], p.trim, 9);
  });
  ctx.restore();
}

// The great bow, drawn around its grip. `bend` pulls the tips in; `broken` splits it.
function bow(ctx, x, y, len, rot, { bend = 0, broken = 0 } = {}) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);
  glow(ctx, 0, 0, len * 0.62, '255,200,90', 0.35);
  const h = len / 2, belly = 90 + bend * 110;
  for (const d of [-1, 1]) {
    ctx.save();
    ctx.translate(d * broken * 150, broken * broken * 200);
    ctx.rotate(d * broken * 0.6);
    const pts = [];
    for (let i = 0; i <= 14; i++) {
      const k = i / 14;
      pts.push([d * k * h * (1 - bend * 0.12), -belly + belly * k * k + Math.sin(k * Math.PI) * 6]);
    }
    stroke(ctx, pts, '#7A3A1E', 46);
    stroke(ctx, pts, '#E8A83A', 30);
    stroke(ctx, pts, '#FFE08A', 8);
    const [tx, ty] = pts[14];
    blob(ctx, tx, ty, 30, 30, '#FFD15C');
    for (const k of [3, 6, 9]) blob(ctx, pts[k][0], pts[k][1], 25, 25, '#C0303F');
    ctx.restore();
  }
  if (!broken) stroke(ctx, [[-h * (1 - bend * 0.12), 0], [0, bend * 130], [h * (1 - bend * 0.12), 0]], '#FFF4DF', 6);
  ctx.restore();
}

const grip = (ctx, skin, points) => points.forEach(([x, y]) => { blob(ctx, x, y, 38, 34, skin); stroke(ctx, [[x - 20, y - 4], [x + 20, y - 4]], 'rgba(60,30,30,0.35)', 6); });
function hall(ctx, t, top = '#2C1846', bottom = '#A8494A') {
  const g = ctx.createLinearGradient(0, 0, 0, 1700);
  g.addColorStop(0, top);
  g.addColorStop(1, bottom);
  ctx.fillStyle = g;
  ctx.fillRect(-500, -500, 2100, 3000);
  for (const x of [-60, 250, 830, 1140]) {
    paper(ctx, [[x - 46, 620], [x + 46, 620], [x + 58, 1560], [x - 58, 1560]], '#8B4B52', { seed: 41, shadow: 24 });
    box(ctx, x - 70, 580, 140, 54, '#E9C68C', { seed: 42 });
  }
  for (let x = -200; x < 1300; x += 64) {
    const sag = Math.sin(((x + 200) % 384) / 384 * Math.PI) * 70;
    blob(ctx, x, 560 + sag + wave(t, 1.6, x) * 3, 25, 25, (x / 64) % 2 ? '#F29B38' : '#FFD36B');
  }
  box(ctx, -500, 1540, 2100, 900, '#5C2F3A', { seed: 43, shadow: 30 });
  for (let i = -3; i < 9; i++) stroke(ctx, [[i * 170, 1580], [i * 170 - 90, 2000]], 'rgba(255,210,140,0.18)', 6);
}
function sparks(ctx, t, n, color, fall = false) {
  for (let i = 0; i < n; i++) {
    const r = rng(i * 91 + 5), x = r() * 1200 - 60 + wave(t, 0.8, i) * 30;
    const y0 = r() * 1900, v = 60 + r() * 120;
    const y = ((y0 + (fall ? 1 : -1) * t * v) % 1900 + 1900) % 1900;
    blob(ctx, x, y, fall ? 17 : 6, fall ? 9 : 6, color, r() * 3 + t * (fall ? 2 : 0));
  }
}
// Each set: (ctx, t, p) where p is progress through its caption line. Returns the camera shot.
const shot = (p, list) => {
  let i = 0;
  while (i + 1 < list.length && p >= list[i + 1][0]) i++;
  const [from, a, b] = list[i], to = i + 1 < list.length ? list[i + 1][0] : 1;
  const k = clamp((p - from) / (to - from));
  return { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), z: lerp(a[2], b[2], k) };
};
const SETS = {
  strain: {
    cam: p => shot(p, [[0, [540, 1050, 1.04], [540, 1100, 1.2]]]),
    draw(ctx, t, p) {
      hall(ctx, t);
      const j = wave(t, 47) * 7 * (p > 0.15 ? 1 : 0.4);
      puppet(ctx, 'king1', 540 + j, 960, 1.35, t, { mood: 'strain', tilt: wave(t, 31) * 0.05, hands: [[-150, 290], [150, 290]] });
      bow(ctx, 540 + j * 0.3, 1420, 980, 0);
      grip(ctx, WHO.king1.skin, [[338 + j, 1352], [742 + j, 1352]]);
      for (const d of [-1, 1]) for (let i = 0; i < 3; i++) stroke(ctx, [[540 + d * (500 - i * 40), 1470 + i * 34], [540 + d * (560 - i * 40), 1490 + i * 40]], 'rgba(255,244,223,0.6)', 9);
    },
  },
  kings: {
    cam: p => shot(p, [[0, [540, 1100, 1.3], [540, 1100, 1.4]], [0.36, [540, 1100, 1.45], [540, 1090, 1.34]], [0.68, [540, 1100, 1.05], [540, 1150, 1.12]]]),
    draw(ctx, t, p) {
      hall(ctx, t, '#241640', '#8A3F55');
      if (p < 0.36) {
        puppet(ctx, 'king2', 540 + wave(t, 40) * 6, 970, 1.35, t, { mood: 'strain', hands: [[-170, 260], [110, 300]] });
        bow(ctx, 540, 1390, 950, -0.08);
      } else if (p < 0.68) {
        puppet(ctx, 'king3', 540 + wave(t, 44) * 6, 980, 1.35, t, { mood: 'strain', tilt: 0.12, hands: [[-60, 300], [190, 250]] });
        bow(ctx, 540, 1390, 950, 0.08);
      } else {
        ['king1', 'king2', 'king3'].forEach((k, i) => puppet(ctx, k, 240 + i * 300, 1100 + 20 * ramp(p, 0.68, 0.9), 0.92, t, { mood: 'calm', tilt: (i - 1) * -0.14 + 0.1 }));
        bow(ctx, 540, 1540, 900, 0);
      }
    },
  },
  pledge: {
    cam: p => shot(p, [[0, [540, 1010, 1.15], [540, 990, 1.32]], [0.34, [540, 1220, 1.12], [540, 1240, 1.02]], [0.62, [540, 1000, 1.45], [540, 1000, 1.22]]]),
    draw(ctx, t, p) {
      hall(ctx, t, '#3A2150', '#B0604A');
      if (p < 0.34) puppet(ctx, 'janak', 540, 1130, 1.6, t, { hands: [[-80, 200], [190, 30 + wave(t, 3) * 10]] });
      else if (p < 0.62) {
        bow(ctx, 540, 1360, 920, -0.12);
        box(ctx, 90, 1370, 900, 90, '#8E3B52', { seed: 50 });
        box(ctx, 210, 1460, 660, 90, '#6E2A42', { seed: 51 });
        sparks(ctx, t, 24, 'rgba(255,225,140,0.85)');
      } else {
        glow(ctx, 540, 900, 620, '255,200,120', 0.45);
        puppet(ctx, 'sita', 540, 1140, 1.6, t, { mood: 'smile', hands: [[-40, 215], [40, 215]] });
        sparks(ctx, t, 20, 'rgba(255,150,180,0.8)', true);
      }
    },
  },
  rise: {
    cam: p => shot(p, [[0, [540, 1250, 1.35], [540, 1120, 1.2]], [0.55, [540, 920, 1.5], [540, 960, 1.28]]]),
    draw(ctx, t, p) {
      hall(ctx, t, '#1C1440', '#7A4A78');
      const up = ramp(p, 0, 0.5);
      glow(ctx, 540, 980, 700, '255,215,130', 0.25 + 0.45 * ramp(p, 0.45, 0.65));
      ctx.save();
      ctx.translate(540, 1000);
      for (let i = 0; i < 18; i++) {
        ctx.rotate(Math.PI / 9);
        stroke(ctx, [[0, -300], [0, -460 - wave(t, 3, i) * 20]], `rgba(255,220,140,${0.5 * ramp(p, 0.5, 0.7)})`, 14);
      }
      ctx.restore();
      puppet(ctx, 'ram', 540, lerp(1400, 1120, up), 1.55, t, { mood: p > 0.55 ? 'smile' : 'calm' });
    },
  },
  snap: {
    cam: (p, at) => shot(p, [[0, [540, 1180, 1.15], [540, 1000, 1.08]], [at * 0.6, [540, 880, 1.25], [540, 880, 1.38]], [at, [540, 900, 1.3], [540, 1000, 1.0]]]),
    draw(ctx, t, p, at) {
      hall(ctx, t, '#2C1846', '#C96A3A');
      const lift = ramp(p, 0.05, at * 0.6), bend = ramp(p, at * 0.6, at), broke = clamp((p - at) / 0.3);
      const by = lerp(1450, 720, lift);
      puppet(ctx, 'ram', 540, 1120, 1.4, t, { mood: broke ? 'smile' : 'calm', hands: [[-190, (by - 1190) / 1.4], [190, (by - 1190) / 1.4]] });
      bow(ctx, 540, by, 900, 0, { bend, broken: broke });
      if (!broke) grip(ctx, WHO.ram.skin, [[274, by - 66 - bend * 80], [806, by - 66 - bend * 80]]);
      if (broke > 0) {
        glow(ctx, 540, by - 80, 1100, '255,245,200', 1 - ramp(broke, 0, 0.7));
        for (let i = 0; i < 26; i++) {
          const a = i * Math.PI / 13, d = 80 + broke * (520 + (i % 4) * 110);
          stroke(ctx, [[540 + Math.cos(a) * d * 0.7, by - 80 + Math.sin(a) * d * 0.7], [540 + Math.cos(a) * d, by - 80 + Math.sin(a) * d]], `rgba(255,230,150,${1 - broke})`, 13);
        }
      }
    },
  },
  garland: {
    cam: p => shot(p, [[0, [610, 1080, 1.3], [590, 1080, 1.22]], [0.34, [540, 1080, 1.0], [540, 1040, 1.12]], [0.74, [420, 990, 1.55], [420, 1000, 1.45]]]),
    draw(ctx, t, p) {
      hall(ctx, t, '#4A2458', '#D0764A');
      glow(ctx, 540, 1000, 700, '255,210,130', 0.4);
      const k = ramp(p, 0.3, 0.72);
      const gx = lerp(660, 370, k), gy = lerp(1290, 1250, k) - Math.sin(k * Math.PI) * 330;
      puppet(ctx, 'ram', 370, 1140, 1.2, t, { mood: k > 0.9 ? 'smile' : 'calm', look: 1, tilt: 0.14 * ramp(p, 0.3, 0.55) * (1 - ramp(p, 0.75, 0.9)) });
      puppet(ctx, 'sita', 750, 1160, 1.15, t, { mood: 'smile', look: -1, hands: [k < 0.95 ? [(gx - 750) / 1.15 - 30, (gy - 1160) / 1.15] : [-90, 220], [60, 230]] });
      for (let i = 0; i < 22; i++) {
        const a = i / 22 * Math.PI * 2;
        const rx = 118, ry = lerp(62, 135, ramp(p, 0.6, 0.8));
        blob(ctx, gx + Math.cos(a) * rx * 0.95, gy + Math.sin(a) * ry, 25, 25, i % 2 ? '#FFF4DF' : '#E2485A');
        blob(ctx, gx + Math.cos(a) * rx * 0.95, gy + Math.sin(a) * ry, 9, 9, '#FFD36B');
      }
      sparks(ctx, t, 34, 'rgba(255,140,170,0.9)', true);
    },
  },
  today: {
    cam: p => shot(p, [[0, [540, 1100, 1.22], [540, 1060, 1.04]], [0.22, [540, 990, 1.45], [540, 990, 1.55]], [0.44, [540, 1100, 1.0], [540, 1080, 1.12]], [0.72, [540, 1030, 1.3], [540, 1060, 1.06]]]),
    draw(ctx, t) {
      hall(ctx, t, '#161040', '#8A3A62');
      glow(ctx, 540, 980, 760, '255,205,120', 0.45);
      paper(ctx, [[150, 800], [540, 610], [930, 800]], '#C0303F', { seed: 60, shadow: 26 });
      paper(ctx, [[230, 800], [540, 660], [850, 800]], '#E8A23A', { seed: 61, shadow: 0 });
      puppet(ctx, 'ram', 375, 1150, 1.15, t, { mood: 'smile', look: 1, hands: [[-70, 190], [105, 205]] });
      puppet(ctx, 'sita', 705, 1170, 1.1, t, { mood: 'smile', look: -1, hands: [[-105, 195], [70, 190]] });
      for (let i = 0; i < 6; i++) {
        const x = 130 + i * 164;
        glow(ctx, x, 1570, 110, '255,180,70', 0.6);
        blob(ctx, x, 1600, 46, 20, '#B8562E');
        blob(ctx, x, 1566 + wave(t, 9, i) * 3, 13, 30 + wave(t, 11, i) * 4, '#FFD45E');
      }
      sparks(ctx, t, 26, 'rgba(255,215,120,0.8)');
    },
  },
};

// The bow breaks as the narrator says the second half of the line.
function snapPoint(line) {
  const second = line.talk && line.talk.length > 1 ? line.talk[line.talk.length - 1][0] + 0.35 : null;
  return second ? clamp((second - line.start) / (line.end - line.start), 0.4, 0.75) : 0.6;
}
SCENE.draw = function (ctx, t) {
  let i = 0;
  while (i + 1 < SCENE.lines.length && t >= SCENE.lines[i + 1].start) i++;
  const line = SCENE.lines[i], p = clamp((t - line.start) / (line.end - line.start));
  const set = SETS[line.set], at = snapPoint(line);
  // The closing set runs across two lines as one move.
  const first = SCENE.lines.findIndex(l => l.set === line.set);
  const span = SCENE.lines.filter(l => l.set === line.set);
  const q = span.length > 1 ? clamp((t - SCENE.lines[first].start) / (span[span.length - 1].end - SCENE.lines[first].start)) : p;
  const cam = set.cam(q, at);
  const hit = line.set === 'snap' && p > at ? Math.exp(-(t - line.start - at * (line.end - line.start)) * 5) : 0;
  cam.x += wave(t, 61) * 34 * hit;
  cam.y += wave(t, 73) * 34 * hit;
  ctx.clearRect(0, 0, W, H);
  withCamera(ctx, cam, 1, () => set.draw(ctx, t, q, at));
  // A quick warm flash marks each cut between lines.
  const since = t - line.start;
  if (i && first === i && since < 0.18) {
    ctx.fillStyle = `rgba(255,232,190,${0.55 * (1 - since / 0.18)})`;
    ctx.fillRect(0, 0, W, H);
  }
  finish(ctx, t);
  captions(ctx, t, SCENE.lines);
  const last = SCENE.lines[SCENE.lines.length - 1];
  const end = ramp(t, last.start + 0.3, last.start + 0.8);
  if (end > 0) {
    ctx.save();
    ctx.globalAlpha = end;
    box(ctx, 190, 1660, 700, 118, '#FFF4DF', { seed: 90, shadow: 26 });
    ctx.fillStyle = INK;
    ctx.font = '50px Story';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('जय सियाराम 🙏  ·  चितकथा', 540, 1722);
    ctx.restore();
  }
};
