(() => {
  const button = document.querySelector('.toggle');
  const menu = document.getElementById('nav');
  function toggle(open) {
    menu.classList.toggle('open', open);
    button.setAttribute('aria-expanded', String(open));
  }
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
  // Keep the offer link local on screen and absolute in the printed PDF.
  const offer = document.querySelector('.offer .stamp a');
  if (offer) {
    const absolute = offer.href;
    offer.href = './revival.html';
    window.addEventListener('beforeprint', () => { offer.href = absolute; });
    window.addEventListener('afterprint', () => { offer.href = './revival.html'; });
  }
})();