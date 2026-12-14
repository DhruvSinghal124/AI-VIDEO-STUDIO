// "Chautha kaun?" — horror short from the channel owner's script. Cinematic silhouettes.
'use strict';
const L = (text, shots, extra = {}) => ({ text, dur: 2.5, shots, ...extra });
const PSI = { voice: 'hm_psi' }, CALL = { voice: 'hm_psi', fx: 'phone' };
const SCENE = {
  mood: 'horror',
  lines: [
    L('हम तीन दोस्त रात को श्मशान से लौट रहे थे…', ['walk'], { hook: ['रात को हमारे साथ', 'चौथा कौन था?'], sfx: ['walk'] }),
    L('लेकिन सुबह पता चला कि रात को हमारे साथ चौथा दोस्त भी था।', ['prints'], { sfx: ['riser'] }),
    L('रात के करीब एक बजे,', ['clock'], { sfx: ['heart'] }),
    L('हम तीनों गाँव के श्मशान के पास से गुज़र रहे थे।', ['gate'], { sfx: ['walk'] }),
    L('अचानक हमें किसी औरत के रोने की आवाज़ सुनाई दी।', ['freeze', 'eye'], { sfx: ['cry'] }),
    L('श्मशान में एक चिता जल रही थी…', ['pyreFar'], { sfx: ['fire', 'cry'] }),
    L('लेकिन उसके पास कोई नहीं था।', ['pyreNear'], { sfx: ['fire'] }),
    L('तभी मेरे दोस्त ने कहा,', ['friend'], { sfx: ['fire', 'heart'] }),
    L('भाई, वहाँ कोई खड़ा है!', ['ghostFar'], { ...PSI, sfx: ['stinger'] }),
    L('दूर एक आदमी सफ़ेद कपड़ों में खड़ा था।', ['ghostMid'], { sfx: ['heart'] }),
    L('हमने आवाज़ लगाई, कौन है?', ['torch'], { sfx: [] }),
    L('उसने कोई जवाब नहीं दिया।', ['ghostStare'], { sfx: ['heart'] }),
    L('बस धीरे-धीरे अपना हाथ उठाकर हमारी तरफ़ इशारा करने लगा।', ['ghostArm', 'ghostHand'], { sfx: ['riser'] }),
    L('हम वहाँ से भागने लगे।', ['run'], { sfx: ['stinger', 'run'] }),
    L('लेकिन कुछ दूर जाने के बाद मेरे दोस्त ने पूछा,', ['stop'], { sfx: ['heart'] }),
    L('भाई, हम तीन ही तो आए थे ना?', ['three'], { ...PSI, sfx: ['heart'] }),
    L('मैंने कहा, हाँ, क्यों?', ['eye'], { sfx: ['heart'] }),
    L('वो काँपते हुए बोला,', ['friend'], { sfx: ['riser'] }),
    L('तो पीछे हमारे साथ चार परछाइयाँ क्यों चल रही हैं?', ['shadows'], { ...PSI, sfx: ['heart'] }),
    L('हमने पीछे मुड़कर देखा।', ['road'], { sfx: ['stinger'] }),
    L('हम तीनों सड़क पर खड़े थे…', ['top3'], { sfx: ['heart'] }),
    L('लेकिन हमारे पीछे चार परछाइयाँ थीं।', ['top4'], { sfx: ['riser'] }),
    L('मैंने घबराकर अपने दोस्त का हाथ पकड़ा और कहा,', ['grab'], { sfx: ['heart'] }),
    L('भाग! यहाँ कोई चौथा भी है!', ['run'], { sfx: ['stinger', 'run'] }),
    L('तभी मेरे फ़ोन पर कॉल आया।', ['phone'], { sfx: ['ring'] }),
    L('स्क्रीन पर नाम देखकर मेरे होश उड़ गए।', ['caller'], { sfx: ['ring', 'heart'] }),
    L('कॉल मेरे उसी दोस्त के नंबर से था… जो मेरे बगल में खड़ा था।', ['caller', 'beside'], { sfx: ['heart'] }),
    L('मैंने फ़ोन उठाया।', ['accept'], { sfx: [] }),
    L('भाई… मेरी बात सुन।', ['wave'], { ...CALL, sfx: ['heart'] }),
    L('तुम दोनों अभी श्मशान में किसके साथ खड़े हो?', ['wave2'], { ...CALL, sfx: ['riser'] }),
    L('मैंने धीरे-धीरे अपने बगल में खड़े दोस्त की तरफ़ देखा…', ['turn'], { sfx: ['heart'], pause: 0.9 }),
    L('उसका चेहरा गायब था।', ['faceless'], { sfx: ['stinger'], pause: 0.5 }),
    L('', ['end'], { dur: 3.0, sfx: ['silence'] }),
  ],
};

const TAU = Math.PI * 2;
const lin = (ctx, y0, y1, stops) => {
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  stops.forEach(([at, color]) => g.addColorStop(at, color));
  return g;
};
const path = (ctx, cmds, fill) => {
  ctx.beginPath();
  for (const c of cmds) {
    if (c[0] === 'M') ctx.moveTo(c[1], c[2]);
    else if (c[0] === 'L') ctx.lineTo(c[1], c[2]);
    else if (c[0] === 'Q') ctx.quadraticCurveTo(c[1], c[2], c[3], c[4]);
    else ctx.bezierCurveTo(c[1], c[2], c[3], c[4], c[5], c[6]);
  }
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
};
const limb = (ctx, pts, widths, color) => {
  for (let i = 0; i + 1 < pts.length; i++) stroke(ctx, [pts[i], pts[i + 1]], color, widths[i]);
};

