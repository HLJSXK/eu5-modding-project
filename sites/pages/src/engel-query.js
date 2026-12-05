'use strict';
(function () {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  const params = new URLSearchParams(window.location.search);
  const popEl = document.getElementById('pop');
  const xEl = document.getElementById('x');
  const rawPop = params.get('pop') || window.location.hash.replace(/^#/, '');
  if (popEl && rawPop) {
    const valid = Array.from(popEl.options).some((opt) => opt.value === rawPop);
    if (valid && popEl.value !== rawPop) {
      popEl.value = rawPop;
      popEl.dispatchEvent(new Event('change'));
    }
  }
  if (popEl && typeof popEl.addEventListener === 'function') {
    popEl.addEventListener('change', function () {
      try {
        if (window.history && typeof window.history.replaceState === 'function' && window.location.protocol !== 'file:') {
          const next = new URLSearchParams(window.location.search);
          next.set('pop', popEl.value);
          window.history.replaceState(null, '', '?' + next.toString());
        }
      } catch (_) {}
    });
  }
  const rawX = params.get('x');
  if (xEl && rawX !== null && rawX.trim() !== '') {
    const num = Number(rawX);
    if (Number.isFinite(num)) {
      xEl.value = String(num);
      if (typeof xEl.onchange === 'function') {
        xEl.onchange({ target: xEl });
      } else {
        xEl.dispatchEvent(new Event('change'));
      }
    }
  }
  if (xEl && typeof xEl.addEventListener === 'function') {
    xEl.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        if (typeof xEl.onchange === 'function') {
          xEl.onchange({ target: xEl });
        } else {
          xEl.dispatchEvent(new Event('change'));
        }
      }
    });
  }
})();
