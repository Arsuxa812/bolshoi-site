<div class="top">
    <span class="tag">Пример расчёта</span>
    <span class="pill">Демонстрация</span>
  </div>
  <h1>Соберите изделие на заказ</h1>
  <p class="sub">Выберите модель, кожу и детали. Демонстрационный расчёт остаётся в этом браузере.</p>

  <div class="sec-title">1. Изделие</div>
  <div class="grid" id="itemsGrid">
    <button class="opt active" data-name="Деловой портфель" data-price="85000"><span style="display:block" class="opt-name">Деловой портфель</span><span style="display:block" class="opt-meta">от 85 000 ₽</span></button>
    <button class="opt" data-name="Дорожная сумка" data-price="95000"><span style="display:block" class="opt-name">Дорожная сумка</span><span style="display:block" class="opt-meta">от 95 000 ₽</span></button>
    <button class="opt" data-name="Футляр для часов" data-price="72000"><span style="display:block" class="opt-name">Футляр для часов</span><span style="display:block" class="opt-meta">от 72 000 ₽</span></button>
    <button class="opt" data-name="Клатч / папка" data-price="68000"><span style="display:block" class="opt-name">Клатч / папка</span><span style="display:block" class="opt-meta">от 68 000 ₽</span></button>
  </div>

  <div class="sec-title">2. Кожа</div>
  <div class="chips" id="leatherChips">
    <button class="chip active" data-val="Итальянский буйвол (тиснение крокодил)" data-add="0">Итальянский буйвол</button>
    <button class="chip" data-val="Кожа страуса (экзотика)" data-add="18000">Кожа страуса (+18 000 ₽)</button>
    <button class="chip" data-val="Гладкая телячья кожа (Италия)" data-add="0">Гладкая Италия</button>
  </div>

  <div class="sec-title">3. Оттенок и фурнитура</div>
  <div class="chips" id="colorChips">
    <button class="chip active" data-val="Тёмный шоколад">Тёмный шоколад</button>
    <button class="chip" data-val="Графит / чёрный">Графит / чёрный</button>
    <button class="chip" data-val="Коньячный">Коньячный</button>
    <button class="chip" data-val="Винный бордо">Винный бордо</button>
  </div>

  <div class="sec-title">4. Инициалы / тиснение и контакт</div>
  <input class="field" id="inpMono" placeholder="Инициалы для тиснения или пожелания (необязательно)" />
  <input class="field" id="inpContact" placeholder="Ваш Телеграм или телефон для связи" />

  <div class="summary" id="summaryBox"></div>

  <div class="done-box" id="doneBox">
    <h2>Заявка сформирована</h2>
    <p style="font-size:14px;color:var(--muted)">Скопируйте сводку. Данные не отправляются.</p>
    <pre id="doneText"></pre>
    <button class="cta" style="width:100%" id="copyBtn">Скопировать заявку</button>
  </div>

  <footer><a href="vk-mini-apps.html">Мини-приложения ВКонтакте</a> · <a href="sxo-audit.html">Аудит конверсии</a></footer>
  <div class="dock">
    <div class="dock-in">
      <div>
        <div class="price-lbl">Ориентир</div>
        <div class="price-val" id="priceVal">от 85 000 ₽</div>
      </div>
      <button class="cta" data-cta id="submitBtn">Собрать заявку</button>
    </div>
  </div>

  <script>
    let item = { name: "Деловой портфель", price: 85000 };
    let leather = { val: "Итальянский буйвол (тиснение крокодил)", add: 0 };
    let color = "Тёмный шоколад";

    function fmt(n) { return "от " + new Intl.NumberFormat("ru-RU").format(n) + " ₽"; }

    function update() {
      const total = item.price + leather.add;
      document.getElementById("priceVal").textContent = fmt(total);
      document.getElementById("summaryBox").textContent =
        `Ваш выбор: ${item.name} · ${leather.val} · цвет «${color}». Цены условные. Заявка останется в браузере.`;
    }

    document.querySelectorAll("#itemsGrid .opt").forEach(b => {
      b.onclick = () => {
        document.querySelectorAll("#itemsGrid .opt").forEach(x => x.classList.remove("active"));
        b.classList.add("active");
        item = { name: b.dataset.name, price: Number(b.dataset.price) };
        update();
      };
    });
    document.querySelectorAll("#leatherChips .chip").forEach(b => {
      b.onclick = () => {
        document.querySelectorAll("#leatherChips .chip").forEach(x => x.classList.remove("active"));
        b.classList.add("active");
        leather = { val: b.dataset.val, add: Number(b.dataset.add) };
        update();
      };
    });
    document.querySelectorAll("#colorChips .chip").forEach(b => {
      b.onclick = () => {
        document.querySelectorAll("#colorChips .chip").forEach(x => x.classList.remove("active"));
        b.classList.add("active");
        color = b.dataset.val;
        update();
      };
    });

    document.getElementById("submitBtn").onclick = () => {
      const mono = document.getElementById("inpMono").value.trim() || "без тиснения";
      const contact = document.getElementById("inpContact").value.trim() || "не указан";
      const total = fmt(item.price + leather.add);
      const txt =
        `Заявка на индивидуальный пошив\n` +
        `Изделие: ${item.name}\n` +
        `Кожа: ${leather.val}\n` +
        `Цвет: ${color}\n` +
        `Тиснение / детали: ${mono}\n` +
        `Ориентир: ${total}\n` +
        `Контакт: ${contact}`;
      document.getElementById("doneText").textContent = txt;
      const box = document.getElementById("doneBox");
      box.style.display = "block";
      box.scrollIntoView({ behavior: "smooth" });
    };

    document.getElementById("copyBtn").onclick = async () => {
      try {
        await navigator.clipboard.writeText(document.getElementById("doneText").textContent);
        document.getElementById("copyBtn").textContent = "Скопировано";
      } catch {}
    };

    update();
  </script>