function fog(ctx, t, y, alpha, speed, seed, color = '150,175,200') {
  const r = rng(seed);
  for (let i = 0; i < 9; i++) {
    const x = ((r() * 1700 + t * speed * (0.5 + r())) % 1700) - 300, rad = 190 + r() * 230;
    ctx.save();
    ctx.translate(x, y + (r() - 0.5) * 130);
    ctx.scale(1.8, 0.55);
    glow(ctx, 0, 0, rad, color, alpha * (0.5 + r() * 0.5));
    ctx.restore();
  }
}
function tree(ctx, x, y, len, angle, depth, seed, t) {
  const r = rng(seed);
  const a = angle + wave(t, 0.7, seed) * 0.008 * (6 - depth);
  const ex = x + Math.cos(a) * len, ey = y + Math.sin(a) * len;
  stroke(ctx, [[x, y], [(x + ex) / 2 + (r() - 0.5) * len * 0.3, (y + ey) / 2], [ex, ey]], '#05070C', depth * depth * 1.5 + 2);
  if (depth > 1) for (const side of [-1, 1]) tree(ctx, ex, ey, len * (0.68 + r() * 0.14), a + side * (0.35 + r() * 0.4), depth - 1, Math.floor(r() * 99999) + 1, t);
}
function sky(ctx, t, { moonX = 800, moonY = 640, warm = false } = {}) {
  ctx.fillStyle = lin(ctx, 0, 1500, warm
    ? [[0, '#05050B'], [0.6, '#1D1522'], [1, '#4A241C']]
    : [[0, '#02040A'], [0.55, '#0C1A2E'], [1, '#2C4558']]);
  ctx.fillRect(-600, -600, 2300, 3200);
  const r = rng(5);
  for (let i = 0; i < 90; i++) {
    ctx.globalAlpha = 0.25 + 0.5 * Math.abs(wave(t, 0.8, i));
    blob(ctx, r() * 1300 - 100, r() * 900, 2, 2, '#DCE8FF');
  }
  ctx.globalAlpha = 1;
  glow(ctx, moonX, moonY, 420, '170,200,235', 0.34);
  blob(ctx, moonX, moonY, 92, 92, '#E8EEF6');
  for (const [dx, dy, s] of [[-30, -20, 24], [28, 16, 18], [-8, 40, 13], [36, -36, 10]]) blob(ctx, moonX + dx, moonY + dy, s, s, 'rgba(120,135,160,0.45)');
  fog(ctx, t, moonY + 40, 0.2, 14, 31, '30,42,66');
}
function land(ctx, t, horizon = 1220) {
  const r = rng(9), far = [['M', -600, 2600], ['L', -600, horizon]];
  for (let x = -600; x <= 1700; x += 90) far.push(['L', x, horizon - 20 - r() * 90]);
  far.push(['L', 1700, 2600]);
  path(ctx, far, '#0A131F');
  for (const x of [120, 190, 930]) { glow(ctx, x, horizon - 40, 40, '255,170,80', 0.7); blob(ctx, x, horizon - 40, 4, 5, '#FFC47A'); }
  ctx.fillStyle = lin(ctx, horizon, 2000, [[0, '#101A24'], [1, '#020305']]);
  ctx.fillRect(-600, horizon, 2300, 1500);
  path(ctx, [['M', 505, horizon], ['L', 575, horizon], ['Q', 700, 1600, 1150, 2200], ['L', -70, 2200], ['Q', 380, 1600, 505, horizon]], '#1B2530');
  const s = rng(21);
  for (let i = 0; i < 140; i++) {
    const y = horizon + 40 + Math.pow(s(), 1.4) * 760, k = (y - horizon) / 500;
    blob(ctx, 540 + (s() - 0.5) * 900 * k, y, 7 * k + 2, 3 * k + 1, 'rgba(120,140,160,0.22)');
  }
}

// A human silhouette, feet at (x, y), height h. Rim light is drawn as an offset copy.
function person(ctx, x, y, h, t, { step = null, lean = 0, rim = '#6F93B4', side = -1, point = 0, face = false, flat = null } = {}) {
  const u = h / 8;
  const draw = color => {
    const s = step === null ? 0 : Math.sin(step), bob = step === null ? wave(t, 1.6, x) * u * 0.03 : Math.abs(Math.cos(step)) * u * 0.16;
    const hip = [0, -u * 3.9 - bob], sh = [lean * u, -u * 6.3 - bob];
    for (const d of [-1, 1]) {
      const sw = s * d;
      const foot = [d * u * 0.55 + sw * u * 0.75, -Math.max(0, Math.cos(step || 0) * d) * u * 0.7];
      const knee = [(hip[0] + foot[0]) / 2 + d * u * 0.12 + sw * u * 0.2, (hip[1] + foot[1]) / 2 - u * 0.05];
      limb(ctx, [[d * u * 0.3, hip[1]], knee, foot], [u * 0.7, u * 0.48], color);
      blob(ctx, foot[0] + d * u * 0.12, foot[1], u * 0.34, u * 0.17, color);
      const shoulder = [sh[0] + d * u * 0.82, sh[1] + u * 0.35];
      let elbow = [shoulder[0] + d * u * 0.28 - sw * u * 0.3, shoulder[1] + u * 1.35];
      let hand = [elbow[0] - sw * u * 0.45, elbow[1] + u * 1.2];
      if (point && d === 1) {
        elbow = [lerp(elbow[0], shoulder[0] + u * 0.2, point), lerp(elbow[1], shoulder[1] + u * 0.35, point)];
        hand = [lerp(hand[0], shoulder[0] - u * 0.5, point), lerp(hand[1], shoulder[1] + u * 0.2, point)];
      }
      limb(ctx, [shoulder, elbow, hand], [u * 0.46, u * 0.34], color);
      blob(ctx, hand[0], hand[1], u * 0.2, u * 0.24, color);
    }
    path(ctx, [['M', sh[0] - u * 1.0, sh[1] + u * 0.2], ['Q', sh[0], sh[1] - u * 0.35, sh[0] + u * 1.0, sh[1] + u * 0.2],
      ['Q', sh[0] + u * 0.62, sh[1] + u * 1.5, hip[0] + u * 0.68, hip[1] + u * 0.2], ['L', hip[0] - u * 0.68, hip[1] + u * 0.2],
      ['Q', sh[0] - u * 0.62, sh[1] + u * 1.5, sh[0] - u * 1.0, sh[1] + u * 0.2]], color);
    stroke(ctx, [[sh[0], sh[1]], [sh[0], sh[1] - u * 0.45]], color, u * 0.42);
    blob(ctx, sh[0], sh[1] - u * 0.98, u * 0.52, u * 0.66, color);
    if (face) for (const d of [-1, 1]) blob(ctx, sh[0] + d * u * 0.19, sh[1] - u * 1.02, u * 0.07, u * 0.04, '#D9E6F2');
  };
  if (!flat) {
    ctx.save();
    ctx.translate(x + side * u * 0.09, y - u * 0.04);
    draw(rim);
    ctx.restore();
  }
  ctx.save();
  ctx.translate(x, y);
  draw(flat || '#030509');
  ctx.restore();
}

