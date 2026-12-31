<section class="audit" id="checker" aria-labelledby="audit-title">
  <div class="section-head"><h2 id="audit-title">Проверка сайта</h2><a class="textlink" href="geo-audit-saita.html">Методика оценки ↗</a></div>
  <form id="audit-form" method="post" action="/api/geo/audit" novalidate>
    <div class="controls">
      <label>Домен сайта<span class="input-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4" ry="10"/><path d="M2 12H22"/></svg><input id="domain" name="url" required maxlength="512" placeholder="example.ru" inputmode="url" autocomplete="url" spellcheck="false"></span></label>
      <label>Город<span class="input-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/></svg><input id="city" name="city" required maxlength="45" value="Екатеринбург" autocomplete="address-level2"></span></label>
      <button class="action" id="submit-audit" type="submit"><span>Проверить сайт</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12H21M14 5L21 12 14 19"/></svg></button>
    </div>
    <p class="hint">Пример домена <button class="example" type="button">bolshoistore.ru</button></p>
  </form>
  <noscript>Для проверки включите JavaScript в браузере.</noscript>
  <p id="status" class="notice" role="status" aria-live="polite"></p>
  <div class="report" id="report" hidden>
    <p class="report-label" id="source"></p>
    <div class="scales" id="scales"></div>
    <details><summary>Предпросмотр llms.txt</summary><pre id="preview"></pre></details>
    <div class="section-head"><a class="action" id="pdf">Скачать PDF ↓</a><a class="textlink" data-cta href="https://t.me/Arsuxajayz">Обсудить исправления</a><span class="tiny">Отчёт доступен сутки с момента проверки.</span></div>
  </div>
</section>
