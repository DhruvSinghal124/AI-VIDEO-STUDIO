// "One second handshake" — a reported cricket moment told with graphics only.
// No faces, likenesses, team or broadcaster logos: real footage goes in the clip slots.
// Facts: handshake 10 Dec 2026 (MyKhel); gesture after 50 and 100 on 13 Dec (Dainik Jagran).
'use strict';
const L = (text, art, extra = {}) => ({ text, dur: 2.5, art, ...extra });
const SCENE = {
  mood: 'sports',
  tts: { speed: 1.33, pause: 0.07, tail: 0.6 },
  labels: false, // true marks every slot where real footage belongs
  lines: [
    L('एक सेकंड का Handshake…', 'shake', { say: 'एक सेकंड का हैंडशेक…', hook: ['एक सेकंड का Handshake…', 'फिर Bat का जवाब!'], clip: 'handshake', sfx: ['boom'] }),
    L('फिर विराट का ऐसा इशारा,', 'gesture', { clip: 'fifty', sfx: ['riser'] }),
    L('कि कैमरा सीधे गौतम गंभीर पर!', 'camera', { clip: 'dugout', sfx: ['boom'] }),
    L('10 दिसंबर, विशाखापट्टनम।', 'date1', { say: 'दस दिसंबर, विशाखापट्टनम।', sfx: ['boom'] }),
    L('Practice में विराट और गंभीर आमने-सामने आए।', 'practice', { say: 'प्रैक्टिस में विराट और गंभीर आमने-सामने आए।', clip: 'practice' }),
    L('हाथ मिलाया… और अपने-अपने रास्ते।', 'apart', { clip: 'handshake' }),
    L('उस छोटे से Moment ने बहस छेड़ दी।', 'social', { say: 'उस छोटे से मोमेंट ने बहस छेड़ दी।', sfx: ['riser'] }),
    L('13 दिसंबर, India vs Sri Lanka.', 'match', { say: 'तेरह दिसंबर, इंडिया वर्सेस श्रीलंका।', sfx: ['boom'] }),
    L('विराट ने अर्धशतक पूरा किया,', 'fifty', { clip: 'batting', sfx: ['crowd'] }),
    L('और बल्ले की तरफ इशारा करके हाथ से Gesture किया,', 'gesture', { say: 'और बल्ले की तरफ़ इशारा करके हाथ से जेस्चर किया,', clip: 'fifty', sfx: ['boom', 'crowd'] }),
    L('मानो कह रहे हों, My bat does the talking!', 'quote', { say: 'मानो कह रहे हों, माय बैट डज़ द टॉकिंग!', clip: 'fifty', sfx: ['riser'] }),
    L('असली चर्चा तब हुई,', 'tension', { sfx: ['heart'] }),
    L('जब Camera गंभीर की तरफ घूम गया।', 'camera', { say: 'जब कैमरा गंभीर की तरफ़ घूम गया।', clip: 'dugout', sfx: ['boom'] }),
    L('शतक के बाद विराट ने वही Gesture दोहराया!', 'century', { say: 'शतक के बाद विराट ने वही जेस्चर दोहराया!', clip: 'century', sfx: ['boom', 'crowd'] }),
    L('कुछ ने इसे जवाब माना…', 'view1', { clip: 'century' }),
    L('कुछ ने पुराना Signature Celebration।', 'view2', { say: 'कुछ ने पुराना सिग्नेचर सेलिब्रेशन।', say: 'कुछ ने इसे सिर्फ़ उनका पुराना सिग्नेचर सेलिब्रेशन बताया।' }),
    L('लेकिन एक बात तय है,', 'split', { sfx: ['riser'] }),
    L('क्रिकेट में बल्ला बोलता है… और Social Media कहानी बना लेता है!', 'final', { say: 'क्रिकेट में बल्ला बोलता है… और सोशल मीडिया कहानी बना लेता है!', sfx: ['boom'] }),
    L('आपको क्या लगता है?', 'ask'),
  ],
};

