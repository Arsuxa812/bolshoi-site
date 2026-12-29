(() => {
  'use strict';
  const get = name => document.getElementById('rv-' + name);
  const el = (tag, text) => {
    const node = document.createElement(tag);
    node.textContent = text;
    return node;
  };
  const n = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  const money = value => n.format(value) + ' ₽';
  const day = 86400000;
  const now = new Date();
  const today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  const iso = days => new Date(today - days * day).toISOString().slice(0, 10);
  const date = days => iso(days).split('-').reverse().join('.');
  const segments = {vip: 'VIP', sleep: 'Спящие', recent: 'Недавние'};
  const headers = ['Имя', 'Сумма', 'Последний заказ', 'Заказов', 'Товар'];
  const pageSize = 10;
  // Пример каждой покупки: дней назад, сумма, позиция.
  const examples = {
    print: [
      ['Елена Соколова', [124, 35700, 'Каталоги А4'], [216, 24300, 'Листовки']],
      ['Олег Панов', [36, 84000, 'Упаковка'], [197, 49000, 'Этикетки']],
      ['Марина Котова', [14, 18200, 'Меню на пружине']],
      ['Иван Фомин', [182, 42200, 'Календари'], [241, 39000, 'Буклеты']],
      ['Вера Чижова', [94, 19500, 'Бирки'], [144, 20800, 'Открытки']],
      ['Артём Быков', [65, 38000, 'Стикерпаки'], [178, 16500, 'Визитки']],
      ['Лев Петров', [173, 97000, 'Подарочные коробки']],
      ['Инна Карпова', [117, 23000, 'Папки для документов']],
      ['Борис Жуков', [82, 63000, 'Брошюры']],
      ['Анна Носова', [210, 15600, 'Бланки'], [308, 7100, 'Визитки']],
      ['Дарья Миронова', [15, 61500, 'Упаковка'], [86, 46000, 'Тираж листовок']],
      ['Кирилл Волков', [99, 37500, 'Блокноты'], [283, 38100, 'Календари']]
    ],
    service: [
      ['Максим Сергеев', [51, 12500, 'Замена масла'], [225, 14600, 'Диагностика']],
      ['Евгения Пермякова', [148, 30800, 'Замена колодок'], [317, 25900, 'Плановое ТО']],
      ['Ян Мартынов', [185, 75600, 'Ремонт подвески'], [214, 33400, 'Плановое ТО']],
      ['Лилия Гусева', [28, 14800, 'Шиномонтаж']],
      ['Тимофей Дроздов', [239, 63900, 'Замена сцепления']],
      ['Ирина Зорина', [106, 9700, 'Сход-развал'], [270, 11400, 'Замена масла']],
      ['Сергей Клюев', [68, 88700, 'Ремонт кузова'], [134, 79200, 'Замена фары']],
      ['Ксения Рогова', [83, 16300, 'Обслуживание кондиционера']],
      ['Владимир Краснов', [97, 27500, 'Плановое ТО'], [304, 12600, 'Шиномонтаж']],
      ['Денис Егоров', [195, 48400, 'Замена ремня ГРМ']]
    ]
  };
  function sample(key) {
    return examples[key].map(([name, ...orders]) => ({
      name, orders, count: orders.length, days: orders[0][0], product: orders[0][2],
      amount: orders.reduce((sum, order) => sum + order[1], 0)
    }));
  }

  function csvRows(source) {
    const data = source.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    const first = data.split('\n', 1)[0];
    const separator = first.includes(';') ? ';' : first.includes('\t') ? '\t' : ',';
    const rows = [];
    let row = [], field = '', quoted = false, closed = false;
    const invalid = () => new Error('Проверьте кавычки в записи ' + (rows.length + 1) + '.');
    for (let i = 0; i <= data.length; i++) {
      const c = data[i] ?? '\n';
      if (quoted) {
        if (c !== '"') field += c;
        else if (data[i + 1] === '"') { field += '"'; i++; }
        else { quoted = false; closed = true; }
      } else if (c === separator || c === '\n') {
        row.push(field.trim());
        field = '';
        closed = false;
        if (row.length > 100) throw new Error('В таблице больше 100 столбцов.');
        if (c === '\n') {
          if (row.some(Boolean)) rows.push(row);
          if (rows.length > 10001) throw new Error('В таблице больше 10 000 клиентов.');
          row = [];
        }
      } else if (c === '"') {
        if (closed || field.trim()) throw invalid();
        field = '';
        quoted = true;
      } else if (closed && !/\s/.test(c)) throw invalid();
      else field += c;
    }
    if (quoted) throw invalid();
    return rows;
  }

  function parseCSV(source) {
    const [head, ...rows] = csvRows(source);
    if (!rows.length) throw new Error('Нужны заголовки и хотя бы один клиент.');
    const keys = head.map(v => v.toLowerCase().replace(/[\s_-]/g, ''));
    const index = (...aliases) => keys.findIndex(v => aliases.includes(v));
    const name = index('имя', 'клиент', 'фио', 'name', 'client', 'customer', 'customername');
    const amount = index('сумма', 'суммазаказов', 'amount', 'total', 'totalspent', 'totalamount');
    const days = index('дней', 'days', 'daysinactive', 'dayssincelastpurchase', 'днейбеззаказа');
    const last = index('последнийзаказ', 'дата', 'последняяпокупка', 'датапокупки', 'датапоследнегозаказа', 'lastpurchase', 'lastorder', 'lastorderdate', 'lastpurchasedate');
    const count = index('заказов', 'покупок', 'orders', 'purchases', 'count');
    const product = index('товар', 'продукт', 'услуга', 'product', 'lastproduct');
    if (name < 0 || amount < 0 || (last < 0 && days < 0)) {
      throw new Error('Проверьте заголовки. Нужны «Имя», «Сумма», «Последний заказ» или «Дней».');
    }
    return rows.map((row, i) => {
      const error = msg => new Error('Запись ' + (i + 2) + '. ' + msg);
      if (row.length !== head.length) throw error('Число полей отличается от заголовка.');
      if (!row[name] || row[name].length > 160 || row[product]?.length > 200) throw error('Проверьте имя и название заказа.');
      const cost = row[amount].replace(/[\s₽]/g, '').replace(',', '.');
      const qty = row[count] || '1';
      if (!/^\d{1,10}(\.\d{1,2})?$/.test(cost)) throw error('Проверьте сумму в рублях.');
      if (!/^[1-9]\d{0,6}$/.test(qty)) throw error('Число заказов должно быть целым и положительным.');
      let age;
      if (row[last]) {
        const value = row[last].replace(/^(\d{2})\.(\d{2})\.(\d{4})$/, '$3-$2-$1');
        age = (today - Date.parse(value)) / day;
        if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || !Number.isInteger(age) || iso(age) !== value) {
          throw error('Проверьте дату последнего заказа.');
        }
      } else if (/^\d+$/.test(row[days])) age = Number(row[days]);
      if (!(age >= 0 && age <= 36500)) throw error('Укажите дату в прошлом или от 0 до 36 500 дней.');
      return {name: row[name], amount: Number(cost), days: age, count: Number(qty), product: row[product] || ''};
    });
  }

  function download(filename, rows) {
    const quote = value => {
      const text = String(value);
      const safe = /^[\s\p{Cf}\p{Cc}]*[=+@\-＝＋＠－]/u.test(text) ? "'" + text : text;
      return '"' + safe.replace(/"/g, '""') + '"';
    };
    const csv = rows.map(row => row.map(quote).join(';')).join('\r\n');
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob(['\uFEFF', csv], {type: 'text/csv;charset=utf-8'}));
    link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 5000);
  }
  let people = sample('print'), selected = [], filter = 'all', page = 0, active;
  const filters = [...get('segments').querySelectorAll('button')];

  function openPanel(person) {
    active = person;
    get('person').textContent = person.name;
    get('reason').textContent = ({
      vip: 'VIP. Порог достигнут, автоотправка заблокирована. Только личный контакт.',
      recent: 'Недавние. Перерыв короче заданного порога. Уточните впечатления от заказа.',
      sleep: 'Спящие. Порог перерыва достигнут. Можно обсудить повторный заказ.'
    })[person.segment];
    const summary = person.count + ' зак. на ' + money(person.amount) + ' · средний чек ' + money(person.amount / person.count);
    get('history-note').textContent = summary + (person.orders ? '' : '. В файле указана только дата последнего заказа.');
    const orders = person.orders || [[person.days, person.count === 1 ? person.amount : null, person.product]];
    get('history').replaceChildren(...orders.map(([days, value, product]) => {
      const row = el('li', '');
      row.append(el('span', date(days)), el('span', product || 'Последний заказ'), el('span', value === null ? '' : money(value)));
      return row;
    }));
    get('draft').value = person.draft ?? ({
      vip: 'Здравствуйте! Подскажите, всё ли вас устроило в прошлый раз? Буду признателен, если расскажете, что нам стоит учесть при следующем заказе.',
      recent: 'Добрый день! Спасибо за недавний заказ. Подскажите, всё ли прошло так, как вы ожидали?',
      sleep: 'Здравствуйте! Ранее вы оформляли у нас заказ. Подскажите, планируете ли вы повторный заказ в ближайшее время?'
    })[person.segment];
    get('copied').textContent = '';
    get('panel').showModal();
  }
  get('draft').oninput = () => {
    active.draft = get('draft').value;
    get('copied').textContent = '';
  };
  get('copy').onclick = async () => {
    const draft = get('draft');
    const status = get('copied');
    if (!draft.value.trim()) { status.textContent = 'Введите текст сообщения.'; return; }
    try {
      await navigator.clipboard.writeText(draft.value);
      status.textContent = 'Текст скопирован.';
    } catch {
      draft.select();
      status.textContent = 'Скопируйте выделенный текст вручную.';
    }
  };

  function showRows() {
    const start = page * pageSize;
    const visible = selected.slice(start, start + pageSize);
    const rows = visible.map(person => {
      const tr = document.createElement('tr');
      const name = el('button', person.name);
      name.setAttribute('aria-haspopup', 'dialog');
      const client = document.createElement('td');
      client.append(name);
      const order = el('td', person.product || 'Заказ');
      order.append(el('small', date(person.days)));
      const status = el('td', segments[person.segment]);
      status.className = 'rv-' + person.segment;
      if (person.segment === 'vip') status.append(el('small', 'Только лично'));
      tr.append(client, order, el('td', person.days), el('td', person.count), el('td', money(person.amount)), status);
      tr.onclick = () => { name.focus({preventScroll: true}); openPanel(person); };
      return tr;
    });
    if (!rows.length) {
      const empty = el('td', 'В сегменте нет клиентов. Измените пороги или выберите другой сегмент.');
      empty.colSpan = 6;
      const tr = document.createElement('tr');
      tr.append(empty);
      rows.push(tr);
    }
    get('rows').replaceChildren(...rows);
    get('prev').disabled = page === 0;
    get('next').disabled = start + pageSize >= selected.length;
    get('export').disabled = selected.length === 0;
    get('count').textContent = selected.length ? (start + 1) + '-' + (start + visible.length) + ' из ' + selected.length : '0 клиентов';
  }
  function calculate() {
    const vip = get('vip').valueAsNumber, days = get('days').valueAsNumber, rate = get('rate').valueAsNumber;
    get('vip-value').textContent = money(vip);
    get('days-value').textContent = days + ' дн.';
    get('rate-value').textContent = rate + '%';
    const counts = {all: people.length, vip: 0, recent: 0, sleep: 0};
    let potential = 0;
    for (const person of people) {
      person.segment = person.amount >= vip ? 'vip' : person.days >= days ? 'sleep' : 'recent';
      counts[person.segment]++;
      if (person.segment === 'sleep') potential += person.amount / person.count;
    }
    filters.forEach(button => {
      const key = button.dataset.filter;
      button.setAttribute('aria-pressed', String(key === filter));
      button.querySelector('span').textContent = counts[key];
    });
    selected = filter === 'all' ? people : people.filter(person => person.segment === filter);
    get('sum').textContent = money(Math.round(potential * rate / 100));
    get('formula').textContent = money(potential) + ' × ' + rate + '%';
    page = 0;
    showRows();
  }
  filters.forEach(button => {
    button.onclick = () => { filter = button.dataset.filter; calculate(); };
  });
  for (const key of ['vip', 'days', 'rate']) get(key).oninput = calculate;
  function changePage(step) {
    page += step;
    showRows();
    get('segments').scrollIntoView({block: 'start'});
  }
  get('prev').onclick = () => changePage(-1);
  get('next').onclick = () => changePage(1);
  get('export').onclick = () => download('clients-' + filter + '.csv', [
    [...headers, 'Сегмент', 'Автоотправка'],
    ...selected.map(p => [p.name, String(p.amount).replace('.', ','), iso(p.days), p.count, p.product, segments[p.segment],
      p.segment === 'vip' ? 'Заблокирована' : 'Отключена'])
  ]);
  get('template').onclick = () => download('template.csv', [headers, ['Анна', 45000, iso(103), 2, 'Печать буклетов']]);

  function load(data, fileName) {
    people = data;
    active = null;
    get('draft').value = '';
    for (const field of ['person', 'history-note', 'history']) get(field).replaceChildren();
    filter = 'all';
    get('own').hidden = !fileName;
    if (fileName) get('source').value = 'own';
    get('note').textContent = fileName ? 'Файл «' + fileName + '». Загружено клиентов: ' + data.length + '.' : '';
    calculate();
  }
  get('source').onchange = () => load(sample(get('source').value));
  get('import').onclick = () => get('file').click();
  get('file').onchange = async () => {
    const file = get('file').files[0];
    if (!file) return;
    get('file').value = '';
    get('import').disabled = get('source').disabled = true;
    try {
      if (file.size > 2 * 1024 * 1024) throw new Error('Файл больше 2 МБ.');
      const text = await file.text();
      if (text.includes('\uFFFD') || text.includes('\0')) throw new Error('Сохраните файл в UTF-8.');
      load(parseCSV(text), file.name);
    } catch (error) {
      get('note').textContent = 'Данные не изменены. ' + (error instanceof DOMException ? 'Не удалось прочитать файл.' : error.message);
    } finally {
      get('import').disabled = get('source').disabled = false;
    }
  };
  calculate();
})();
