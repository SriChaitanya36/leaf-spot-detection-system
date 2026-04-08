/**
 * main.js — Shared utilities for SmartLeaf AI
 */

// ── Geolocation + weather fetch ────────────────────────────────
function fetchWeather() {
  if (!navigator.geolocation) return;
  navigator.geolocation.getCurrentPosition(pos => {
    const { latitude: lat, longitude: lon } = pos.coords;
    fetch(`/weather-api?lat=${lat}&lon=${lon}`)
      .then(r => r.json())
      .then(d => {
        const el = document.querySelector('.w-risk');
        const cy = document.querySelector('.w-city');
        if (el && d.disease_risk) el.textContent = d.disease_risk;
        if (cy && d.city)         cy.textContent = d.city;
      })
      .catch(() => {});
  }, () => {});
}

// ── Scroll reveal ──────────────────────────────────────────────
function initScrollReveal() {
  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.disease-card, .kpi-card, .chart-card, .recent-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(24px)';
    el.style.transition = 'opacity .5s ease, transform .5s ease';
    obs.observe(el);
  });
}

// ── Disease bar fill animation ─────────────────────────────────
function animateDcBars() {
  document.querySelectorAll('.dc-fill').forEach(el => {
    const finalW = el.style.width;
    el.style.width = '0';
    setTimeout(() => { el.style.width = finalW; }, 200);
  });
}

// ── Toast notification ─────────────────────────────────────────
function showToast(msg, type = 'info') {
  const t = document.createElement('div');
  t.className = `toast toast-${type}`;
  t.textContent = msg;
  t.style.cssText = `
    position:fixed; bottom:1.5rem; right:1.5rem; z-index:9999;
    background:${type==='error'?'#7f1d1d':type==='success'?'#14532d':'#1e3a2a'};
    color:#e2f5e8; padding:.8rem 1.4rem; border-radius:10px;
    font-size:.88rem; font-weight:600;
    box-shadow:0 8px 24px rgba(0,0,0,.5);
    border:1px solid ${type==='error'?'rgba(239,68,68,.4)':type==='success'?'rgba(34,197,94,.4)':'rgba(34,197,94,.2)'};
    animation:fadeUp .3s ease;
  `;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

// ── Init ───────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initScrollReveal();
  animateDcBars();
  // Only fetch weather if weather card exists on page
  if (document.querySelector('.weather-card')) {
    fetchWeather();
  }
});