const GOLD = '#FFC93C', BLUE = '#2F7BFF', RED = '#FF4D5A', PAPER = '#F4F7FF';
function write(ctx, text, x, y, size, color = PAPER, scale = 1) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  ctx.font = `${size}px Story`;
  while (ctx.measureText(text).width > 960 && size > 24) ctx.font = `${--size}px Story`;
  ctx.lineWidth = size * 0.13;
  ctx.strokeStyle = 'rgba(3,6,18,0.9)';
  ctx.strokeText(text, 0, 0);
  ctx.fillStyle = color;
  ctx.fillText(text, 0, 0);
  ctx.restore();
}
// Slam-in scale used for every big element.
const pop = (s, delay = 0) => { const k = clamp((s - delay) / 0.22); return k <= 0 ? 0 : 1 + 0.35 * Math.pow(1 - k, 3); };
function slab(ctx, x, y, w, h, color, radius = 36) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, radius);
  ctx.fillStyle = color;
  ctx.fill();
}
function stadium(ctx, t) {
  ctx.fillStyle = (() => { const g = ctx.createLinearGradient(0, 0, 0, 1920); g.addColorStop(0, '#040816'); g.addColorStop(0.55, '#0B1F45'); g.addColorStop(1, '#04140E'); return g; })();
  ctx.fillRect(-200, -200, 1500, 2400);
  for (const x of [90, 990]) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.beginPath();
    ctx.moveTo(x, 470);
    ctx.lineTo(540 - 260 + wave(t, 0.7, x) * 200, 1750);
    ctx.lineTo(540 + 260 + wave(t, 0.7, x) * 200, 1750);
    ctx.fillStyle = 'rgba(120,170,255,0.07)';
    ctx.fill();
    ctx.restore();
    glow(ctx, x, 470, 210, '210,230,255', 0.75);
    for (let i = 0; i < 9; i++) blob(ctx, x - 30 + (i % 3) * 30, 440 + Math.floor(i / 3) * 28, 10, 10, '#FFFFFF');
  }
  const r = rng(12);
  for (let i = 0; i < 420; i++) blob(ctx, r() * 1080, 1470 + r() * 190, 3, 3, `rgba(${170 + r() * 80},${180 + r() * 60},255,${0.15 + 0.35 * Math.abs(wave(t, 2, i))})`);
  ctx.beginPath();
  ctx.ellipse(540, 1900, 800, 230, 0, 0, Math.PI * 2);
  ctx.fillStyle = '#0E3A26';
  ctx.fill();
  path(ctx, [[470, 1690], [610, 1690], [700, 1920], [380, 1920]], '#8C7A52');
}
function path(ctx, pts, fill) {
  ctx.beginPath();
  pts.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p));
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
}
function bat(ctx, x, y, s, rot) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.scale(s, s);
  glow(ctx, 0, 80, 330, '255,200,70', 0.35);
  slab(ctx, -26, -330, 52, 200, '#1B2440', 24);
  for (let i = 0; i < 6; i++) stroke(ctx, [[-24, -310 + i * 28], [24, -296 + i * 28]], BLUE, 9);
  path(ctx, [[-28, -135], [28, -135], [72, -80], [78, 290], [40, 330], [-40, 330], [-78, 290], [-72, -80]], '#E6C187');
  path(ctx, [[0, -105], [16, -70], [18, 300], [0, 322]], '#C99E62');
  for (const gx of [-46, -24, 36, 56]) stroke(ctx, [[gx, -55], [gx * 1.08, 275]], 'rgba(140,100,55,0.45)', 4);
  ctx.restore();
}
// A generic gloved hand and forearm reaching in from one side.
function arm(ctx, dir, x, y, sleeve) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(dir, 1);
  stroke(ctx, [[-640, 120], [-210, 34]], sleeve, 170);
  stroke(ctx, [[-220, 36], [-90, 8]], '#C58F68', 126);
  blob(ctx, -40, 4, 108, 82, '#D9A57C');
  for (let i = 0; i < 4; i++) stroke(ctx, [[-30, -30 + i * 36], [92 - i * 6, -16 + i * 34]], i % 2 ? '#CF9A72' : '#D9A57C', 34);
  stroke(ctx, [[-70, -50], [10, -92], [70, -60]], '#D9A57C', 36);
  ctx.restore();
}
function handshake(ctx, s, apart = 0) {
  const meet = ramp(s, 0, 0.35), off = lerp(300, 0, meet) + apart * 520;
  const bounce = wave(s, 18) * 10 * (meet === 1 && !apart ? 1 : 0);
  arm(ctx, 1, 500 - off, 1040 + bounce, BLUE);
  arm(ctx, -1, 580 + off, 1062 + bounce, '#1D2B55');
  if (meet === 1 && !apart) {
    const k = clamp((s - 0.35) * 2.2);
    for (let i = 0; i < 16; i++) {
      const a = i * Math.PI / 8;
      stroke(ctx, [[540 + Math.cos(a) * (160 + k * 190), 1045 + Math.sin(a) * (130 + k * 170)], [540 + Math.cos(a) * (205 + k * 230), 1045 + Math.sin(a) * (165 + k * 210)]], `rgba(255,201,60,${1 - k})`, 12);
    }
  }
}
function card(ctx, y, h, color, s, delay, draw) {
  const k = pop(s, delay);
  if (!k) return;
  ctx.save();
  ctx.translate(540, y + h / 2);
  ctx.scale(k, k);
  slab(ctx, -450, -h / 2, 900, h, 'rgba(9,16,38,0.92)');
  slab(ctx, -450, -h / 2, 18, h, color, 9);
  draw();
  ctx.restore();
}
function counter(ctx, t, s, from, to, label) {
  const k = ramp(s, 0.1, 1.1), value = Math.round(lerp(from, to, k));
  ctx.save();
  ctx.translate(540, 1030);
  for (let i = 0; i < 48; i++) {
    const a = i / 48 * Math.PI * 2 - Math.PI / 2;
    stroke(ctx, [[Math.cos(a) * 340, Math.sin(a) * 340], [Math.cos(a) * 385, Math.sin(a) * 385]], i / 48 <= k ? GOLD : '#253258', 20);
  }
  ctx.restore();
  write(ctx, String(value), 540, 1010, 360, k === 1 ? GOLD : PAPER, k === 1 ? 1 + 0.05 * Math.abs(wave(t, 8)) : 1);
  write(ctx, label, 540, 1215, 58);
}
function namePlate(ctx, x, y, initials, name, color, k) {
  if (!k) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(k, k);
  blob(ctx, 0, 0, 190, 190, color);
  blob(ctx, 0, 0, 166, 166, '#0A1230');
  write(ctx, initials, 0, -6, 150, PAPER);
  write(ctx, name, 0, 262, 56);
  ctx.restore();
}

