(() => {
  const $ = id => document.getElementById(id);

  setupCater({ card: $('card'), speed: 80, startBack: 60 });

  const fmt = s => String(s ?? '').replace(/___/g, ' – ').replace(/_/g, ' ').trim();

  const displayName = t => {
    if (t.plant_name && t.disease_name) return t.plant_name + ' – ' + t.disease_name;
    return fmt(t.name ?? t.label ?? t.disease ?? t.class ?? '');
  };

  const toList = v => (Array.isArray(v) ? v : []).map(x => String(x)).filter(Boolean);

  const normalize = data => {
    const pred    = data.prediction;
    const predObj = pred && typeof pred === 'object' ? pred : { name: pred };

    const rawList = Array.isArray(data.top3) ? data.top3 : [];

    const hasRaw = rawList.some(t => t && typeof t === 'object' && t.raw_score != null);

    let top3 = rawList.map(t => {
      if (typeof t === 'string') return { name: t, pct: 0 };
      return {
        name: displayName(t),
        pct:  Number((hasRaw ? t.raw_score : (t.confidence ?? t.score ?? t.probability ?? t.percent)) ?? 0)
      };
    });
    if (!hasRaw && top3.length && top3.reduce((s, t) => s + t.pct, 0) <= 1.001) top3.forEach(t => (t.pct *= 100));
    if (!top3.length && predObj.name) {
      let p = Number(predObj.confidence ?? predObj.score ?? 0);
      if (p <= 1) p *= 100;
      top3 = [{ name: predObj.name, pct: p }];
    }
    top3 = top3.sort((a, b) => b.pct - a.pct).slice(0, 3);

    const refs = (Array.isArray(data.reference_images) ? data.reference_images : [])
      .map(r => (typeof r === 'string' ? r : r.url ?? r.image ?? r.src))
      .filter(Boolean);

    return {
      plant:    data.plant && typeof data.plant === 'object' ? (data.plant.name ?? data.plant.label) : data.plant,
      top3, refs,
      warnings:  toList(data.warnings),   // cảnh báo độ tin cậy thấp
      notes:     toList(data.notes),      // ghi chú (ví dụ cây chỉ có 1 lớp)
      symptoms:  predObj.symptoms ?? data.symptoms,
      care:      predObj.care ?? predObj.treatment ?? data.care ?? data.treatment
    };
  };

  const fillText = (box, value) => {
    box.innerHTML = '';
    if (Array.isArray(value)) {
      const ul = document.createElement('ul');
      value.forEach(v => { const li = document.createElement('li'); li.textContent = String(v); ul.appendChild(li); });
      box.appendChild(ul);
    } else {
      const p = document.createElement('p');
      p.textContent = String(value);
      box.appendChild(p);
    }
  };

  let photoSrc = null;
  try { photoSrc = sessionStorage.getItem('uploadedImage'); } catch (e) {}
  if (photoSrc) { $('photo-img').src = photoSrc; $('photo').classList.add('has-image'); }

  let data = null;
  try { data = JSON.parse(sessionStorage.getItem('predictResult')); } catch (e) {}

  if (!data) {
    ['photo-label', 'photo', 'plant-line', 'top3-block'].forEach(id => ($(id).hidden = true));
    $('msg').textContent = 'Chưa có kết quả. Hãy quay lại trang chủ và chọn ảnh để phân tích.';
    return;
  }

  const r = normalize(data);

  $('plant').textContent = fmt(r.plant) || 'Không xác định';

  r.top3.forEach(t => {
    const li = document.createElement('li');
    const row = document.createElement('div'); row.className = 'row';
    const name = document.createElement('span'); name.className = 'name'; name.textContent = fmt(t.name);
    const pct  = document.createElement('span'); pct.className = 'pct';   pct.textContent = t.pct.toFixed(1) + '%';
    row.append(name, pct);
    const bar  = document.createElement('div'); bar.className = 'bar';
    const fill = document.createElement('i');   fill.style.width = Math.max(0, Math.min(100, t.pct)) + '%';
    bar.appendChild(fill);
    li.append(row, bar);
    $('top3').appendChild(li);
  });

  if (r.warnings.length) {
    r.warnings.forEach(w => {
      const p = document.createElement('p');
      p.textContent = w;
      $('warn').appendChild(p);
    });
    $('warn').hidden = false;
  }

  if (r.notes.length) { $('score-note').textContent = r.notes.join(' '); $('score-note').hidden = false; }

  if (r.refs.length) {
    $('ref-block').hidden = false;
    r.refs.forEach(src => {
      const im = document.createElement('img');
      im.alt = 'Ảnh bệnh tham khảo';
      im.loading = 'lazy';
      im.addEventListener('error', () => {
        im.remove();
        if (!$('ref-grid').children.length) $('ref-block').hidden = true;
      });
      im.src = src;
      $('ref-grid').appendChild(im);
    });
  }
  if (r.symptoms && r.symptoms.length) { $('sym-block').hidden = false;  fillText($('symptoms'), r.symptoms); }
  if (r.care && r.care.length)         { $('care-block').hidden = false; fillText($('care'), r.care); }

  $('back').addEventListener('click', () => {
    try { sessionStorage.removeItem('predictResult'); sessionStorage.removeItem('uploadedImage'); } catch (e) {}
  });
})();