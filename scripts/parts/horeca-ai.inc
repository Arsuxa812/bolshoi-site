<a class="eyebrow" href="./#cases">Инженерный стенд / 03</a>
  <h1>Контроль смен в ресторане</h1>
  <p class="lead">Контроль смен, звонков и регламентов. Данные демонстрационной сети за 28 декабря 2026 года.</p>
  <a class="action lab-action" href="#demo">Открыть стенд</a>
  <div id="demo"></div>
  <div class="ops">
    <div role="tablist" aria-label="Разделы операционного отчёта">
      <button role="tab" id="radar-tab" aria-controls="radar" aria-selected="true">Радар смен</button>
      <button role="tab" id="calls-tab" aria-controls="calls" aria-selected="false" tabindex="-1">Аудит звонков</button>
      <button role="tab" id="rules-tab" aria-controls="rules" aria-selected="false" tabindex="-1">Регламенты</button>
    </div>
    <section id="radar" role="tabpanel" aria-labelledby="radar-tab">
      <div class="ops-tools">
        <h2>Качество по сменам</h2>
        <label>Филиал<select id="branch"><option value="">Все точки</option></select></label>
        <label>Смена<select id="slot">
          <option value="">Все смены</option><option>День</option><option>Вечер</option>
        </select></label>
      </div>
      <div class="ops-totals" id="radar-totals" aria-live="polite"></div>
      <div class="ops-split">
        <div>
          <div class="ops-cols ops-label"><span>Филиал / смена</span><span>Заказы</span><span>Жалобы</span><span>Доля</span></div>
          <div id="shifts"></div>
        </div>
        <div class="ops-detail" id="shift-info" aria-live="polite"></div>
      </div>
      <p class="ops-note"><span id="network-rate"></span>Каждую жалобу связали со сменой по номеру заказа и времени выдачи. Доля показывает, на какой процент заказов пожаловались. Совпадение со сменой само по себе не доказывает вину сотрудника.</p>
    </section>
    <section id="calls" role="tabpanel" aria-labelledby="calls-tab" hidden>
      <div class="ops-tools"><h2>Аудит звонков колл-центра</h2></div>
      <div class="ops-totals" id="call-totals"></div>
      <div id="call-list" aria-label="Выбор звонка" role="group"></div>
      <div class="ops-split">
        <div>
          <h3 class="ops-caption" id="check-title"></h3>
          <div id="checklist"></div>
        </div>
        <div class="ops-detail" id="excerpt" aria-live="polite"></div>
      </div>
      <p class="ops-note">Каждый выполненный пункт даёт один балл. Потери равны сумме отменённых заказов из журнала. По одному разговору нельзя установить причину отмены.</p>
    </section>
    <section id="rules" role="tabpanel" aria-labelledby="rules-tab" hidden>
      <div class="ops-tools"><h2>Поиск по регламентам</h2></div>
      <label for="query">Вопрос управляющего</label>
      <input id="query" type="search" maxlength="240" autocomplete="off" placeholder="Например, что делать при задержке доставки?">
      <div id="examples" role="group" aria-label="Примеры вопросов"></div>
      <div id="answer" class="ops-detail" role="status"></div>
      <p class="ops-note">Пример поиска по регламентам. Вопрос сопоставляется с терминами из четырёх документов. Ответ приводится дословно, без генерации текста и передачи запроса на сервер.</p>
      <details id="manual">
        <summary>База регламентов сети</summary>
        <div id="documents"></div>
      </details>
    </section>
    <noscript>Для фильтров, разбора звонков и поиска включите JavaScript в браузере.</noscript>
  </div>