const ART = {
  shake(ctx, t, s) {
    handshake(ctx, s);
    write(ctx, '1 SEC', 540, 1390, 130, GOLD, pop(s, 0.45));
  },
  gesture(ctx, t, s) {
    bat(ctx, 640, 1040, 1.35, 0.42 + wave(t, 3) * 0.04);
    const jab = Math.abs(wave(s, 6)) * 45;
    ctx.save();
    ctx.translate(260 + jab, 1090);
    stroke(ctx, [[-420, 190], [-60, 30]], BLUE, 130);
    blob(ctx, -20, 20, 92, 74, '#D9A57C');
    stroke(ctx, [[0, -6], [190, -44]], '#D9A57C', 46);
    for (let i = 0; i < 3; i++) stroke(ctx, [[0, 20 + i * 28], [72, 24 + i * 24]], '#CF9A72', 30);
    ctx.restore();
    for (let i = 0; i < 3; i++) {
      const k = (t * 1.6 + i / 3) % 1;
      ctx.beginPath();
      ctx.arc(520, 1040, 40 + k * 130, -0.9, 0.9);
      ctx.strokeStyle = `rgba(255,201,60,${1 - k})`;
      ctx.lineWidth = 12;
      ctx.stroke();
    }
  },
  camera(ctx, t, s) {
    const turn = ramp(s, 0, 0.55), x = 540 + (1 - turn) * 900;
    if (turn < 1) for (let i = 0; i < 40; i++) { const r = rng(i * 9 + 1); stroke(ctx, [[0, 620 + r() * 800], [1080, 620 + r() * 800]], `rgba(160,190,255,${0.3 * (1 - turn)})`, 6); }
    slab(ctx, x - 430, 690, 860, 700, 'rgba(9,16,38,0.92)', 28);
    write(ctx, 'DUGOUT', x, 830, 70, '#8FA6D8');
    write(ctx, 'गौतम गंभीर', x, 1060, 130);
    write(ctx, 'Head Coach · India', x, 1210, 52, GOLD);
    for (const [cx, cy, dx, dy] of [[90, 640, 1, 1], [990, 640, -1, 1], [90, 1440, 1, -1], [990, 1440, -1, -1]]) stroke(ctx, [[cx + dx * 100, cy], [cx, cy], [cx, cy + dy * 100]], PAPER, 14);
    if (wave(t, 7) > -0.2) blob(ctx, 160, 710, 20, 20, RED);
    write(ctx, 'REC', 260, 712, 46, RED);
  },
  date1(ctx, t, s) {
    card(ctx, 720, 560, GOLD, s, 0, () => {
      write(ctx, '10', 0, -100, 300, GOLD);
      write(ctx, 'दिसंबर 2026', 0, 80, 80);
      write(ctx, 'विशाखापट्टनम', 0, 200, 72, '#8FB8FF');
    });
  },
  practice(ctx, t, s) {
    for (let x = 60; x <= 1020; x += 80) stroke(ctx, [[x, 620], [x, 1440]], 'rgba(160,190,255,0.16)', 4);
    for (let y = 620; y <= 1440; y += 80) stroke(ctx, [[60, y], [1020, y]], 'rgba(160,190,255,0.16)', 4);
    write(ctx, 'PRACTICE SESSION', 540, 700, 66, GOLD, pop(s, 0));
    namePlate(ctx, lerp(-200, 290, ramp(s, 0.2, 1.1)), 1010, 'VK', 'विराट कोहली', BLUE, 1);
    namePlate(ctx, lerp(1280, 790, ramp(s, 0.2, 1.1)), 1010, 'GG', 'गौतम गंभीर', RED, 1);
  },
  apart(ctx, t, s, p) {
    handshake(ctx, s, ramp(p, 0.52, 0.95));
  },
  social(ctx, t, s) {
    slab(ctx, 290, 660, 500, 800, '#0A1028', 56);
    for (let i = 0; i < 4; i++) {
      const y = 720 + ((i * 190 - t * 420) % 760 + 760) % 760;
      if (y < 1290) { slab(ctx, 320, y, 440, 150, '#1A2650', 24); blob(ctx, 370, y + 46, 26, 26, i % 2 ? BLUE : RED); for (let j = 0; j < 3; j++) slab(ctx, 410, y + 30 + j * 34, 310 - j * 70, 16, '#3B4C82', 8); }
    }
    ['?', '!', '?', '!', '?', '!'].forEach((mark, i) => {
      const k = pop(s, 0.12 * i);
      if (!k) return;
      const x = i % 2 ? 910 : 170, y = 780 + Math.floor(i / 2) * 250 + wave(t, 3, i) * 14;
      blob(ctx, x, y, 85 * k, 85 * k, i % 3 ? GOLD : RED);
      write(ctx, mark, x, y, 110, '#FFFFFF', k);
    });
  },
  match(ctx, t, s) {
    write(ctx, '13 दिसंबर · 1st ODI', 540, 730, 70, '#8FB8FF', pop(s, 0));
    card(ctx, 830, 230, BLUE, s, 0.2, () => write(ctx, 'INDIA', 0, 0, 150));
    write(ctx, 'VS', 540, 1140, 120, GOLD, pop(s, 0.55));
    card(ctx, 1220, 230, GOLD, s, 0.85, () => write(ctx, 'SRI LANKA', 0, 0, 130));
  },
  fifty(ctx, t, s, p) {
    counter(ctx, t, s - 0.4, 0, 50, 'विराट कोहली · FIFTY');
    bat(ctx, 940, 1350, 0.55, 0.5);
  },
  quote(ctx, t, s) {
    bat(ctx, 540, 1060, 1.2, lerp(1.3, 0.06, ramp(s, 0, 0.5)));
    card(ctx, 760, 190, GOLD, s, 0.55, () => write(ctx, 'MY BAT DOES', 0, 0, 110, GOLD));
    card(ctx, 1190, 190, GOLD, s, 0.85, () => write(ctx, 'THE TALKING', 0, 0, 110));
    write(ctx, 'इशारे का मतलब, रिपोर्ट्स के अनुसार', 540, 1450, 40, '#8FA6D8');
  },
  tension(ctx, t, s) {
    const beat = Math.pow(Math.abs(wave(t, 4.3)), 6);
    glow(ctx, 540, 1040, 600, '255,60,70', 0.2 + beat * 0.3);
    write(ctx, '?', 540, 1040, 520, PAPER, 1 + beat * 0.12);
  },
  century(ctx, t, s) {
    counter(ctx, t, s, 50, 100, 'विराट कोहली · CENTURY');
    bat(ctx, 160, 1350, 0.55, -0.5);
    for (let i = 0; i < 90; i++) {
      const r = rng(i * 41 + 7), k = clamp(s - 1.0) , a = r() * Math.PI * 2, d = k * (200 + r() * 700);
      if (k > 0) blob(ctx, 540 + Math.cos(a) * d, 1030 + Math.sin(a) * d + k * k * 500, 12, 7, [GOLD, BLUE, RED, PAPER][i % 4], a + t * 4);
    }
  },
  view1(ctx, t, s) {
    card(ctx, 760, 520, RED, s, 0, () => {
      write(ctx, 'राय 1', 0, -150, 66, '#8FA6D8');
      write(ctx, 'विराट का', 0, 0, 140);
      write(ctx, 'जवाब?', 0, 160, 150, RED);
    });
  },
  view2(ctx, t, s) {
    card(ctx, 760, 520, BLUE, s, 0, () => {
      write(ctx, 'राय 2', 0, -150, 66, '#8FA6D8');
      write(ctx, 'पुराना Signature', 0, 10, 100);
      write(ctx, 'Celebration', 0, 160, 120, '#8FB8FF');
    });
  },
  split(ctx, t, s) {
    const k = ramp(s, 0, 0.45);
    path(ctx, [[-600 + k * 600, 620], [600 - (1 - k) * 600, 620], [480 - (1 - k) * 600, 1460], [-600 + k * 600, 1460]], '#123B8F');
    path(ctx, [[600 + (1 - k) * 600, 620], [1680 - k * 600, 620], [1680 - k * 600, 1460], [480 + (1 - k) * 600, 1460]], '#7A1F35');
    write(ctx, 'VK', 270 - (1 - k) * 500, 990, 260);
    write(ctx, 'विराट कोहली', 270 - (1 - k) * 500, 1220, 58);
    write(ctx, 'GG', 810 + (1 - k) * 500, 990, 260);
    write(ctx, 'गौतम गंभीर', 810 + (1 - k) * 500, 1220, 58);
    stroke(ctx, [[600, 620], [480, 1460]], GOLD, 14);
  },
  final(ctx, t, s) {
    ART.split(ctx, t, 9);
    slab(ctx, 0, 620, 1080, 840, 'rgba(3,6,18,0.68)', 0);
    write(ctx, 'क्रिकेट में बल्ला बोलता है…', 540, 850, 90, PAPER, pop(s, 0));
    write(ctx, 'लेकिन Social Media', 540, 1080, 90, PAPER, pop(s, 1.3));
    write(ctx, 'कहानी बना देता है!', 540, 1230, 100, GOLD, pop(s, 1.7));
  },
  ask(ctx, t, s) {
    write(ctx, 'आपको क्या लगता है?', 540, 850, 100, GOLD, pop(s, 0));
    card(ctx, 990, 170, RED, s, 0.2, () => write(ctx, 'A · विराट का जवाब', 0, 0, 72));
    card(ctx, 1200, 170, BLUE, s, 0.4, () => write(ctx, 'B · बस celebration', 0, 0, 72));
    write(ctx, 'Comment में A या B ↓', 540, 1450, 54, '#8FA6D8', pop(s, 0.7));
  },
};

