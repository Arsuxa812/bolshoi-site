<a class="eyebrow" href="./#cases">Инженерный стенд / 02</a>
  <h1>Модуль реактивации клиентской базы</h1>
  <p class="lead">Разделите клиентов на группы по истории покупок и оцените выручку от повторных заказов. Данные остаются в этой вкладке.</p>
  <a class="action lab-action" href="#demo">Открыть стенд</a>
  <div id="demo"></div>
  <section class="rv" aria-label="Сегментация клиентов">
    <div class="rv-bar">
      <label class="rv-source">Набор данных
        <select id="rv-source">
          <option value="print">Типография · пример</option>
          <option value="service">Автосервис · пример</option>
          <option value="own" id="rv-own" hidden>Свой файл</option>
        </select>
      </label>
      <button id="rv-import">Загрузить CSV</button>
      <input type="file" id="rv-file" accept=".csv,text/csv" hidden>
      <details class="rv-help">
        <summary>Формат CSV</summary>
        <div>
          <p>Одна строка на клиента, до 10 000 клиентов и 2 МБ. Сохраните файл в UTF-8 с разделителем «,» или «;».</p>
          <p>Обязательны имя, сумма всех заказов в рублях и дата последнего заказа (ГГГГ-ММ-ДД или ДД.ММ.ГГГГ). Вместо даты можно указать столбец «Дней» с длительностью перерыва.</p>
          <p>Число заказов и название последнего заказа необязательны. Если число заказов не указано, расчёт учитывает один заказ. Чтобы очистить импорт, выберите любой пример.</p>
          <button id="rv-template">Скачать шаблон CSV</button>
        </div>
      </details>
    </div>
    <p id="rv-note" role="status"></p>
    <div class="rv-controls">
      <div>
        <label for="rv-vip">Порог VIP <output id="rv-vip-value" for="rv-vip"></output></label>
        <input id="rv-vip" type="range" min="30000" max="150000" step="1000" value="90000">
        <small>Сумма всех заказов</small>
      </div>
      <div>
        <label for="rv-days">Без заказов <output id="rv-days-value" for="rv-days"></output></label>
        <input id="rv-days" type="range" min="30" max="180" value="90">
        <small>Порог перехода в спящие</small>
      </div>
      <div>
        <label for="rv-rate">Вернутся <output id="rv-rate-value" for="rv-rate"></output></label>
        <input id="rv-rate" type="range" min="0" max="100" value="15">
        <small>Доля спящих клиентов</small>
      </div>
      <div class="rv-total">
        <span>Возможная выручка</span>
        <strong id="rv-sum" aria-live="polite"></strong>
        <small id="rv-formula"></small>
      </div>
    </div>
    <p class="rv-caption">Расчёт учитывает по одному повторному заказу на вернувшегося клиента по его среднему чеку. VIP исключены, автоотправка для них заблокирована.</p>
    <div class="rv-bar rv-actions">
      <div id="rv-segments" role="group" aria-label="Сегмент">
        <button data-filter="all" aria-pressed="true">Все <span></span></button>
        <button data-filter="sleep" aria-pressed="false">Спящие <span></span></button>
        <button data-filter="recent" aria-pressed="false">Недавние <span></span></button>
        <button data-filter="vip" aria-pressed="false">VIP <span></span></button>
      </div>
      <button id="rv-export">Экспорт в CSV</button>
    </div>
    <table class="rv-table" aria-label="Клиенты. Нажмите на имя, чтобы открыть историю и черновик">
      <thead>
        <tr><th>Клиент</th><th>Последний заказ</th><th>Дней без заказа</th><th>Заказов</th><th>Сумма</th><th>Сегмент</th></tr>
      </thead>
      <tbody id="rv-rows"></tbody>
    </table>
    <div class="rv-bar rv-pages">
      <span id="rv-count" role="status"></span>
      <button id="rv-prev">Назад</button>
      <button id="rv-next">Далее</button>
    </div>
    <dialog id="rv-panel" aria-labelledby="rv-person">
      <form method="dialog"><button autofocus>Закрыть</button></form>
      <h2 id="rv-person"></h2>
      <p id="rv-reason"></p>
      <h3>История заказов</h3>
      <p id="rv-history-note"></p>
      <ol id="rv-history"></ol>
      <h3><label for="rv-draft">Черновик на согласование</label></h3>
      <textarea id="rv-draft" rows="5" maxlength="1500"></textarea>
      <p>Правки сохраняются до смены набора или перезагрузки. Отправка отключена.</p>
      <button id="rv-copy">Скопировать текст</button>
      <p id="rv-copied" role="status"></p>
    </dialog>
  </section>