// The figure in white: long cloth, no visible face, slightly floating.
function ghost(ctx, x, y, h, t, { arm = 0, tilt = 0 } = {}) {
  const u = h / 8, float = wave(t, 1.3) * u * 0.08;
  ctx.save();
  ctx.translate(x, y + float);
  ctx.scale(u, u);
  glow(ctx, 0, -4, 5.5, '190,215,235', 0.28);
  const hem = i => Math.sin(t * 2.2 + i * 1.7) * 0.16;
  path(ctx, [['M', -0.75, -6.3], ['Q', 0, -6.8, 0.75, -6.3], ['C', 1.05, -4.6, 1.0, -2.2, 1.45, -0.1 + hem(1)],
    ['L', 0.75, -0.5 + hem(2)], ['L', 0.3, 0.1 + hem(3)], ['L', -0.35, -0.45 + hem(4)], ['L', -0.8, 0.05 + hem(5)],
    ['L', -1.45, -0.15 + hem(6)], ['C', -1.0, -2.4, -1.05, -4.6, -0.75, -6.3]], lin(ctx, -6.5, 0, [[0, '#C9D6E0'], [0.6, '#8FA2B4'], [1, 'rgba(90,110,130,0.15)']]));
  for (const [a, b] of [[-0.45, -0.75], [0.1, 0.2], [0.5, 0.9]]) stroke(ctx, [[a, -5.2], [b, -0.7]], 'rgba(40,55,75,0.35)', 0.09);
  limb(ctx, [[-0.7, -6], [-1.05, -4.6], [-1.1, -3.2]], [0.46, 0.3], '#98ABBB');
  const elbow = [lerp(1.05, 0.75, arm), lerp(-4.6, -5.3, arm)], hand = [lerp(1.1, 0.15, arm), lerp(-3.2, -5.45, arm)];
  limb(ctx, [[0.7, -6], elbow, hand], [0.46, 0.32], '#B4C4D2');
  blob(ctx, -1.1, -3.05, 0.14, 0.24, '#6D7B86');
  ctx.translate(0, -6.75);
  ctx.rotate(tilt);
  path(ctx, [['M', -0.68, 0.55], ['C', -0.9, -0.55, -0.45, -0.95, 0, -0.95], ['C', 0.45, -0.95, 0.9, -0.55, 0.68, 0.55], ['Q', 0, 0.9, -0.68, 0.55]], '#D3DEE7');
  blob(ctx, 0, 0.02, 0.4, 0.56, '#06080D');
  ctx.restore();
  if (arm > 0.05) pointingHand(ctx, x + hand[0] * u, y + float + hand[1] * u, u * 0.36 * arm);
}
// A bony hand with the index finger pointing down towards the viewer.
function pointingHand(ctx, x, y, s) {
  if (s < 2) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s / 100, s / 100);
  ctx.rotate(2.25);
  const skin = '#AEBDC7', dark = '#64737E';
  stroke(ctx, [[-230, 0], [-60, 0]], dark, 92);
  blob(ctx, -20, 4, 82, 62, skin);
  stroke(ctx, [[0, -26], [100, -34], [190, -30]], dark, 44);
  stroke(ctx, [[0, -30], [100, -38], [190, -34]], skin, 34);
  blob(ctx, 196, -34, 13, 11, '#3E4A53');
  for (const [dy, len] of [[6, 56], [34, 44], [58, 30]]) {
    stroke(ctx, [[10, dy], [len + 14, dy + 8], [len - 18, dy + 22]], dark, 30);
    stroke(ctx, [[10, dy - 4], [len + 14, dy + 4], [len - 18, dy + 18]], skin, 22);
  }
  stroke(ctx, [[-40, -40], [20, -70], [66, -66]], skin, 28);
  ctx.restore();
}