SCENE.draw = function (ctx, t) {
  let i = 0;
  while (i + 1 < SCENE.lines.length && t >= SCENE.lines[i + 1].start) i++;
  const line = SCENE.lines[i], s = t - line.start, p = clamp(s / (line.end - line.start));
  const hit = (line.sfx || []).includes('boom') ? Math.exp(-s * 7) : 0;
  const z = 1 + 0.05 * p + 0.09 * hit;
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  ctx.translate(W / 2 + wave(t, 63) * 22 * hit, 1040 + wave(t, 71) * 22 * hit);
  ctx.scale(z, z);
  ctx.translate(-W / 2, -1040);
  stadium(ctx, t);
  ART[line.art](ctx, t, s, p);
  ctx.restore();
  if (SCENE.labels && line.clip) {
    slab(ctx, 190, 1590, 700, 70, 'rgba(0,0,0,0.75)', 16);
    write(ctx, `GRAPHIC · यहाँ असली clip: ${line.clip}`, 540, 1626, 34, GOLD);
  }
  if (i && s < 0.12) { ctx.fillStyle = `rgba(230,240,255,${0.5 * (1 - s / 0.12)})`; ctx.fillRect(0, 0, W, H); }
  finish(ctx, t);
  captions(ctx, t, SCENE.lines);
  write(ctx, 'चितकथा', 540, 1780, 40, '#C9D6F5');
};
