(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const form = byId('audit-form');
  const domain = byId('domain');
  const city = byId('city');
  const submit = byId('submit-audit');
  const status = byId('status');
  const report = byId('report');
  const pdf = byId('pdf');
  // The static public site uses the existing HTTPS gateway. Local preview mounts the API.
  const api = ['bolshoistore.ru', 'www.bolshoistore.ru'].includes(location.hostname)
    ? 'https://ubuntu-4gb-fsn1-1.tailfd62e5.ts.net:8443/api/geo' : '/api/geo';

  function element(tag, value, className) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (value !== undefined) node.textContent = value;
    return node;
  }
  function message(text, error = false) {
    status.classList.toggle('error', error);
    status.textContent = text;
  }
  function clear() {
    report.hidden = true;
    pdf.removeAttribute('href');
    pdf.removeAttribute('download');
    byId('scales').replaceChildren();
    byId('preview').textContent = '';
    message('');
  }
  function scale(title, score, axes, issues) {
    const pairs = Object.entries(axes);
    if (!Number.isInteger(score) || Array.isArray(axes) || pairs.length !== 5 ||
        !pairs.every(([label, n]) => label.trim() && Number.isInteger(n) && n >= 0 && n <= 20) ||
        pairs.reduce((sum, [,n]) => sum + n, 0) !== score ||
        !Array.isArray(issues) || !issues.every(item => typeof item === 'string')) throw Error();
    const section = element('section');
    const header = element('div', undefined, 'score-head');
    const number = element('b', score);
    number.append(element('small', ' / 100'));
    header.append(element('h3', title), number);
    section.append(header);
    for (const [label, value] of pairs) {
      const row = element('div', undefined, 'axis');
      const bar = element('progress');
      bar.max = 20;
      bar.value = value;
      bar.setAttribute('aria-label', label);
      row.append(element('span', label), bar, element('span', value + ' / 20'));
      section.append(row);
    }
    section.append(element('h4', 'Технические замечания'));
    if (issues.length) {
      const list = element('ul');
      for (const issue of issues) list.append(element('li', issue));
      section.append(list);
    } else section.append(element('p', 'Замечаний по этим критериям нет.'));
    return section;
  }
  function render(data, url, cityName) {
    if (typeof data.report_id !== 'string' || !/^[a-f0-9]{32}$/.test(data.report_id) ||
        typeof data.llms_preview !== 'string') throw Error();
    const seo = scale('SEO', data.seo_score, data.seo_axes, data.seo_issues);
    const geo = scale('GEO', data.score, data.axes, data.issues);
    byId('scales').replaceChildren(seo, geo);
    byId('source').textContent = [url, cityName, data.cached ? 'Результат из кэша' : 'SEO + GEO 2.0'].join(' · ');
    byId('preview').textContent = data.llms_preview || 'Для черновика не хватило данных на странице.';
    report.querySelector('details').open = false;
    pdf.download = 'audit.pdf';
    pdf.href = api + '/pdf/' + data.report_id;
    report.hidden = false;
    message('Проверка завершена. Оценки отражают технические признаки страницы.');
    if (status.getBoundingClientRect().top > innerHeight - 160) status.scrollIntoView({block:'start'});
  }
  function validDomain(value) {
    if (/[\s\\?#%@]/.test(value) || !/^(?:https?:\/\/)?[^/:]+\/?$/i.test(value)) return false;
    try {
      const host = new URL(value.includes('://') ? value : 'https://' + value).hostname;
      return host.length <= 253 && host.includes('.') && !/^[\d.]+$/.test(host)
        && host.split('.').every(label => /^[a-z\d](?:[a-z\d-]{0,61}[a-z\d])?$/i.test(label));
    } catch { return false; }
  }
  form.addEventListener('input', clear);
  form.querySelector('.example').addEventListener('click', () => {
    clear();
    domain.value = 'bolshoistore.ru';
    city.value = 'Екатеринбург';
    submit.focus();
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled) return;
    clear();
    const url = domain.value.trim();
    const cityName = city.value.trim();
    if (!validDomain(url)) {
      domain.focus();
      return message('Укажите публичный домен без пути и параметров, например example.ru.', true);
    }
    if (cityName.length < 2 || !/^[а-яё]+(?:[ -][а-яё]+)*$/i.test(cityName)) {
      city.focus();
      return message('Введите город кириллицей, например Нижний Новгород.', true);
    }
    if (location.protocol === 'file:') return message('Для проверки откройте сайт через локальный сервер с API.', true);
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 95000);
    const busy = active => {
      for (const input of form.elements) input.disabled = active;
      form.setAttribute('aria-busy', String(active));
      submit.querySelector('span').textContent = active ? 'Проверяем…' : 'Проверить сайт';
    };
    busy(true);
    message('Читаем главную страницу и служебные файлы. Подготовка PDF может занять до полутора минут.');
    form.dispatchEvent(new Event('audit:start', {bubbles:true}));
    try {
      const response = await fetch(api + '/audit', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({url, city:cityName}), signal:controller.signal, credentials:'omit'
      });
      if (!response.ok) {
        const errors = {
          400:'Домен недоступен для проверки. Уточните адрес публичного сайта.',
          422:'Проверьте адрес и название города.',
          429:'Исчерпан часовой лимит проверок. Повторите попытку позже.',
          502:'Не удалось получить главную страницу. Проверьте доступность сайта.',
          503:'Сервис временно недоступен. Повторите проверку через минуту.',
          504:'Сайт не ответил вовремя. Повторите проверку позже.'
        };
        return message(errors[response.status] || 'Сервис проверки не ответил корректно. Попробуйте позже.', true);
      }
      try {
        render(await response.json(), url, cityName);
        form.dispatchEvent(new Event('audit:done', {bubbles:true}));
      } catch (error) {
        if (controller.signal.aborted) throw error;
        message('Сервис вернул неполный отчёт SEO + GEO 2.0. Повторите проверку позже.', true);
      }
    } catch {
      message(controller.signal.aborted ? 'Время проверки истекло. Повторите попытку.' :
        'Не удалось подключиться к сервису аудита. Проверьте соединение и повторите попытку.', true);
    } finally {
      clearTimeout(timeout);
      busy(false);
    }
  });
})();
