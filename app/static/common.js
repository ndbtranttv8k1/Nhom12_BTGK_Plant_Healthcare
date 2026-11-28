window.setupCater = function (opts) {
  const card   = opts.card;                 
  const cater  = card.querySelector('.cater');
  const img    = cater.querySelector('img');
  const INSET  = opts.inset ?? 2;
  const SPEED  = opts.speed ?? 80;               
  const BACK   = opts.startBack ?? 52;            
  const FEET   = opts.feet ?? 0;

  const unit = () => parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
  const rad  = d => d * Math.PI / 180;

  let path = null;
  let progress = 0;                             

  const build = () => {
    const cs = getComputedStyle(card);
    const W = card.clientWidth, H = card.clientHeight;
    const border = parseFloat(cs.borderTopWidth) || 0;
    let R = parseFloat(cs.borderTopLeftRadius) || 0;
    R = Math.min(R - border, W / 2, H / 2);
    const r  = Math.max(1, R - INSET);
    const x0 = INSET, y0 = INSET, w = W - 2 * INSET, h = H - 2 * INSET;
    const sx = Math.max(0, w - 2 * r), sy = Math.max(0, h - 2 * r), arc = Math.PI * r / 2;

    const straight = (len, px, py, dx, dy, ang) =>
      ({ len, at: t => ({ x: px + dx * t, y: py + dy * t, a: ang }) });
    const corner = (cx, cy, from, to) =>
      ({ len: arc, at: t => {
          const phi = rad(from + (to - from) * (t / arc));
          return {
            x: cx + r * Math.cos(phi),
            y: cy + r * Math.sin(phi),
            a: Math.atan2(-Math.cos(phi), Math.sin(phi)) * 180 / Math.PI
          };
      }});

    const segments = [
      straight(sx, x0 + r,     y0 + h,     1,  0,   0),
      corner(x0 + w - r, y0 + h - r,   90,    0),
      straight(sy, x0 + w,     y0 + h - r, 0, -1, -90),
      corner(x0 + w - r, y0 + r,        0,  -90),
      straight(sx, x0 + w - r, y0,        -1,  0, 180),
      corner(x0 + r,     y0 + r,      -90, -180),
      straight(sy, x0,         y0 + r,     0,  1,  90),
      corner(x0 + r,     y0 + h - r,  180,   90)
    ];
    const total = segments.reduce((s, g) => s + g.len, 0);
    path = { segments, total };
  };

  const pointAt = dist => {
    let s = ((dist % path.total) + path.total) % path.total;
    for (const seg of path.segments) {
      if (s <= seg.len) return seg.at(s);
      s -= seg.len;
    }
    return path.segments[0].at(0);
  };

  const place = () => {
    if (!path) return;
    const p = pointAt(progress * path.total);
    const cw = cater.offsetWidth, ch = cater.offsetHeight;
    cater.style.transform =
      `translate(${p.x}px, ${p.y}px) rotate(${p.a}deg) translate(${-cw / 2}px, ${-ch + FEET}px)`;
  };

  const run = () => {
    build();
    progress = Math.max(0, (path.segments[0].len - BACK * unit()) / path.total);
    place();
    cater.classList.add('ready');

    new ResizeObserver(() => { build(); place(); }).observe(card);

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let last = performance.now();
    const loop = now => {
      const dt = now - last; last = now;
      progress = (progress + (SPEED * unit() * dt / 1000) / path.total) % 1;
      place();
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  };

  if (img.complete && img.naturalWidth) run();
  else img.addEventListener('load', run);
};