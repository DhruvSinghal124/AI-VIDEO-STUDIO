// Tiny deterministic 2D motion engine: every frame is a pure function of time.
'use strict';
const W = 1080, H = 1920;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const ramp = (t, a, b) => ease((t - a) / (b - a));
const wave = (t, speed, phase = 0) => Math.sin(t * speed + phase);

function rng(seed) {
  return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
}

// A cut-paper shape: jittered edges plus a soft drop shadow.
function paper(ctx, points, fill, { seed = 7, jitter = 3, shadow = 18 } = {}) {
  const r = rng(seed);
  ctx.save();
  ctx.beginPath();
  points.forEach((p, i) => {
    const q = points[(i + 1) % points.length];
    const steps = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 38));
    for (let s = 0; s < steps; s++) {
      const x = lerp(p[0], q[0], s / steps) + (r() - 0.5) * jitter;
      const y = lerp(p[1], q[1], s / steps) + (r() - 0.5) * jitter;
      (i || s) ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
  });
  ctx.closePath();
  ctx.shadowColor = 'rgba(8,6,24,0.45)';
  ctx.shadowBlur = shadow;
  ctx.shadowOffsetY = shadow / 2;
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.restore();
}
const box = (ctx, x, y, w, h, fill, opts) =>
  paper(ctx, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], fill, opts);

function blob(ctx, x, y, rx, ry, fill, rot = 0) {
  ctx.beginPath();
  ctx.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
}
function stroke(ctx, points, color, width) {
  ctx.beginPath();
  points.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p));
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineCap = ctx.lineJoin = 'round';
  ctx.stroke();
}
function glow(ctx, x, y, radius, color, alpha = 1) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, radius);
  g.addColorStop(0, `rgba(${color},${alpha})`);
  g.addColorStop(1, `rgba(${color},0)`);
  ctx.fillStyle = g;
  ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
}

// Camera: one framing per caption line, eased over the start of that line.
function cameraAt(t, lines, shots) {
  let i = 0;
  while (i + 1 < lines.length && t >= lines[i + 1].start) i++;
  const from = shots[Math.max(0, i - 1)], to = shots[i];
  const k = ramp(t, lines[i].start - 0.15, lines[i].start + 1.5);
  const push = 1 + 0.035 * clamp((t - lines[i].start) / (lines[i].end - lines[i].start));
  return {
    x: lerp(from[0], to[0], k), y: lerp(from[1], to[1], k),
    z: lerp(from[2], to[2], k) * push,
  };
}
// Depth < 1 moves slower than the camera (background parallax).
function withCamera(ctx, cam, depth, draw) {
  const z = lerp(1, cam.z, depth);
  ctx.save();
  ctx.translate(W / 2, H / 2);
  ctx.scale(z, z);
  ctx.translate(-lerp(W / 2, cam.x, depth), -lerp(H / 2, cam.y, depth));
  draw();
  ctx.restore();
}

// Opening hook: two large lines, fully visible on the very first frame.
function hook(ctx, t, line) {
  const out = 1 - ramp(t, line.end - 0.3, line.end);
  const pop = 1 + 0.06 * (1 - ramp(t, 0, 0.45));
  ctx.save();
  ctx.translate(W / 2, 320);
  ctx.scale(pop, pop);
  ctx.globalAlpha = out;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  line.hook.forEach((text, i) => {
    let size = 112;
    do { ctx.font = `${size}px Story`; size -= 4; } while (ctx.measureText(text).width > 920);
    ctx.lineWidth = 18;
    ctx.strokeStyle = 'rgba(14,10,34,0.95)';
    ctx.fillStyle = i ? '#FFD36B' : '#FFFFFF';
    ctx.strokeText(text, 0, i * 138 - 60);
    ctx.fillText(text, 0, i * 138 - 60);
  });
  ctx.restore();
}

