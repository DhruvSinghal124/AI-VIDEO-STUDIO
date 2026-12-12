// "Kaise ho?" — an original cut-paper story: one chawl, one night, one question.
'use strict';
const SHOTS_WIDE = [540, 960, 1.0];
const SCENE = {
  lines: [
    { text: 'इन खिड़कियों में कोई एक अकेला है', dur: 3.6, hook: ['इन 5 खिड़कियों में', 'कोई एक अकेला है'], shot: SHOTS_WIDE },
    { text: 'कोई ख़त लिखता है, पर भेजता नहीं', dur: 4.4, shot: [325, 815, 2.05] },
    { text: 'कोई दो कप चाय बनाता है, पीता एक है', dur: 4.6, shot: [755, 815, 2.05] },
    { text: 'कोई पतंग में अपनी उम्मीद बाँधता है', dur: 4.4, shot: [600, 520, 1.6] },
    { text: 'कोई फ़ोन पर माँ से कहता है... सब ठीक है', dur: 4.8, shot: [325, 1150, 2.05] },
    { text: 'और फ़ोन रखकर, देर तक चुप रहता है', dur: 4.4, shot: [325, 1130, 2.55] },
    { text: 'कभी पूछ भी लिया करो... कैसे हो?', dur: 5.0, shot: [540, 1140, 1.5] },
    { text: 'एक सवाल से भी, रात कट जाती है', dur: 5.2, shot: SHOTS_WIDE },
  ],
};

const INK = '#1B1430';
const lineT = (t, i) => t - SCENE.lines[i].start;

// Side-facing silhouette. `dir` is 1 (faces right) or -1; `hand` is relative to the feet of the torso.
function person(ctx, x, y, dir, t, { hand = [62, -40], bow = 0, hair = 'short', seed = 0 } = {}) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(dir, 1);
  const breathe = wave(t, 1.7, seed) * 2.2;
  paper(ctx, [[-52, 20], [-44, -62 - breathe], [-12, -88 - breathe], [22, -82 - breathe], [42, -48], [46, 20]],
    INK, { seed: seed + 3, jitter: 2, shadow: 0 });
  ctx.translate(2 + bow * 16, -112 - breathe + bow * 14);
  ctx.rotate(bow * 0.32 + wave(t, 0.8, seed) * 0.025);
  blob(ctx, 0, 0, 29, 33, INK);
  blob(ctx, 27, 7, 9, 7, INK);                       // nose
  if (hair === 'bun') blob(ctx, -30, -6, 19, 19, INK);
  else if (hair === 'braid') stroke(ctx, [[-22, 2], [-38, 40], [-34, 86]], INK, 17);
  else blob(ctx, -5, -18, 31, 20, INK, -0.2);
  ctx.restore();
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(dir, 1);
  stroke(ctx, [[0, -58], [28, -18 + bow * 6], hand], INK, 18);
  blob(ctx, hand[0], hand[1], 11, 10, INK);
  ctx.restore();
}

function steam(ctx, x, y, t, strength = 1) {
  for (let i = 0; i < 3; i++) {
    const p = (t * 0.42 + i / 3) % 1;
    ctx.globalAlpha = Math.sin(p * Math.PI) * 0.75 * strength;
    stroke(ctx, [[x + wave(t, 2, i * 2) * 6, y - p * 70], [x + wave(t, 2, i * 2 + 1) * 10, y - p * 70 - 20]], '#FFF8EA', 5);
  }
  ctx.globalAlpha = 1;
}
const cup = (ctx, x, y) => {
  box(ctx, x - 13, y - 22, 26, 22, '#7A3B2E', { seed: 4, jitter: 1, shadow: 4 });
  stroke(ctx, [[x + 13, y - 17], [x + 22, y - 12], [x + 13, y - 6]], '#7A3B2E', 5);
};

