 (() => {
  const API_URL    = '/api/predict/v2';
  const RESULT_URL = '/result';
  const MAX_MB     = 5;
  const OK_TYPES   = ['image/jpeg', 'image/png', 'image/webp'];

  setupCater({ card: document.getElementById('card'), speed: 80, startBack: 52 });

  const fileInput = document.getElementById('file');
  const fileName  = document.getElementById('file-name');
  const reveal    = document.getElementById('reveal');
  const preview   = document.getElementById('preview');
  const statusEl  = document.getElementById('status');
  const msgEl     = document.getElementById('msg');
  const btn       = document.getElementById('analyze');
  const btnText   = btn.querySelector('span');

  let current = null, valid = false, lastUrl = null, token = 0;

  const setStatus = (ok, text) => {
    statusEl.textContent = text;
    statusEl.className = 'status ' + (ok ? 'ok' : 'bad');
  };

  const loadImage = url => new Promise((resolve, reject) => {
    const im = new Image();
    im.onload = () => resolve(im);
    im.onerror = reject;
    im.src = url;
  });

  const makeThumb = im => {
    const k = Math.min(1, 900 / Math.max(im.width, im.height));
    const c = document.createElement('canvas');
    c.width = Math.round(im.width * k);
    c.height = Math.round(im.height * k);
    const ctx = c.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.drawImage(im, 0, 0, c.width, c.height);
    return c.toDataURL('image/jpeg', 0.85);
  };

  fileInput.addEventListener('change', async () => {
    const my = ++token;
    msgEl.textContent = '';
    valid = false;
    current = fileInput.files[0] || null;
    try { sessionStorage.removeItem('uploadedImage'); sessionStorage.removeItem('predictResult'); } catch (e) {}

    fileName.textContent = current ? current.name : 'Chưa có tệp nào được chọn';
    if (!current) { reveal.classList.remove('open'); return; }   

    reveal.classList.add('open');                                

    if (!OK_TYPES.includes(current.type)) {
      preview.hidden = true;
      return setStatus(false, 'Ảnh không hợp lệ (chỉ nhận JPG, PNG, WEBP)');
    }
    if (current.size > MAX_MB * 1024 * 1024) {
      preview.hidden = true;
      return setStatus(false, `Ảnh không hợp lệ (tối đa ${MAX_MB}MB)`);
    }

    if (lastUrl) URL.revokeObjectURL(lastUrl);
    lastUrl = URL.createObjectURL(current);
    try {
      const im = await loadImage(lastUrl);
      if (my !== token) return;                              
      preview.src = lastUrl;
      preview.hidden = false;
      try { sessionStorage.setItem('uploadedImage', makeThumb(im)); } catch (e) {}
      valid = true;
      setStatus(true, 'Ảnh hợp lệ');
    } catch (e) {
      if (my !== token) return;
      preview.hidden = true;
      setStatus(false, 'Ảnh không hợp lệ (tệp bị lỗi hoặc không phải ảnh)');
    }
  });

  const errText = (data, res) => {
    const e = data && (data.error || data.message || data.detail);
    if (typeof e === 'string') return e;
    if (e) return JSON.stringify(e);
    return `Yêu cầu thất bại (mã ${res.status})`;
  };

  btn.addEventListener('click', async () => {
    msgEl.textContent = '';
    if (!current) { msgEl.textContent = 'Vui lòng chọn ảnh lá cây trước khi phân tích.'; return; }
    if (!valid)   { msgEl.textContent = 'Ảnh không hợp lệ, vui lòng chọn ảnh khác.'; return; }

    btn.disabled = true;
    btnText.textContent = 'Đang phân tích...';
    try {
      const fd = new FormData();
      fd.append('image', current);                             
      const res = await fetch(API_URL, { method: 'POST', body: fd }); 
      let data = null;
      try { data = await res.json(); } catch (e) {}
      if (!res.ok) throw new Error(errText(data, res));

      sessionStorage.setItem('predictResult', JSON.stringify(data));
      location.href = RESULT_URL;
    } catch (e) {
      msgEl.textContent = e.message || 'Không kết nối được tới máy chủ.';
    } finally {
      btn.disabled = false;
      btnText.textContent = 'Phân tích';
    }
  });
})();