// Word-by-word captions: the spoken word is highlighted.
function captions(ctx, t, lines) {
  const line = lines.find(l => t >= l.start && t < l.end);
  if (!line) return;
  if (line.hook) return hook(ctx, t, line);
  const words = line.text.split(' ');
  const total = words.reduce((n, w) => n + w.length + 2, 0);
  // Spread words over the spoken stretches only, so highlighting waits through pauses.
  const talk = line.talk && line.talk.length
    ? line.talk : [[line.start, line.start + (line.end - line.start) * 0.8]];
  const speaking = talk.reduce((n, [a, b]) => n + b - a, 0);
  const at = (spoken, atStart) => {
    for (const [a, b] of talk) {
      if (spoken < b - a - 1e-6 || (!atStart && spoken <= b - a + 1e-6)) return a + spoken;
      spoken -= b - a;
    }
    return talk[talk.length - 1][1];
  };
  let used = 0;
  const timed = words.map(w => {
    const start = at(used, true);
    used += speaking * (w.length + 2) / total;
    return { w, start, end: at(used, false) };
  });
  const size = line.big ? 82 : 64;
  ctx.save();
  ctx.font = `${size}px Story`;
  ctx.textBaseline = 'middle';
  const space = ctx.measureText(' ').width;
  const rows = [[]];
  let width = 0;
  for (const item of timed) {
    item.width = ctx.measureText(item.w).width;
    if (width + item.width > 880 && rows[rows.length - 1].length) { rows.push([]); width = 0; }
    rows[rows.length - 1].push(item);
    width += item.width + space;
  }
  const fadeOut = 1 - ramp(t, line.end - 0.25, line.end);
  const scrim = ctx.createLinearGradient(0, 0, 0, 640);
  scrim.addColorStop(0, `rgba(10,8,30,${0.7 * fadeOut})`);
  scrim.addColorStop(1, 'rgba(10,8,30,0)');
  ctx.fillStyle = scrim;
  ctx.fillRect(0, 0, W, 640);
  rows.forEach((row, r) => {
    const rowWidth = row.reduce((n, i) => n + i.width, 0) + space * (row.length - 1);
    let x = (W - rowWidth) / 2;
    const y = 270 + r * size * 1.4;
    for (const item of row) {
      const appear = line.big ? 1 : ramp(t, item.start - 0.12, item.start + 0.12);
      const active = t >= item.start && t < item.end;
      ctx.globalAlpha = appear * fadeOut;
      ctx.lineWidth = 10;
      ctx.lineJoin = 'round';
      ctx.strokeStyle = 'rgba(14,10,34,0.9)';
      ctx.fillStyle = active ? '#FFD36B' : '#FFF4DF';
      ctx.strokeText(item.w, x, y + (1 - appear) * 18);
      ctx.fillText(item.w, x, y + (1 - appear) * 18);
      x += item.width + space;
    }
  });
  ctx.restore();
}

// Paper grain, generated once and laid over every frame.
const GRAIN = (() => {
  const c = document.createElement('canvas');
  c.width = c.height = 320;
  const g = c.getContext('2d'), r = rng(99);
  for (let i = 0; i < 9000; i++) {
    g.fillStyle = r() > 0.5 ? 'rgba(255,255,255,0.09)' : 'rgba(0,0,0,0.11)';
    g.fillRect(r() * 320, r() * 320, 1 + r() * 3, 1 + r() * 2);
  }
  return c;
})();
function finish(ctx, t) {
  ctx.fillStyle = ctx.createPattern(GRAIN, 'repeat');
  ctx.fillRect(0, 0, W, H);
  const v = ctx.createRadialGradient(W / 2, H / 2, 620, W / 2, H / 2, 1180);
  v.addColorStop(0, 'rgba(0,0,0,0)');
  v.addColorStop(1, 'rgba(5,3,18,0.62)');
  ctx.fillStyle = v;
  ctx.fillRect(0, 0, W, H);
}
