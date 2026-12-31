<a class="eyebrow" href="./#cases">Инженерный стенд / 01</a>
  <h1>Какие факты видит ИИ на странице каталога?</h1>
  <p class="lead">Сравните две версии каталога корпоративных подарков. Включайте правки по одной и следите, какие данные доступны поиску.</p>
  <a class="action lab-action" href="#demo">Открыть стенд</a>
  <div id="demo"></div>
  <section class="diff" aria-label="Инспектор SEO и GEO">
    <div class="diff-toolbar">
      <div class="diff-presets" role="group" aria-label="Выбрать версию каталога">
        <button type="button" data-preset="before" aria-pressed="true">Проблемная страница</button>
        <button type="button" data-preset="after" aria-pressed="false">После SEO+GEO доработки</button>
      </div>
      <div class="diff-stats" aria-live="polite" aria-atomic="true">
        <span>SEO <strong id="diff-seo"></strong> / 100</span>
        <span>GEO <strong id="diff-geo"></strong> / 100</span>
      </div>
    </div>
    <div class="diff-options" role="group" aria-label="Изменения страницы">
      <label><input type="checkbox" name="headings"> Уточнить H2 и описание</label>
      <label><input type="checkbox" name="price"> Указать диапазон цен</label>
      <label><input type="checkbox" name="faq"> Добавить FAQPage</label>
      <label><input type="checkbox" name="robots"> Открыть доступ в robots.txt</label>
      <label><input type="checkbox" name="guide"> Добавить llms.txt</label>
    </div>
    <div class="diff-columns">
      <section class="diff-source" aria-label="Исходный код">
        <div class="diff-files" role="group" aria-label="Файлы каталога">
          <button type="button" data-file="html" aria-pressed="true">HTML</button>
          <button type="button" data-file="robots" aria-pressed="false">robots.txt</button>
          <button type="button" data-file="schema" aria-pressed="false">JSON-LD</button>
          <button type="button" data-file="guide" aria-pressed="false">llms.txt</button>
        </div>
        <pre tabindex="0" aria-label="Строки выбранного файла"><code id="diff-code"></code></pre>
        <p id="diff-note"></p>
      </section>
      <section class="diff-report" aria-label="Результат разбора">
        <h2>Разбор страницы <span id="diff-count"></span></h2>
        <p id="diff-access"></p>
        <dl id="diff-facts"></dl>
        <div id="diff-axes"></div>
      </section>
    </div>
    <details class="diff-method">
      <summary>Как рассчитываются баллы и что они показывают?</summary>
      <p>Это обезличенный пример, который работает в браузере. Стенд разбирает текст HTML и JSON-LD, проверяет правила доступа для шести агентов и структуру llms.txt. Если доступ закрыт, факты в правой колонке извлечены из локальной копии.</p>
      <p>Каждая шкала складывается из пяти оценок до 20 баллов по методике SEO + GEO 2.0. Для SEO в обеих версиях заданы HTTPS, загрузка за 1,2 секунды, карта сайта, canonical, viewport, Open Graph, аналитика и 150 слов основного текста без изображений. В инспекторе показаны только значимые фрагменты.</p>
      <p>Для GEO учитываются доля допущенных агентов, четыре элемента llms.txt, полнота разметки и пять коммерческих фактов. Из пяти сигналов доверия есть два, опыт и примеры работ. Баллы отражают техническую доступность информации. По ним нельзя предсказать, попадёт ли страница в ответ ИИ.</p>
    </details>
  </section>