// One arched window; `inside` is drawn clipped to the opening, in local coordinates.
function windowAt(ctx, cx, cy, lit, t, seed, inside, shutter) {
  const w = 290, h = 260;
  const arch = () => {
    ctx.beginPath();
    ctx.moveTo(-w / 2, h / 2);
    ctx.lineTo(-w / 2, -h / 2 + 70);
    ctx.quadraticCurveTo(-w / 2, -h / 2, 0, -h / 2 - 22);
    ctx.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + 70);
    ctx.lineTo(w / 2, h / 2);
    ctx.closePath();
  };
  ctx.save();
  ctx.translate(cx, cy);
  if (lit > 0) glow(ctx, 0, 0, 300, '255,180,80', 0.34 * lit);
  ctx.save();
  ctx.scale(1.09, 1.08);
  arch();
  ctx.fillStyle = '#E9D3A8';
  ctx.shadowColor = 'rgba(8,6,24,0.5)';
  ctx.shadowBlur = 16;
  ctx.shadowOffsetY = 9;
  ctx.fill();
  ctx.restore();
  ctx.save();
  arch();
  ctx.clip();
  ctx.fillStyle = '#2B2850';
  ctx.fillRect(-w, -h, w * 2, h * 2);
  const flicker = lit * (0.96 + 0.04 * wave(t, 9, seed));
  ctx.globalAlpha = flicker;
  const warm = ctx.createRadialGradient(0, 0, 20, 0, 0, 230);
  warm.addColorStop(0, '#FFE29A');
  warm.addColorStop(1, '#E58A3C');
  ctx.fillStyle = warm;
  ctx.fillRect(-w, -h, w * 2, h * 2);
  ctx.globalAlpha = 1;
  inside();
  ctx.restore();
  for (const side of [-1, 1]) {                       // shutters
    box(ctx, side * (w / 2 + 8) - 22, -h / 2 + 50, 44, h - 50, shutter, { seed: seed + side + 5, shadow: 10 });
    for (let y = -40; y < 110; y += 34) stroke(ctx, [[side * (w / 2 + 8) - 13, y], [side * (w / 2 + 8) + 13, y]], 'rgba(0,0,0,0.25)', 5);
  }
  box(ctx, -w / 2 - 34, h / 2 - 4, w + 68, 30, '#C9A46E', { seed: seed + 9, shadow: 12 });
  ctx.restore();
}

function sky(ctx, t, cam) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  const dawn = ramp(t, SCENE.lines[7].start, SCENE.lines[7].start + 4);
  g.addColorStop(0, '#171A45');
  g.addColorStop(0.55, dawn > 0.5 ? '#6B4B82' : '#46366E');
  g.addColorStop(1, `rgb(${lerp(122, 214, dawn)},${lerp(74, 116, dawn)},${lerp(116, 112, dawn)})`);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  withCamera(ctx, cam, 0.15, () => {
    const r = rng(5);
    for (let i = 0; i < 90; i++) {
      ctx.globalAlpha = 0.35 + 0.5 * Math.abs(wave(t, 0.6 + r(), i));
      blob(ctx, r() * 1300 - 110, r() * 800, 2.6, 2.6, '#FFF4DF');
    }
    ctx.globalAlpha = 1;
    glow(ctx, 880, 470, 220, '255,238,200', 0.35);
    blob(ctx, 880, 470, 62, 62, '#FBEBC4');
    blob(ctx, 908, 452, 55, 55, '#3A3066');
  });
  withCamera(ctx, cam, 0.35, () => {                  // far skyline
    const r = rng(21);
    for (let x = -200; x < 1300; x += 150) {
      const top = 640 + r() * 230;
      box(ctx, x, top, 140, 1400, '#33295C', { seed: x + 300, shadow: 6 });
      if (r() > 0.45) blob(ctx, x + 70, top, 46, 46, '#33295C');
      for (let y = top + 60; y < 1400; y += 90) if (r() > 0.6) box(ctx, x + 55, y, 30, 42, '#C98A55', { seed: y, shadow: 0 });
    }
  });
}

function building(ctx, t) {
  box(ctx, 70, 610, 940, 1070, '#B4613F', { seed: 11, jitter: 7, shadow: 30 });
  box(ctx, 96, 640, 888, 1040, '#C97748', { seed: 12, jitter: 5, shadow: 8 });
  for (let x = 70; x < 1000; x += 72) box(ctx, x, 578, 48, 46, '#E0A35F', { seed: x, shadow: 8 });
  box(ctx, 46, 610, 988, 40, '#E9C68C', { seed: 13, shadow: 16 });
  for (const y of [970, 1300]) box(ctx, 56, y, 968, 34, '#E9C68C', { seed: y, shadow: 16 });
}