function pyre(ctx, t, x, y, s) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  const flick = 0.85 + 0.15 * wave(t, 13) * wave(t, 7);
  glow(ctx, 0, -120, 620, '255,120,30', 0.42 * flick);
  ctx.save();
  ctx.scale(1, 0.25);
  glow(ctx, 0, 180, 520, '255,130,40', 0.5 * flick);
  ctx.restore();
  for (let i = 0; i < 26; i++) {
    const k = (t * 0.22 + i / 26) % 1;
    glow(ctx, Math.sin(i * 7 + t) * 90 * k + k * 120, -220 - k * 700, 50 + k * 130, '70,70,80', 0.22 * (1 - k));
  }
  const log = (a, b, w) => { stroke(ctx, [a, b], '#140B08', w); stroke(ctx, [[a[0], a[1] - w * 0.3], [b[0], b[1] - w * 0.3]], 'rgba(255,120,40,0.55)', 5); };
  for (let row = 0; row < 4; row++) log([-230 + row * 26, -row * 44], [230 - row * 26, -row * 44 + (row % 2 ? 10 : -10)], 46);
  for (const d of [-1, 1]) log([d * 190, 20], [d * 50, -270], 30);
  ctx.globalCompositeOperation = 'lighter';
  for (const [color, scale] of [['rgba(190,40,8,0.6)', 1], ['rgba(255,120,20,0.6)', 0.68], ['rgba(255,220,120,0.55)', 0.38]]) {
    for (let i = 0; i < 11; i++) {
      const fx = (i - 5) * 36, wob = wave(t, 8 + i % 4, i * 2.3);
      const fh = (330 - Math.abs(i - 5) * 36 + wob * 70) * scale;
      path(ctx, [['M', fx - 48 * scale, -40], ['C', fx - 56 * scale, -40 - fh * 0.45, fx + wob * 34, -40 - fh * 0.6, fx + wave(t, 6, i) * 44, -40 - fh],
        ['C', fx + 8, -40 - fh * 0.55, fx + 58 * scale, -40 - fh * 0.4, fx + 48 * scale, -40]], color);
    }
  }
  for (let i = 0; i < 55; i++) {
    const r = rng(i * 53 + 11), k = (t * (0.25 + r() * 0.4) + r()) % 1;
    blob(ctx, (r() - 0.5) * 380 + Math.sin(k * 9 + i) * 40, -90 - k * 800, 4 * (1 - k) + 1, 4 * (1 - k) + 1, `rgba(255,${150 + Math.floor(r() * 90)},60,${1 - k})`);
  }
  ctx.restore();
}

function outdoors(ctx, t, opts) {
  sky(ctx, t, opts);
  land(ctx, t);
  tree(ctx, 40, 1420, 250, -1.45, 5, 77, t);
  tree(ctx, 1060, 1330, 190, -1.75, 5, 191, t);
}
// Extreme close-up of a frightened eye with the fire reflected in it.
function eye(ctx, t, p) {
  ctx.fillStyle = '#0B0708';
  ctx.fillRect(-600, -600, 2300, 3200);
  glow(ctx, 540, 960, 900, '150,85,60', 0.75);
  glow(ctx, 1050, 700, 700, '70,110,160', 0.35);
  const open = lerp(0.72, 1.12, ramp(p, 0.05, 0.35)) * ((t % 3.1) < 0.09 ? 0.15 : 1);
  const lid = [['M', 90, 960], ['C', 260, 960 - 270 * open, 760, 960 - 300 * open, 990, 945], ['C', 780, 960 + 210 * open, 330, 960 + 230 * open, 90, 960]];
  path(ctx, lid, '#B9A8A2');
  ctx.save();
  ctx.clip();
  const ix = 540 + wave(t, 19) * 4 + (p > 0.6 ? 26 : 0), iy = 950;
  blob(ctx, ix, iy, 178, 178, '#24140D');
  for (let i = 0; i < 90; i++) {
    const a = i / 90 * TAU;
    stroke(ctx, [[ix + Math.cos(a) * 70, iy + Math.sin(a) * 70], [ix + Math.cos(a + 0.03) * 165, iy + Math.sin(a + 0.03) * 165]], i % 3 ? 'rgba(150,92,45,0.45)' : 'rgba(215,150,70,0.4)', 4);
  }
  const pupil = lerp(96, 44, ramp(p, 0.1, 0.45));
  blob(ctx, ix, iy, pupil, pupil, '#040202');
  glow(ctx, ix - 55, iy - 30, 70, '255,150,50', 0.95);
  path(ctx, [['M', ix - 62, iy - 6], ['Q', ix - 66, iy - 46, ix - 50, iy - 74 - wave(t, 12) * 8], ['Q', ix - 36, iy - 40, ix - 44, iy - 6]], '#FFC36A');
  blob(ctx, ix + 66, iy - 58, 20, 15, '#F4F8FF');
  ctx.fillStyle = lin(ctx, 700, 1000, [[0, 'rgba(0,0,0,0.75)'], [1, 'rgba(0,0,0,0)']]);
  ctx.fillRect(0, 600, 1080, 500);
  ctx.restore();
  stroke(ctx, [[90, 960], [280, 960 - 195 * open], [540, 960 - 215 * open], [800, 960 - 175 * open], [990, 945]], '#1A0E0C', 24);
  for (let i = 0; i < 24; i++) {
    const k = (i + 0.5) / 24, x = 130 + k * 820, y = 955 - Math.sin(k * Math.PI) * 215 * open;
    stroke(ctx, [[x, y], [x + (k - 0.5) * 70, y - 42 - (i % 3) * 10]], '#140A09', 6);
  }
  stroke(ctx, [[120, 690], [380, 560], [720, 560], [950, 650]], 'rgba(25,14,10,0.9)', 44);
}

