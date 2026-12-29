(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const el = (tag, text, style) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (style) node.className = style;
    return node;
  };
  const decimal = new Intl.NumberFormat('ru-RU', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const money = n => n.toLocaleString('ru-RU') + ' ₽';

  function totals(target, metrics) {
    byId(target).replaceChildren(...metrics.map(([title, amount]) => {
      const field = el('div');
      field.append(el('small', title), el('strong', amount));
      return field;
    }));
  }

  function choices(target, items, build, select, initial = 0) {
    const box = byId(target);
    function activate(index) {
      buttons.forEach((b, n) => b.setAttribute('aria-pressed', String(n === index)));
      select(items[index], index);
    }
    const buttons = items.map((item, index) => {
      const button = el('button');
      build(button, item, index);
      button.addEventListener('click', () => activate(index));
      return button;
    });
    box.replaceChildren(...buttons);
    activate(initial);
  }

  const tabs = [...document.querySelectorAll('.ops [role=tab]')];
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => {
      for (const t of tabs) {
        const active = tab === t;
        t.setAttribute('aria-selected', String(active));
        t.tabIndex = active ? 0 : -1;
        byId(t.getAttribute('aria-controls')).hidden = !active;
      }
    });
    tab.addEventListener('keydown', event => {
      const next = { ArrowRight: i+1, ArrowLeft: i-1, Home: 0, End: tabs.length-1 }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      const dest = tabs[(next+tabs.length) % tabs.length];
      dest.focus();
      dest.click();
    });
  });

  // One review per affected order. Shift boundaries follow the handoff time.
  const shifts = [
    ['Московская', 'День', 126, [
      ['12:46', '4105', 'Кухня', 'Роллы разваливались, рис был сухой.']
    ]],
    ['Московская', 'Вечер', 98, [
      ['18:04', '4234', 'Сборка', 'В заказе на троих оказался один комплект палочек.'],
      ['18:52', '4256', 'Сборка', 'В чеке два соуса, в пакете только один.'],
      ['19:10', '4263', 'Сборка', 'Не положили имбирь и васаби.'],
      ['21:25', '4312', 'Доставка', 'Курьер приехал на полчаса позже.']
    ]],
    ['Ленина', 'День', 112, []],
    ['Ленина', 'Вечер', 134, [
      ['17:19', '5162', 'Сервис', 'Долго не могли подтвердить время выдачи.'],
      ['18:50', '5198', 'Доставка', 'Заказ задержали на 40 минут, никто не позвонил.']
    ]],
    ['Малышева', 'День', 89, [
      ['11:55', '6016', 'Кухня', 'Рис в роллах оказался недоваренным.'],
      ['13:37', '6043', 'Кухня', 'Роллы не держали форму.']
    ]],
    ['Малышева', 'Вечер', 105, [
      ['20:55', '6172', 'Сборка', 'Вместо орехового соуса положили соевый.']
    ]]
  ].map(([branch, slot, orders, issues]) => ({
    branch, slot, orders, issues, rate: 100 * issues.length / orders
  })).sort((a,b) => b.rate - a.rate);

  function aggregate(rows) {
    const orders = rows.reduce((sum, row) => sum + row.orders, 0);
    const complaints = rows.reduce((sum, row) => sum + row.issues.length, 0);
    return { orders, complaints, rate: 100 * complaints / orders };
  }
  const network = aggregate(shifts);
  byId('network-rate').textContent = 'Красным выделены смены выше среднего по сети (' + decimal.format(network.rate) + '%). ';
  const branch = byId('branch');
  const slot = byId('slot');
  for (const name of new Set(shifts.map(shift => shift.branch))) branch.add(new Option(name, name));
  branch.addEventListener('change', radar);
  slot.addEventListener('change', radar);

  function shiftDetails(shift) {
    const { branch, slot, issues, rate } = shift;
    const hours = slot === 'День' ? '10:00 - 17:00' : '17:00 - 23:00';
    const other = shifts.find(s => s.branch === branch && s.slot !== slot);
    const delta = rate - other.rate;
    const panel = byId('shift-info');
    panel.replaceChildren(el('span', hours, 'ops-stamp'), el('h3', branch + ' · ' + slot),
      el('p', 'Доля жалоб ' + decimal.format(rate) + '%. ' + other.slot + ' на этой точке: ' +
        decimal.format(other.rate) + '%. Разница ' + (delta > 0 ? '+' : '') + decimal.format(delta) + ' п. п.'));
    if (!issues.length) panel.append(el('p', 'Жалоб на заказы этой смены нет.'));
    const counts = new Map();
    for (const [time, order, topic, text] of issues) {
      counts.set(topic, (counts.get(topic) || 0) + 1);
      const item = el('div', undefined, 'ops-item');
      item.append(el('small', time + ' · №' + order + ' · ' + topic), el('div', '«' + text + '»'));
      panel.append(item);
    }
    for (const [topic, count] of counts) {
      if (count > 1) panel.children[2].after(el('p', topic + ' · ' + count + ' из ' + issues.length + ' жалоб', 'alert'));
    }
  }

  function radar() {
    const rows = shifts.filter(s => (!branch.value || branch.value === s.branch) && (!slot.value || slot.value === s.slot));
    const {orders, complaints, rate} = aggregate(rows);
    totals('radar-totals', [['Заказы', orders], ['Жалобы', complaints], ['Доля жалоб', decimal.format(rate) + '%']]);
    choices('shifts', rows, (button, shift) => {
      button.className = 'ops-cols';
      const name = el('span');
      name.append(el('b', shift.branch), el('small', shift.slot));
      const meter = el('span', undefined, 'ops-rate' + (shift.rate > network.rate ? ' alert' : ''));
      const bar = el('i');
      const fill = el('b');
      fill.style.width = (100 * shift.rate / shifts[0].rate) + '%';
      bar.append(fill);
      meter.append(bar, el('span', decimal.format(shift.rate) + '%'));
      button.append(name, el('span', shift.orders), el('span', shift.issues.length), meter);
      button.setAttribute('aria-label', shift.branch + ', ' + shift.slot + '. Заказов ' + shift.orders +
        ', жалоб ' + shift.issues.length + ', доля ' + decimal.format(shift.rate) + '%.');
    }, shiftDetails);
  }
  radar();

  const criteria = ['Приветствие', 'Проверка заказа', 'Реакция на жалобу', 'Проверка срока', 'Следующий шаг'];
  const calls = [
    {
      id: '4312', time: '21:10', operator: 'Мария', topic: 'Задержка доставки', value: 2240, cancelled: false,
      guest: 'Заказ задерживается. Когда я его получу?',
      lines: [
        ['00:01', 'Добрый вечер, служба доставки, Мария.'],
        ['00:11', 'Подскажите номер заказа. Да, вижу адрес на Московской.'],
        ['00:22', 'Понимаю, что пришлось ждать. Извините за задержку.'],
        ['00:41', 'Курьер подтвердил, что будет у вас к 21:25.'],
        ['00:48', 'Проверю статус в 21:25. Если заказ не придёт, сама вам перезвоню.']
      ]
    },
    {
      id: '5207', time: '19:42', operator: 'Илья', topic: 'Время самовывоза', value: 3180, cancelled: true,
      guest: 'Жду у стойки уже двадцать минут. Когда можно забрать заказ?',
      lines: [
        ['00:02', 'Добрый вечер, вас слушает Илья.'],
        ['00:08', 'Вижу ваш заказ номер 5207.'],
        ['00:13', 'Сейчас у всех так.', 'Извините, что вам пришлось ждать у стойки.'],
        ['00:18', 'Думаю, минут пять, может, десять.', 'Уточню готовность на кухне и назову точное время.'],
        ['00:26', 'Тогда решайте сами.', 'Могу уточнить время у кухни сейчас или оформить отмену.']
      ]
    },
    {
      id: '6109', time: '17:24', operator: 'Анна', topic: 'Замена позиции', value: 1590, cancelled: true,
      guest: 'Мне сообщили, что роллов нет. Сколько займёт замена?',
      lines: [
        ['00:01', 'Здравствуйте, служба доставки, Анна.'],
        ['00:10', 'Можете продиктовать номер? Заказ 6109, всё верно.'],
        ['00:23', 'Сожалею, что пришлось менять ваш заказ.'],
        ['00:38', 'Кухня подтвердила, что замена займёт 25 минут.'],
        ['00:45', 'Больше ничего предложить не могу.', 'Можем убрать эту позицию и сохранить исходное время доставки. Как вам удобнее?']
      ]
    }
  ].sort((a,b) => b.time.localeCompare(a.time));

  const cancelled = calls.filter(c => c.cancelled);
  totals('call-totals', [['Звонки', calls.length], ['Отмены', cancelled.length],
    ['Потери', money(cancelled.reduce((sum,c) => sum + c.value, 0))]]);
  choices('call-list', calls, (button, c) => {
    button.append(el('span', c.time + ' · №' + c.id, 'ops-stamp'), el('b', c.topic),
      el('small', c.cancelled ? 'Отмена' : 'Доставлен'));
  }, c => {
    const failed = c.lines.filter(line => line[2]).length;
    byId('check-title').textContent = 'Чек-лист · ' + c.operator + ' · ' + (criteria.length - failed) + ' / ' + criteria.length;
    choices('checklist', c.lines, (button, [time, , remedy], index) => {
      button.append(el('span', time, 'ops-stamp'), el('span', criteria[index]),
        el('small', remedy ? 'Пропуск' : 'Да', remedy ? 'alert' : ''));
    }, ([time, phrase, remedy], index) => {
      const panel = byId('excerpt');
      panel.replaceChildren(el('span', 'Заказ №' + c.id + ' · ' + money(c.value), 'ops-stamp'),
        el('h3', 'Потери по звонку ' + money(c.cancelled ? c.value : 0)),
        el('small', 'Гость'), el('p', '«' + c.guest + '»'),
        el('small', time + ' · ' + c.operator), el('p', '«' + phrase + '»'),
        el('small', criteria[index] + (remedy ? ' · Рекомендуемая реплика' : ' · Выполнено')),
        el('p', remedy ? '«' + remedy + '»' : 'Реплика соответствует стандарту сети.'));
    }, Math.max(0, c.lines.findIndex(line => line[2])));
  }, calls.findIndex(c => c.cancelled));

  const docs = [
    {
      id: 'portion', title: 'Технологическая карта 01 · § 1.2. Филадельфия',
      example: 'Сколько риса в порции Филадельфии?',
      text: 'На порцию ролла «Филадельфия» идёт 120 г готового риса. Выход порции 240 г, 8 кусочков.',
      topic: /^(филадельф)/,
      terms: /^(ролл|рис|вес|весит|грамм|кус|выход|порци|штук|норм|клад|добав|готов|идет)/
    },
    {
      id: 'packing', title: 'Стандарт 02 · § 2.1. Комплектация заказа',
      example: 'Что проверить перед выдачей курьеру?',
      text: 'Перед выдачей сверьте позиции и соусы с чеком, отметьте сборщика и заклейте пакет контрольной лентой.',
      topic: /^(упак|запак|выда|отда|переда|комплект|сборк|пакет|закле|собра)/,
      terms: /^(провер|свер|курьер|заказ|достав|чек|лент|контрол|сборщи|соус|позици)/
    },
    {
      id: 'delay', title: 'Регламент 03 · § 3.2. Задержка доставки',
      example: 'Курьер опаздывает. Что сказать гостю?',
      text: 'Если заказ опаздывает, уточните прогноз у курьера. Позвоните гостю, сообщите подтверждённый срок или согласуйте время следующего звонка.',
      topic: /^(опазд|опозд|задерж|поздно|запазд)/,
      terms: /^(достав|срок|курьер|заказ|гост|клиент|сказ|говор|сообщ|ответ|отвеч|звон|позвон|перезвон|врем|уточн|прогноз|оповест|едет|приеха|привез|связ|соглас|предупред|информ)/
    },
    {
      id: 'absence', title: 'Стандарт 04 · § 4.3. Замена сотрудника',
      example: 'Повар не вышел на смену. Что делать?',
      text: 'Если повар не вышел, сообщите управляющему, вызовите сотрудника из резерва и пересмотрите доступную нагрузку кухни.',
      topic: /^(невыход|замен|отсутств|выш|вый|выход|приш|прид|боле|забол|резерв|подмен)/,
      terms: /^(повар|смен|кухн|сотрудни|управляющ|персонал|вызва|звон|позвон|сообщ|уведом|предупред|франчайзи|нет$|нагруз)/
    }
  ];
  const filler = new Set(('как сколько есть ли чем что мне нужна нужно надо можно ' +
    'сделать делать делаем действовать поступить какой какие какая если без или это когда куда кого кому кто где ' +
    'чтобы подскажите скажите пожалуйста ваш вас нам наш него меня правила регламент порядок действия по перед ' +
    'про при во на из за об от до для не ни то еще да только а о и в к у с я').split(' '));

  // Abstain on unknown words or ambiguous matches instead of guessing at absent policy.
  function retrieve(question) {
    const words = (question.toLowerCase().replaceAll('ё', 'е').match(/[а-яa-z0-9]+/g) || [])
      .filter(word => !filler.has(word));
    const hits = docs.filter(doc => words.some(w => doc.topic.test(w)) &&
      words.every(w => doc.topic.test(w) || doc.terms.test(w)) &&
      (doc.id !== 'absence' || words.some(w => w.startsWith('повар'))));
    return hits.length === 1 ? hits[0] : null;
  }

  const query = byId('query');
  const manual = byId('manual');
  const result = byId('answer');
  function search() {
    const value = query.value.trim();
    const doc = retrieve(value);
    if (!doc) {
      result.replaceChildren(el('p', value ?
        'В базе нет однозначного ответа. Уточните вопрос или обратитесь к управляющему.' :
        'Введите вопрос или выберите пример выше.'));
      return;
    }
    const link = el('a', doc.title);
    link.href = '#' + doc.id;
    link.addEventListener('click', () => {
      manual.open = true;
      byId(doc.id).focus({preventScroll:true});
    });
    result.replaceChildren(el('small', 'Выдержка из регламента'), el('p', doc.text), link);
  }
  for (const doc of docs) {
    const example = el('button', doc.example);
    example.addEventListener('click', () => {
      query.value = doc.example;
      search();
      query.focus();
    });
    byId('examples').append(example);
    const section = el('div');
    section.id = doc.id;
    section.tabIndex = -1;
    section.append(el('h3', doc.title), el('p', doc.text));
    byId('documents').append(section);
  }
  query.addEventListener('input', search);
  search();
  if (docs.some(doc => '#' + doc.id === location.hash)) {
    byId('rules-tab').click();
    manual.open = true;
    byId(location.hash.slice(1)).focus();
  }
})();