function windows(ctx, t) {
  const on = i => 0.65 + 0.35 * ramp(t, 0.1 + i * 0.2, 0.6 + i * 0.2);
  // 1: the letter writer
  windowAt(ctx, 325, 815, on(0), t, 1, () => {
    const u = lineT(t, 1);
    person(ctx, -55, 110, 1, t, { bow: 0.6, seed: 1, hand: [78 + wave(t, 6) * 9, -22] });
    box(ctx, -40, 92, 170, 60, INK, { seed: 31, shadow: 0 });
    box(ctx, 5, 78, 84, 16, '#FFF4DF', { seed: 32, shadow: 0 });
    const crumple = clamp((u - 2.6) / 1.1);
    if (crumple > 0 && crumple < 1) blob(ctx, 60 + crumple * 70, 70 - Math.sin(crumple * Math.PI) * 90 + crumple * 60, 14, 13, '#FFF4DF');
  }, '#3E6B6A');
  // 2: two cups of tea
  windowAt(ctx, 755, 815, on(1), t, 2, () => {
    const sip = Math.max(0, wave(lineT(t, 2), 1.5, -1));
    person(ctx, 68, 110, -1, t, { hair: 'bun', seed: 2, hand: [lerp(68, 34, sip), lerp(-25, -102, sip)] });
    box(ctx, -130, 96, 260, 60, INK, { seed: 33, shadow: 0 });
    cup(ctx, -70, 96);
    steam(ctx, -70, 68, t, 1);
    cup(ctx, lerp(0, 34, sip), lerp(96, 16, sip));
  }, '#8C4A63');
  // 3: the phone call
  const quiet = ramp(t, SCENE.lines[5].start + 0.4, SCENE.lines[5].start + 2.2);
  const asked = ramp(t, SCENE.lines[6].start + 2.6, SCENE.lines[6].start + 3.6);
  windowAt(ctx, 325, 1150, on(2) * (1 - 0.55 * quiet + 0.55 * asked), t, 3, () => {
    const hand = [lerp(lerp(30, 66, quiet), 80, asked), lerp(lerp(-112, -8, quiet), -70, asked)];
    person(ctx, -35, 110, 1, t, { seed: 3, bow: quiet * (1 - asked) * 0.95, hand });
    if (asked > 0.6) cup(ctx, -35 + hand[0], 110 + hand[1] + 10);
    else box(ctx, -35 + hand[0] - 9, 110 + hand[1] - 20, 20, 38, '#8FB8FF', { seed: 34, jitter: 1, shadow: 0 });
  }, '#3E6B6A');
  // 4: the neighbour who asks
  const lean = ramp(t, SCENE.lines[6].start, SCENE.lines[6].start + 1.2);
  windowAt(ctx, 755, 1150, on(3), t, 4, () => {
    person(ctx, lerp(95, 25, lean), 110, -1, t, {
      hair: 'braid', seed: 4, bow: 0.25 * lean, hand: [lerp(40, 96, lean), lerp(-30, -64, lean)],
    });
  }, '#8C4A63');
  // ground floor: a sleeping room and a door
  windowAt(ctx, 325, 1480, on(4) * 0.85, t, 5, () => {
    person(ctx, 30, 116, -1, t * 0.5, { seed: 5, bow: 0.9, hair: 'bun', hand: [50, -12] });
    box(ctx, -130, 100, 260, 60, INK, { seed: 35, shadow: 0 });
  }, '#3E6B6A');
  paper(ctx, [[675, 1680], [675, 1420], [705, 1375], [755, 1355], [805, 1375], [835, 1420], [835, 1680]], '#3A2A4A', { seed: 36 });
  blob(ctx, 812, 1540, 8, 8, '#FFD36B');
}

function stringPhone(ctx, t) {
  const s = SCENE.lines[6].start;
  const go = ramp(t, s + 1.1, s + 2.6);
  if (go <= 0) return;
  const a = [684, 1196], b = [lerp(684, 383, go), lerp(1196, 1186, go)];
  ctx.beginPath();
  ctx.moveTo(...a);
  ctx.quadraticCurveTo((a[0] + b[0]) / 2, 1186 + 70 * (1 - ramp(t, s + 2.6, s + 3.6)) + wave(t, 5) * 3, ...b);
  ctx.strokeStyle = '#FFF4DF';
  ctx.lineWidth = 4;
  ctx.stroke();
  if (go < 0.98) cup(ctx, b[0], b[1] + 14 + Math.sin(go * Math.PI) * 26);
}