function phone(ctx, t, p, stage) {
  ctx.fillStyle = '#030406';
  ctx.fillRect(-600, -600, 2300, 3200);
  const buzz = stage === 'ring' ? wave(t, 90) * 7 * ((t % 1.1) < 0.7 ? 1 : 0) : wave(t, 2.3) * 5;
  glow(ctx, 540, 1150, 900, '90,150,220', 0.35);
  ctx.save();
  ctx.translate(540 + buzz, 1180);
  ctx.rotate(-0.04 + buzz * 0.002);
  blob(ctx, 310, 270, 120, 330, '#241712', 0.35);
  ctx.beginPath();
  ctx.roundRect(-290, -620, 580, 1180, 80);
  ctx.fillStyle = '#0A0B0F';
  ctx.fill();
  ctx.lineWidth = 8;
  ctx.strokeStyle = '#3A4150';
  ctx.stroke();
  ctx.beginPath();
  ctx.roundRect(-266, -596, 532, 1132, 60);
  ctx.fillStyle = lin(ctx, -596, 536, [[0, '#16324A'], [1, '#05080E']]);
  ctx.fill();
  ctx.beginPath();
  ctx.roundRect(-90, -578, 180, 42, 21);
  ctx.fillStyle = '#000';
  ctx.fill();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#AFC4D8';
  ctx.font = '40px Story';
  ctx.fillText('1:07', 0, -470);
  ctx.fillText(stage === 'talk' ? 'कॉल जारी है…' : 'इनकमिंग कॉल', 0, -380);
  blob(ctx, 0, -170, 130, 130, '#2B4A66');
  blob(ctx, 0, -205, 48, 52, '#9FB6CC');
  blob(ctx, 0, -100, 85, 55, '#9FB6CC');
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '104px Story';
  ctx.fillText('रवि', 0, 50);
  ctx.fillStyle = '#8FA6BC';
  ctx.font = '36px Story';
  ctx.fillText('जो अभी आपके बगल में है', 0, 140);
  if (stage === 'talk') {
    for (let i = -12; i <= 12; i++) {
      const hh = 16 + Math.abs(wave(t, 11, i * 1.9) * wave(t, 6, i)) * 120 * (1 - Math.abs(i) / 16);
      stroke(ctx, [[i * 17, 300 - hh], [i * 17, 300 + hh]], '#7FE0FF', 9);
    }
    blob(ctx, 0, 450, 66, 66, '#C8362F');
  } else {
    const press = stage === 'accept' ? ramp(p, 0.15, 0.7) : 0;
    blob(ctx, -150, 390, 70, 70, '#C8362F');
    blob(ctx, 150, 390, 70 + press * 46 + wave(t, 8) * 5, 70 + press * 46 + wave(t, 8) * 5, '#2FB45A');
    for (const [x, rot] of [[-150, 2.36], [150, 0]]) { ctx.save(); ctx.translate(x, 390); ctx.rotate(rot); stroke(ctx, [[-28, -26], [-22, 0], [0, 22], [26, 28]], '#FFF', 18); ctx.restore(); }
    if (press) blob(ctx, lerp(330, 165, press), lerp(720, 420, press), 66, 88, '#6A4A3A', -0.6);
  }
  ctx.restore();
}

// Human-shaped shadows: the same figure, flipped and stretched along the ground.
function shadows(ctx, xs, alphas, t) {
  xs.forEach((x, i) => {
    if (alphas[i] <= 0) return;
    ctx.save();
    ctx.globalAlpha = 0.9 * alphas[i];
    ctx.translate(x, 940);
    ctx.scale(1, -1.12);
    person(ctx, wave(t, 2.5, i) * 4, 0, 760, t, { flat: '#010205' });
    ctx.restore();
    if (i === 3) for (const d of [-1, 1]) {
      glow(ctx, x + d * 19, 1650, 34, '255,40,30', alphas[i]);
      blob(ctx, x + d * 19, 1650, 9, 5, `rgba(255,90,60,${alphas[i]})`);
    }
  });
}
function moonGround(ctx, t) {
  ctx.fillStyle = lin(ctx, 0, 1920, [[0, '#2C3E52'], [0.5, '#4A637A'], [1, '#16222F']]);
  ctx.fillRect(-600, -600, 2300, 3200);
  const r = rng(61);
  for (let i = 0; i < 600; i++) blob(ctx, r() * 1300 - 100, r() * 2000, 2 + r() * 9, 1 + r() * 4, r() > 0.5 ? 'rgba(10,18,28,0.35)' : 'rgba(190,210,225,0.16)');
}
function headBack(ctx, x, y, s, turn = 0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  path(ctx, [['M', -470, 900], ['C', -430, 340, -230, 260, -90, 215], ['L', 90, 215], ['C', 230, 260, 430, 340, 470, 900]], '#04060A');
  stroke(ctx, [[0, 60], [0, 240]], '#04060A', 150);
  blob(ctx, 0, -40, 188 - turn * 18, 232, '#05070B');
  ctx.restore();
}

