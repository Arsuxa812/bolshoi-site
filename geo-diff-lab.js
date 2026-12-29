(() => {
  'use strict';
  const root = document.querySelector('.diff');
  const get = selector => root.querySelector(selector);
  const fields = [...root.querySelectorAll('input[type="checkbox"]')];
  const presets = [...root.querySelectorAll('[data-preset]')];
  const files = [...root.querySelectorAll('[data-file]')];
  const page = 'https://catalog.example/gifts';
  const botNames = ['OAI-SearchBot', 'GPTBot', 'PerplexityBot', 'ClaudeBot', 'Google-Extended', 'YandexBot'];
  const labels = {
    SEO: ['Мета-теги и H1', 'Индексация и canonical', 'Скорость и HTTPS', 'Мобильность, alt и OpenGraph', 'Контент и аналитика'],
    GEO: ['Доступ по правилам сайта', 'Навигатор для моделей', 'Разметка данных', 'Коммерческие факты', 'Проверяемость и доверие']
  };
  let file = 'html';

  function example({ headings, price, faq, robots, guide }) {
    const organization = { '@type': 'Organization', name: 'Мастерская подарков' };
    const question = 'Можно заказать пробный образец?';
    const answer = 'Да, один образец до запуска тиража.';
    const service = {
      '@type': 'Service', name: 'Подарки с логотипом',
      provider: organization,
      description: 'Нанесение логотипа и сборка подарочных наборов для компаний.'
    };
    if (headings) service.areaServed = 'Екатеринбург';
    if (price) service.offers = {
      '@type': 'AggregateOffer', lowPrice: 2400, highPrice: 4800, priceCurrency: 'RUB'
    };
    const schema = {
      '@context': 'https://schema.org',
      '@graph': faq ? [service, {
        '@type': 'FAQPage',
        mainEntity: [{
          '@type': 'Question', name: question,
          acceptedAnswer: { '@type': 'Answer', text: answer }
        }]
      }] : [organization]
    };
    const html = [
      ['<title>Корпоративные подарки с логотипом</title>'],
      [headings
        ? '<meta name="description" content="Сборка корпоративных наборов с логотипом в Екатеринбурге. Срок производства от 7 дней.">'
        : '<meta name="description" content="">', headings],
      ['<h1>Корпоративные подарки</h1>'],
      [headings ? '<h2>Изготовление за 7 дней</h2>' : '<h2>Почему выбирают нас</h2>', headings],
      [headings ? '<p>Самовывоз: Екатеринбург</p>' : '<p>Доставка по договорённости</p>', headings],
      [price ? '<p>Набор от 2 400 до 4 800 ₽</p>' : '<p>Стоимость по запросу</p>', price],
      ['<p>Примеры наборов за 5 лет работы</p>'],
      ['<p>Связь: order@catalog.example</p>'],
      ...(faq ? [
        ['<details>', true], [`  <summary>${question}</summary>`, true],
        [`  <p>${answer}</p>`, true], ['</details>', true]
      ] : [['<!-- Раздел вопросов отсутствует -->', false]])
    ];
    const rules = botNames.slice(0, 3).map(name => [`User-agent: ${name}`]);
    rules.push([robots ? 'Allow: /' : 'Disallow: /gifts', robots], [''], ['User-agent: *'], ['Allow: /']);
    const guideText = guide
      ? ['# Мастерская подарков', '> Наборы для компаний с нанесением логотипа.', '', '## Каталог', `- [Корпоративные подарки](${page})`]
      : [];
    return {
      html, robots: rules, guide: guideText.map(line => [line, true]),
      schema: JSON.stringify(schema, null, 2).split('\n').map(line => [
        line, /"@type": "(Organization|Service|FAQPage)"/.test(line) ? faq : undefined
      ])
    };
  }

  const text = lines => lines.map(([line]) => line).join('\n');

  // Разбор только четырёх фрагментов из example(), без загрузки внешних страниц.
  function inspect(source) {
    const doc = new DOMParser().parseFromString(text(source.html), 'text/html');
    const body = doc.body.textContent;
    const faq = doc.querySelector('summary');
    const facts = [
      ['Цена', body.match(/от [\d ]+ до [\d ]+ ₽/)?.[0]],
      ['Город', body.match(/Екатеринбург/)?.[0]],
      ['Срок', body.match(/\d+ дней/)?.[0]],
      ['Контакт', body.match(/[\w.-]+@[\w.-]+/)?.[0]],
      ['FAQ', faq?.textContent]
    ];
    const count = facts.filter(([, value]) => value).length;
    const graph = JSON.parse(text(source.schema))['@graph'];
    const types = graph.map(item => item['@type']);
    const complete = graph.filter(item => {
      if (item['@type'] === 'Organization') return item.name && item.url;
      if (item['@type'] === 'Service') return item.name && item.provider.name && item.description;
      return item.mainEntity.some(q => q.name === faq?.textContent &&
        q.acceptedAnswer.text === faq.nextElementSibling.textContent);
    }).length;
    const groups = text(source.robots).split('\n\n');
    const allowed = botNames.filter(name => {
      const group = groups.find(block => block.split('\n').includes('User-agent: ' + name)) ?? groups[1];
      return !group.includes('Disallow: /gifts');
    });
    const guide = text(source.guide);
    const guideScore = [/^# \S/m, /^> \S/m, /^## \S/m, /^- \[.+\]\(https:\/\/.+\)/m]
      .filter(pattern => pattern.test(guide)).length * 5;
    const description = doc.querySelector('meta[name=description]').content;
    // Постоянные параметры шаблона перечислены в разделе методики.
    const scores = {
      SEO: [13 + (description.length >= 70 ? 7 : 0), 20, 16, 17, 20],
      GEO: [Math.round(20 * allowed.length / botNames.length), guideScore,
        complete >= 2 ? 20 : complete ? 16 : 10, count * 4, 8]
    };
    return { facts, types, count, allowed, scores };
  }

  function node(tag, value) {
    const element = document.createElement(tag);
    if (value !== undefined) element.textContent = value;
    return element;
  }

  function showFile(source, state) {
    files.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.file === file)));
    const code = get('#diff-code');
    code.replaceChildren();
    for (const [line, change] of source[file]) {
      const row = node('span');
      if (change !== undefined) row.className = change ? 'added' : 'removed';
      row.append(node('b', change === undefined ? '' : change ? '+' : '−'), node('span', line));
      code.append(row);
    }
    if (!source[file].length) code.textContent = '  404  /llms.txt';
    code.parentElement.scrollTop = 0;
    const hints = {
      html: [
        !state.headings && 'В H2 нет срока, в тексте нет города.',
        !state.price && 'Цену нельзя извлечь из фразы «по запросу».',
        !state.faq && 'Нет ответов на вопросы о заказе.'
      ].filter(Boolean).join(' ') || 'Город, срок, цены и условия заказа доступны в тексте страницы.',
      robots: state.robots ? 'Путь /gifts открыт для всех шести агентов.' :
        'Запрет на /gifts относится к трём агентам в первой группе. Общее разрешение его не отменяет.',
      schema: state.faq ? 'Service описывает услугу и поставщика. Вопрос и ответ в FAQPage совпадают с видимым текстом.' :
        'У Organization отсутствует URL. В разметке нет описания услуги и ответов на вопросы.',
      guide: state.guide ? 'Заголовок, описание и раздел со ссылкой на каталог доступны в llms.txt.' :
        'Файл отсутствует. В нём можно разместить короткое описание и прямую ссылку на каталог.'
    };
    get('#diff-note').textContent = hints[file];
  }

  const total = values => values.reduce((sum, item) => sum + item, 0);
  const baseline = inspect(example({})).scores;
  function showReport({ facts, types, count, allowed, scores }) {
    const access = get('#diff-access');
    const open = allowed.includes('OAI-SearchBot');
    access.classList.toggle('allowed', open);
    access.textContent = open
      ? 'OAI-SearchBot может прочитать /gifts. Доступ открыт для 6 из 6 агентов.'
      : 'Для OAI-SearchBot путь /gifts закрыт. Ниже показан разбор локальной копии.';
    get('#diff-count').textContent = `${count} из 5 фактов`;
    const list = get('#diff-facts');
    list.replaceChildren();
    for (const [label, value] of [...facts, ['Schema.org', types.join(' + ')]]) {
      const item = node('dd', value || 'Не найдено');
      if (!value) item.className = 'absent';
      list.append(node('dt', label), item);
    }
    const axes = get('#diff-axes');
    axes.replaceChildren();
    for (const [key, values] of Object.entries(scores)) {
      const start = total(baseline[key]);
      const current = total(values);
      get('#diff-' + key.toLowerCase()).textContent = current === start ? String(current) : `${start} → ${current}`;
      const section = node('section');
      section.append(node('h3', key));
      values.forEach((value, index) => {
        const row = node('div');
        row.className = 'diff-axis';
        const meter = node('i');
        meter.style.setProperty('--level', value * 5 + '%');
        row.append(labels[key][index], node('span', value + '/20'), meter);
        section.append(row);
      });
      axes.append(section);
    }
  }

  function render() {
    const state = Object.fromEntries(fields.map(input => [input.name, input.checked]));
    presets.forEach(button => {
      const selected = fields.every(input => input.checked === (button.dataset.preset === 'after'));
      button.setAttribute('aria-pressed', String(selected));
    });
    const source = example(state);
    showFile(source, state);
    showReport(inspect(source));
  }
  presets.forEach(button => button.addEventListener('click', () => {
    fields.forEach(input => { input.checked = button.dataset.preset === 'after'; });
    render();
  }));
  files.forEach(button => button.addEventListener('click', () => {
    file = button.dataset.file;
    render();
  }));
  fields.forEach(input => input.addEventListener('change', () => {
    file = ({ faq: 'schema', guide: 'guide', robots: 'robots' })[input.name] || 'html';
    render();
  }));
  render();
})();