function roof(ctx, t) {
  const sway = wave(t, 1.3) * 22, kx = 760 + sway, ky = 395 + wave(t, 1.9) * 18;
  person(ctx, 455, 570, 1, t, { seed: 8, hand: [66, -92] });
  ctx.beginPath();
  ctx.moveTo(521, 478);
  ctx.quadraticCurveTo(640, 500, kx, ky + 48);
  ctx.strokeStyle = 'rgba(255,244,223,0.8)';
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.save();
  ctx.translate(kx, ky);
  ctx.rotate(wave(t, 1.6) * 0.16 + 0.2);
  paper(ctx, [[0, -56], [44, 0], [0, 52], [-44, 0]], '#E2574C', { seed: 41 });
  paper(ctx, [[0, -56], [44, 0], [0, 0]], '#FFC857', { seed: 42, shadow: 0 });
  stroke(ctx, [[0, 52], [wave(t, 4) * 14, 90], [wave(t, 4, 2) * 18, 126]], '#FFC857', 5);
  ctx.restore();
  stroke(ctx, [[75, 500], [300, 528 + wave(t, 1) * 4]], '#E9C68C', 3);
  ['#62C6B8', '#C6A0F6', '#FFC857'].forEach((c, i) => {
    const x = 105 + i * 64, y = 504 + i * 7;
    paper(ctx, [[x, y], [x + 46, y + 4], [x + 40 + wave(t, 2, i) * 7, y + 66], [x + 4 + wave(t, 2, i) * 7, y + 62]], c, { seed: 50 + i, shadow: 6 });
  });
}

function street(ctx, t) {
  box(ctx, -300, 1675, 1700, 500, '#2A2046', { seed: 61, jitter: 6, shadow: 24 });
  const r = rng(77);
  for (let i = 0; i < 130; i++) blob(ctx, r() * 1300 - 110, 1710 + r() * 260, 22 + r() * 16, 8 + r() * 5, 'rgba(120,100,160,0.28)');
  box(ctx, 870, 1600, 150, 100, '#6E3F35', { seed: 62 });            // chai stall
  cup(ctx, 910, 1600); cup(ctx, 960, 1600); steam(ctx, 935, 1575, t, 0.8);
  const cat = lerp(-80, 560, clamp(t / (SCENE.lines[7].start + 4)));  // cat crosses the lane
  blob(ctx, cat, 1718, 40, 20, INK);
  blob(ctx, cat + 40, 1700, 19, 17, INK);
  paper(ctx, [[cat + 28, 1690], [cat + 33, 1668], [cat + 43, 1686]], INK, { shadow: 0, jitter: 0 });
  paper(ctx, [[cat + 43, 1686], [cat + 55, 1668], [cat + 57, 1692]], INK, { shadow: 0, jitter: 0 });
  stroke(ctx, [[cat - 36, 1712], [cat - 66, 1692], [cat - 60 + wave(t, 3) * 9, 1662]], INK, 10);
  for (const dx of [-22, 2, 20]) stroke(ctx, [[cat + dx, 1728], [cat + dx + wave(t, 8, dx) * 7, 1752]], INK, 9);
}

function bunting(ctx, t) {
  const colors = ['#FFC857', '#E2574C', '#62C6B8', '#FFF4DF'];
  for (let i = 0; i < 15; i++) {
    const x = 50 + i * 68, y = 992 + Math.sin((i / 14) * Math.PI) * 42 + wave(t, 2, i) * 3;
    paper(ctx, [[x, y], [x + 40, y + 2], [x + 20 + wave(t, 2.4, i) * 6, y + 44]], colors[i % 4], { seed: 70 + i, shadow: 5 });
  }
}

SCENE.draw = function (ctx, t) {
  const cam = cameraAt(t, SCENE.lines, SCENE.lines.map(l => l.shot));
  sky(ctx, t, cam);
  withCamera(ctx, cam, 1, () => {
    building(ctx, t);
    roof(ctx, t);
    windows(ctx, t);
    bunting(ctx, t);
    stringPhone(ctx, t);
    street(ctx, t);
  });
  withCamera(ctx, cam, 1.25, () => {                  // drifting petals in the foreground
    const r = rng(123);
    for (let i = 0; i < 22; i++) {
      const x = (r() * 1200 + t * (12 + r() * 20)) % 1200 - 60;
      const y = (r() * 1900 + t * (28 + r() * 30)) % 1900;
      blob(ctx, x + wave(t, 1.4, i) * 24, y, 9, 5, 'rgba(255,190,150,0.55)', t * 1.3 + i);
    }
  });
  finish(ctx, t);
  captions(ctx, t, SCENE.lines);
  const end = ramp(t, SCENE.lines[7].start + 2.6, SCENE.lines[7].start + 3.4);
  if (end > 0) {
    ctx.save();
    ctx.globalAlpha = end;
    box(ctx, 170, 1560, 740, 130, '#FFF4DF', { seed: 90, shadow: 26 });
    ctx.fillStyle = INK;
    ctx.font = '50px Story';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('आज किसी से पूछो — कैसे हो?', 540, 1627);
    ctx.restore();
  }
};