const SHOTS = {
  walk(ctx, t, p) {
    outdoors(ctx, t);
    const z = 1 - p * 0.16;
    [[330, 0], [540, 2], [750, 4]].forEach(([x, ph], i) => person(ctx, 540 + (x - 540) * z, 1700 - p * 170 + (i === 1 ? -20 : 0), 720 * z, t, { step: t * 5.4 + ph, side: 1 }));
    fog(ctx, t, 1650, 0.3, 40, 7);
  },
  prints(ctx, t, p) {
    ctx.fillStyle = lin(ctx, 0, 1920, [[0, '#7A6A5A'], [0.5, '#8C7458'], [1, '#3A2C22']]);
    ctx.fillRect(-600, -600, 2300, 3200);
    const r = rng(33);
    for (let i = 0; i < 800; i++) blob(ctx, r() * 1200 - 60, r() * 2000, 2 + r() * 7, 2 + r() * 4, r() > 0.5 ? 'rgba(40,26,16,0.35)' : 'rgba(225,200,165,0.22)');
    [170, 390, 610, 850].forEach((x, i) => {
      const red = i === 3 && p > 0.55;
      for (let k = 0; k < 7; k++) {
        if (ramp(p, k * 0.07, k * 0.07 + 0.08) <= 0) continue;
        const fx = x + (k % 2 ? 36 : -36) + Math.sin(k * 0.8 + i * 2) * 30, fy = 1700 - k * 165 + (i % 3) * 55;
        const color = red ? 'rgba(90,0,0,0.9)' : 'rgba(30,18,10,0.7)';
        blob(ctx, fx, fy, 29, 54, color);
        for (let j = 0; j < 5; j++) blob(ctx, fx - 25 + j * 13, fy - 66 - Math.sin(j / 4 * Math.PI) * 10, 7, 9, color);
      }
      if (red) glow(ctx, x, 1150, 420, '200,20,10', 0.25);
    });
  },
  clock(ctx, t, p) {
    ctx.fillStyle = '#04060A';
    ctx.fillRect(-600, -600, 2300, 3200);
    glow(ctx, 540, 960, 700, '80,130,200', 0.3);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#E8F2FF';
    ctx.font = '320px Story';
    ctx.fillText(p < 0.3 ? '12:59' : '1:00', 540 + (p > 0.3 && p < 0.38 ? wave(t, 80) * 14 : 0), 960);
    ctx.fillStyle = '#7F9AB5';
    ctx.font = '60px Story';
    ctx.fillText('रात', 540, 1190);
  },
  gate(ctx, t, p) {
    outdoors(ctx, t, { moonX: 250 });
    pyre(ctx, t, 830, 1250, 0.22);
    for (const x of [640, 1010]) { path(ctx, [['M', x - 26, 1320], ['L', x - 20, 800], ['L', x + 20, 800], ['L', x + 26, 1320]], '#05070B'); blob(ctx, x, 790, 34, 26, '#05070B'); }
    stroke(ctx, [[640, 830], [825, 740], [1010, 830]], '#05070B', 26);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#8FA3B5';
    ctx.font = '58px Story';
    ctx.fillText('श्मशान', 825, 850);
    [0, 1, 2].forEach(i => person(ctx, -60 + i * 150 + p * 260, 1660 + i * 14, 560, t, { step: t * 5.4 + i * 2, side: 1 }));
    fog(ctx, t, 1500, 0.3, 30, 13);
  },
  freeze(ctx, t) {
    outdoors(ctx, t);
    [250, 540, 830].forEach((x, i) => person(ctx, x, 1720 + (i === 1 ? 40 : 0), 800, t, { face: true, lean: i === 0 ? 0.15 : i === 2 ? -0.15 : 0 }));
    for (let i = 0; i < 3; i++) {
      const k = (t * 0.8 + i / 3) % 1;
      ctx.beginPath();
      ctx.arc(1180, 900, 120 + k * 620, Math.PI * 0.72, Math.PI * 1.28);
      ctx.strokeStyle = `rgba(190,215,255,${0.5 * (1 - k)})`;
      ctx.lineWidth = 8;
      ctx.stroke();
    }
    fog(ctx, t, 1600, 0.28, 24, 3);
  },
  eye,
  pyreFar(ctx, t) {
    outdoors(ctx, t, { warm: true, moonX: 220 });
    pyre(ctx, t, 560, 1420, 0.85);
    fog(ctx, t, 1560, 0.22, 20, 4, '170,130,110');
  },
  pyreNear(ctx, t) {
    sky(ctx, t, { warm: true, moonX: 900, moonY: 420 });
    land(ctx, t, 1400);
    pyre(ctx, t, 540, 1640, 1.55);
  },
  friend(ctx, t, p) {
    outdoors(ctx, t, { warm: true });
    pyre(ctx, t, 1000, 1350, 0.45);
    headBack(ctx, 420, 1240 + wave(t, 2) * 6, 1.05);
    const up = ramp(p, 0.15, 0.6);
    limb(ctx, [[650, 1700], [lerp(720, 800, up), lerp(1750, 1360, up)], [lerp(760, 960, up), lerp(1900, 1100, up)]], [150, 100], '#04060A');
    if (up > 0.6) stroke(ctx, [[960, 1100], [1030, 1045]], '#04060A', 34);
    stroke(ctx, [[598, 1180], [610, 1300]], 'rgba(255,130,50,0.7)', 9);
  },
  ghostFar(ctx, t) {
    outdoors(ctx, t);
    ghost(ctx, 540, 1330, 250, t);
    fog(ctx, t, 1320, 0.35, 34, 17);
  },
  ghostMid(ctx, t) {
    outdoors(ctx, t);
    ghost(ctx, 540, 1500, 640, t);
    fog(ctx, t, 1500, 0.4, 34, 18);
  },
  torch(ctx, t, p) {
    outdoors(ctx, t);
    ghost(ctx, 570, 1360, 330, t);
    const sweep = lerp(-210, 0, ramp(p, 0, 0.5)) + wave(t, 14) * 8;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    path(ctx, [['M', 250, 1520], ['L', 440 + sweep, 900], ['L', 760 + sweep, 1180]], 'rgba(255,238,190,0.16)');
    glow(ctx, 600 + sweep, 1060, 260, '255,235,180', 0.3);
    ctx.restore();
    person(ctx, 190, 1900, 900, t, { side: 1 });
    fog(ctx, t, 1480, 0.3, 22, 19);
  },
  ghostStare(ctx, t, p) {
    outdoors(ctx, t);
    ghost(ctx, 540, 1900, 1150, t, { tilt: 0.34 * ramp(p, 0.45, 0.6) });
    fog(ctx, t, 1700, 0.3, 26, 23);
  },
  ghostArm(ctx, t, p) {
    outdoors(ctx, t);
    ghost(ctx, 540, 1600, 800, t, { arm: ramp(p, 0.05, 0.95), tilt: 0.2 });
    fog(ctx, t, 1580, 0.35, 26, 24);
  },
  ghostHand(ctx, t, p) {
    outdoors(ctx, t);
    ghost(ctx, 540, 2150, 1500, t, { arm: 1, tilt: 0.25 });
    pointingHand(ctx, 570 + wave(t, 31) * 5, 1180, lerp(120, 290, ramp(p, 0, 1)));
  },
  run(ctx, t) {
    outdoors(ctx, t);
    for (let i = 0; i < 40; i++) {
      const r = rng(i * 17 + 2), y = 500 + r() * 1400, x = ((r() * 1600 - t * 2400) % 1600 + 1600) % 1600 - 260;
      stroke(ctx, [[x, y], [x + 90 + r() * 200, y]], 'rgba(160,190,215,0.22)', 4);
    }
    [240, 560, 850].forEach((x, i) => person(ctx, x + wave(t, 7, i) * 30, 1720 + wave(t, 15, i) * 12, 740, t, { step: t * 15 + i * 2, lean: 0.75, side: 1 }));
    fog(ctx, t, 1700, 0.35, -500, 29);
  },
  stop(ctx, t, p) {
    outdoors(ctx, t);
    const bend = 0.55 * (1 - ramp(p, 0.5, 0.9));
    [260, 540, 820].forEach((x, i) => person(ctx, x, 1700, 760, t, { lean: bend + wave(t, 6, i) * 0.05, face: true }));
    for (const x of [260, 540, 820]) glow(ctx, x + 60, 1010 + wave(t, 5, x) * 20, 60 + 30 * Math.abs(wave(t, 4, x)), '210,225,240', 0.22);
    fog(ctx, t, 1620, 0.28, 20, 30);
  },
  three(ctx, t, p) {
    outdoors(ctx, t);
    [260, 540, 820].forEach((x, i) => person(ctx, x, 1720, 820, t, { face: true }));
    ctx.textAlign = 'center';
    ctx.font = '130px Story';
    ctx.fillStyle = '#FFE3A0';
    [260, 540, 820].forEach((x, i) => { if (p > 0.15 + i * 0.22) ctx.fillText(String(i + 1), x, 800); });
  },
  shadows(ctx, t, p) {
    moonGround(ctx, t);
    shadows(ctx, [200, 420, 640, 870], [1, 1, 1, ramp(p, 0.4, 0.75)], t);
    [200, 420, 640].forEach(x => person(ctx, x, 950, 400, t));
  },
  road(ctx, t, p) {
    const whip = 1 - ramp(p, 0, 0.22);
    ctx.save();
    ctx.translate(whip * 900, 0);
    outdoors(ctx, t, { moonX: 540, moonY: 700 });
    ctx.restore();
    if (whip > 0.02) for (let i = 0; i < 60; i++) { const r = rng(i * 7 + 1); stroke(ctx, [[r() * 1200 - 200, r() * 1920], [r() * 1200 + 300, r() * 4 + i * 33]], `rgba(120,150,180,${0.25 * whip})`, 8); }
    if (p > 0.7) for (const d of [-1, 1]) blob(ctx, 540 + d * 11, 1185, 4, 3, `rgba(255,60,40,${ramp(p, 0.7, 0.8)})`);
    fog(ctx, t, 1350, 0.35, 30, 37);
  },
  top3(ctx, t) {
    moonGround(ctx, t);
    shadows(ctx, [250, 540, 830], [1, 1, 1], t);
    [250, 540, 830].forEach(x => person(ctx, x, 950, 420, t));
  },
  top4(ctx, t, p) {
    moonGround(ctx, t);
    shadows(ctx, [170, 410, 650, 900], [1, 1, 1, ramp(p, 0.05, 0.25)], t);
    [170, 410, 650].forEach(x => person(ctx, x, 950, 400, t));
    ctx.textAlign = 'center';
    ctx.font = '130px Story';
    [170, 410, 650, 900].forEach((x, i) => {
      if (p > 0.25 + i * 0.13) { ctx.fillStyle = i === 3 ? '#FF4A38' : '#FFE3A0'; ctx.fillText(String(i + 1), x, 500); }
    });
  },
  grab(ctx, t, p) {
    outdoors(ctx, t);
    ctx.fillStyle = 'rgba(2,4,8,0.55)';
    ctx.fillRect(-600, -600, 2300, 3200);
    const k = ramp(p, 0.05, 0.3), shake = wave(t, 37) * 8 * k;
    const arm = (from, to, color, rim) => { stroke(ctx, [from, to], rim, 210); stroke(ctx, [[from[0], from[1] + 16], [to[0], to[1] + 16]], color, 196); };
    arm([1350, 1500], [lerp(900, 640, k) + shake, 1180], '#04060A', '#3E5670');
    blob(ctx, lerp(860, 570, k) + shake, 1185, 110, 84, '#25333F');
    for (let i = 0; i < 4; i++) stroke(ctx, [[lerp(850, 560, k) - 40 + shake, 1130 + i * 38], [lerp(850, 560, k) - 130 + shake, 1145 + i * 40]], '#22303C', 34);
    arm([-270, 1000], [lerp(100, 430, k) + shake, 1180], '#06090E', '#5B7A98');
    blob(ctx, lerp(150, 495, k) + shake, 1180, 120, 96, '#3A4C5C');
    for (let i = 0; i < 4; i++) stroke(ctx, [[lerp(170, 520, k) + shake, 1105 + i * 44], [lerp(250, 620, k) + shake, 1120 + i * 46]], '#44586A', 38);
  },
  phone(ctx, t, p) { phone(ctx, t, p, 'ring'); },
  caller(ctx, t, p) { phone(ctx, t, p, 'ring'); },
  accept(ctx, t, p) { phone(ctx, t, p, 'accept'); },
  beside(ctx, t, p) {
    outdoors(ctx, t);
    person(ctx, 330, 1900, 1150, t, { face: true, side: 1 });
    person(ctx, 790, 1900, 1120, t, { side: -1 });
    glow(ctx, 330, 1350, 260, '120,180,255', 0.45);
    ctx.save();
    ctx.translate(330, 1350);
    ctx.rotate(-0.12);
    box(ctx, -38, -68, 76, 136, '#9FD0FF', { seed: 3, shadow: 0 });
    ctx.restore();
    if (p > 0.3) { ctx.textAlign = 'center'; ctx.font = '74px Story'; ctx.fillStyle = '#FF5A48'; ctx.fillText('वो तो यहीं है…', 700, 640); }
  },
  wave(ctx, t, p) { phone(ctx, t, p, 'talk'); },
  wave2(ctx, t, p) {
    outdoors(ctx, t);
    person(ctx, 300, 1900, 1100, t, { side: 1, face: true });
    person(ctx, 780, 1900, 1100, t, { side: -1 });
    for (let i = -28; i <= 28; i++) {
      const hh = 8 + Math.abs(wave(t, 11, i * 1.9) * wave(t, 6, i)) * 110 * (1 - Math.abs(i) / 36);
      stroke(ctx, [[540 + i * 18, 640 - hh], [540 + i * 18, 640 + hh]], 'rgba(127,224,255,0.85)', 9);
    }
  },
  turn(ctx, t, p) {
    outdoors(ctx, t, { moonX: 190 });
    const turn = ramp(p, 0.35, 1);
    headBack(ctx, 640 - turn * 70, 1230, 1.35 + p * 0.12, turn);
    stroke(ctx, [[640 - turn * 70 - 250, 1090], [640 - turn * 70 - 262, 1270]], `rgba(130,170,210,${0.35 + turn * 0.5})`, 12);
  },
  faceless(ctx, t, p) {
    ctx.fillStyle = '#020306';
    ctx.fillRect(-600, -600, 2300, 3200);
    glow(ctx, 160, 700, 900, '90,140,190', 0.35);
    const s = 1 + ramp(p, 0, 1) * 0.16;
    ctx.save();
    ctx.translate(540 + wave(t, 47) * 4, 1080);
    ctx.scale(s, s);
    path(ctx, [['M', -520, 1100], ['C', -470, 520, -230, 440, -120, 380], ['L', 120, 380], ['C', 230, 440, 470, 520, 520, 1100]], '#05080D');
    path(ctx, [['M', -150, 250], ['L', 150, 250], ['L', 130, 420], ['L', -130, 420]], '#3F4C57');
    const g = ctx.createRadialGradient(-150, -170, 30, 0, 0, 470);
    g.addColorStop(0, '#B9C7D0');
    g.addColorStop(0.55, '#63727F');
    g.addColorStop(1, '#0B1117');
    blob(ctx, 0, -20, 275, 380, g);
    glow(ctx, -105, -90, 130, '25,35,45', 0.55);
    glow(ctx, 105, -90, 130, '10,16,24', 0.7);
    glow(ctx, 0, 190, 130, '12,18,26', 0.45);
    path(ctx, [['M', -285, -40], ['C', -330, -390, -140, -470, 10, -465], ['C', 190, -465, 340, -350, 285, -20], ['Q', 240, -250, 130, -290], ['Q', 40, -240, -40, -305], ['Q', -110, -235, -185, -275], ['Q', -260, -200, -285, -40]], '#030508');
    ctx.restore();
  },
  end(ctx, t, p) {
    ctx.fillStyle = '#000';
    ctx.fillRect(-600, -600, 2300, 3200);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.globalAlpha = ramp(p, 0.12, 0.3);
    ctx.fillStyle = '#F2F5F8';
    ctx.font = '96px Story';
    ctx.fillText('PART 2 LOADING…', 540, 880);
    ctx.fillStyle = '#3A0D0B';
    ctx.fillRect(240, 990, 600, 14);
    ctx.fillStyle = '#E0382B';
    ctx.fillRect(240, 990, 600 * ramp(p, 0.2, 0.95), 14);
    ctx.font = '48px Story';
    ctx.fillStyle = '#9FB0C0';
    ctx.fillText('Follow करो, वरना वो मिलने आएगा', 540, 1100);
    ctx.fillText('चितकथा', 540, 1300);
    ctx.globalAlpha = 1;
  },
};

