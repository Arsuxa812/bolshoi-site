(() => {
  function goal(name) {
    try {
      if (typeof window.ym === 'function') window.ym(116275456, 'reachGoal', name);
    } catch {
      // Analytics failures must never interrupt the audit or navigation.
    }
  }
  document.addEventListener('audit:start', () => goal('geo_check_start'));
  document.addEventListener('audit:done', () => goal('geo_check_done'));
  document.addEventListener('click', event => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    const link = target.closest('a[href]');
    if (link?.origin === 'https://t.me' && link.pathname === '/Arsuxajayz') goal('tg_click');
    if (target.closest('[data-case], #cases a')) goal('case_open');
    if (target.closest('.action, .contact, .cta, [data-cta], #submit-audit')) goal('cta_click');
  });

  const button = document.querySelector('.toggle');
  const menu = document.getElementById('nav');
  function toggle(open) {
    menu.classList.toggle('open', open);
    button.setAttribute('aria-expanded', String(open));
  }
  if (button && menu) {
    button.addEventListener('click', () => toggle(!menu.classList.contains('open')));
    document.addEventListener('click', event => {
      if (!button.contains(event.target)) toggle(false);
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.classList.contains('open')) {
        toggle(false);
        button.focus();
      }
    });
  }
  // Keep the offer link local on screen and absolute in the printed PDF.
  const offer = document.querySelector('.offer .stamp a');
  if (offer) {
    const absolute = offer.href;
    offer.href = './revival.html';
    window.addEventListener('beforeprint', () => { offer.href = absolute; });
    window.addEventListener('afterprint', () => { offer.href = './revival.html'; });
  }
})();