const HARD_HITS = new Set(['ghostFar', 'faceless', 'run', 'road', 'ghostHand']);
SCENE.draw = function (ctx, t) {
  let i = 0;
  while (i + 1 < SCENE.lines.length && t >= SCENE.lines[i + 1].start) i++;
  const line = SCENE.lines[i], span = line.end - line.start;
  const u = clamp((t - line.start) / span);
  const n = line.shots.length, k = Math.min(n - 1, Math.floor(u * n));
  const name = line.shots[k], p = clamp(u * n - k), since = t - line.start - k * span / n;
  const hit = HARD_HITS.has(name) ? Math.exp(-since * 5) : 0;
  // Slow push-in with a little handheld drift.
  const z = 1.04 + 0.07 * p + 0.12 * hit;
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  if (name !== 'end') {
    ctx.translate(W / 2 + wave(t, 1.7) * 7 + wave(t, 53) * 32 * hit, H / 2 + wave(t, 2.3, 1) * 6 + wave(t, 67) * 32 * hit);
    ctx.scale(z, z);
    ctx.rotate(wave(t, 0.6) * 0.004);
    ctx.translate(-W / 2, -H / 2);
  }
  SHOTS[name](ctx, t, p);
  ctx.restore();
  if (name !== 'end') {
    // Film look: moving grain, heavy vignette, brief glitch and flash on each cut.
    const g = ctx.createPattern(GRAIN, 'repeat'), f = Math.floor(t * 24);
    g.setTransform(new DOMMatrix().translate((f * 97) % 320, (f * 53) % 320));
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    const v = ctx.createRadialGradient(W / 2, H / 2, 420, W / 2, H / 2, 1150);
    v.addColorStop(0, 'rgba(0,0,0,0)');
    v.addColorStop(1, 'rgba(0,0,0,0.82)');
    ctx.fillStyle = v;
    ctx.fillRect(0, 0, W, H);
    if (i && since < 0.14) {
      for (let s = 0; s < 6; s++) {
        const r = rng(i * 31 + s * 7 + f), y = Math.floor(r() * 1800), hh = Math.floor(20 + r() * 80);
        ctx.drawImage(ctx.canvas, 0, y, W, hh, (r() - 0.5) * 140, y, W, hh);
      }
      ctx.fillStyle = `rgba(180,205,230,${0.22 * (1 - since / 0.14)})`;
      ctx.fillRect(0, 0, W, H);
    }
  }
  if (line.text) captions(ctx, t, SCENE.lines);
};
