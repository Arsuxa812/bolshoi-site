<header><a href="./revival.html">← К базе клиентов</a><a href="./kp.html">Услуги студии ↗</a></header>
<h1>Как вернуть клиента в салон</h1>
<p>Выберите историю и решите, как продолжить разговор. Все реплики вымышлены, отправка отключена.</p>
<nav aria-label="История клиента">
<button>01 · Постоянный</button><button>02 · Спящий</button><button>03 · Особый</button>
</nav>
<main>
<section>
<div class="row"><h2 id="name"></h2><button id="reset">Сначала ↺</button></div>
<small id="history"></small>
<div id="chat" role="log" aria-label="Переписка" tabindex="0"></div>
<div id="choices"></div>
</section>
<aside aria-live="polite">
<small>Карточка клиента</small>
<div id="status"></div><p id="note"></p>
<p id="details"></p>
</aside>
</main>
<footer>В любой момент можно начать заново или выбрать другую историю.<p><a href="vk-mini-apps.html">Мини-приложения ВКонтакте</a> · <a href="sxo-audit.html">Аудит конверсии</a></p></footer>
<script>
"use strict";
const stories = [
  ["Анна","Стрижка у Ирины · 7 недель назад","regular"],
  ["Михаил","Мужская стрижка · 9 месяцев назад","sleeping"],
  ["Елена","Личное сопровождение владельцем","private"]
];
const steps = {
  regular:{
    lines:[["Администратор","Здравствуйте, Анна! Как держится форма после стрижки у Ирины?"],["Анна","Добрый день! Уже пора подровнять, но в будни не успеваю."]],
    status:"Нужен выходной",note:"У Ирины есть два окна в воскресенье.",details:"Предложите время с учётом графика Анны.",
    options:[["Предложить воскресенье","weekend"],["Уточнить пожелания","ask"]]
  },
  ask:{
    lines:[["Администратор","В выходные удобнее утром или после обеда?"],["Анна","Лучше после обеда, до двух я на занятиях."]],
    status:"После двух",note:"Утреннее окно не подходит.",details:"У Ирины свободно в воскресенье в 16:00.",
    options:[["Предложить 16:00","afternoon"]]
  },
  weekend:{
    lines:[["Администратор","В воскресенье Ирина свободна в 11:00 и в 16:00. Как вам удобнее?"],["Анна","В четыре подойдёт. Только хочу сохранить длину."]],
    status:"Выбрано 16:00",note:"Нужно подтверждение мастера.",details:"Передайте Ирине время и пожелание сохранить длину.",options:[["Передать Ирине","handoff"]]
  },
  afternoon:{
    lines:[["Администратор","Есть воскресенье в 16:00. Подойдёт?"],["Анна","Да, спасибо! Длину хотела бы оставить."]],
    status:"Выбрано 16:00",note:"Время согласовано с Анной.",details:"Сохранить длину, подровнять кончики.",options:[["Передать Ирине","handoff"]]
  },
  handoff:{
    lines:[["Ирина","Анна, добрый день! Записала вас на воскресенье, 16:00. Длину оставим, подровняем кончики."]],
    status:"Запись подтверждена",note:"Мастер принял диалог и подтвердил время.",details:"Ирина · воскресенье · 16:00. Визит ещё не состоялся."
  },
  sleeping:{
    lines:[["Администратор","Добрый день, Михаил! Вы раньше стриглись у Олега. Ещё актуально подобрать время?"],["Михаил","Здравствуйте! Теперь живу на другом конце Москвы. Вы всё там же?"]],
    status:"Изменился адрес",note:"Михаил давно не был в салоне. Сначала уточним, удобно ли ему добираться.",details:"По четвергам Олег принимает у метро «Сокол».",
    options:[["Рассказать о новом филиале","branch"],["Если клиент откажется","stop"]]
  },
  branch:{
    lines:[["Администратор","По четвергам Олег принимает ещё и у метро «Сокол». Это ближе к вам?"],["Михаил","Да, от дома пять минут! Есть что-нибудь после семи?"]],
    status:"Интерес вернулся",note:"Подходит филиал у метро «Сокол».",details:"Ближайшее свободное время в четверг в 19:30.",
    options:[["Согласовать время","book"]]
  },
  book:{
    lines:[["Администратор","Можем записать вас к Олегу на четверг, 19:30."],["Михаил","Отлично, записывайте!"],["Администратор","Готово! Ждём вас в четверг у метро «Сокол» в 19:30."]],
    status:"Повторная запись",note:"Михаил выбрал новый филиал.",details:"Олег · четверг · 19:30. Возврат засчитаем после визита."
  },
  stop:{
    lines:[["Михаил","Впрочем, я уже нашёл мастера рядом. Больше не пишите, пожалуйста."]],
    status:"Рассылка отключена",note:"Клиент отказался от сообщений.",details:"Контакт исключён из повторных касаний."
  },
  private:{
    status:"Автоотправка заблокирована",note:"С Еленой связывается только владелец. Исходящих сообщений нет.",details:"После окрашивания Елена просила предупредить её о новом оттенке.",
    options:[["Открыть подсказку владельцу","hint"]]
  },
  hint:{
    status:"Личный черновик",note:"Уточните у колориста наличие оттенка. Отправка по-прежнему заблокирована.",details:"«Елена, здравствуйте! Это Мария, владелица салона. Помню, вы хотели попробовать холодный каштан. Прислать вам фото образца при дневном свете?»",
    options:[["Сохранить для владельца","saved"],["Отложить","later"]]
  },
  saved:{status:"Передано владельцу",note:"Мария сама решит, когда написать.",details:"Черновик в карточке. Отправлено сообщений: 0."},
  later:{status:"Разговор отложен",note:"Черновик не использован.",details:"Автоотправка заблокирована. Отправлено сообщений: 0."}
};
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("nav button")];
let active=0;
function advance(key){
  const step=steps[key];
  const log=get("chat");
  for(const [author,message] of step.lines||[]){
    const bubble=document.createElement("div");
    bubble.className=author===stories[active][0]?"bubble":"bubble mine";
    const label=document.createElement("b");
    label.textContent=author;
    bubble.append(label,message);
    log.append(bubble);
  }
  if(!log.childElementCount) log.textContent="Переписка пуста. Личные подсказки видит только владелец.";
  log.scrollTop=log.scrollHeight;
  for(const id of ["status","note","details"]) get(id).textContent=step[id];
  const choices=get("choices");
  choices.replaceChildren();
  for(const [title,next] of step.options||[["Следующая история →",null]]){
    const button=document.createElement("button");
    button.textContent=title;
    button.onclick=()=>{
      if(next) advance(next); else select((active+1)%stories.length);
      choices.firstElementChild.focus({preventScroll:true});
    };
    choices.append(button);
  }
}
function select(index){
  active=index;
  tabs.forEach((tab,i)=>tab.setAttribute("aria-pressed",String(index===i)));
  const [name,history,first]=stories[index];
  get("name").textContent=name;
  get("history").textContent=history;
  get("chat").replaceChildren();
  advance(first);
}
tabs.forEach((button,index)=>button.onclick=()=>select(index));
get("reset").onclick=()=>select(active);
select(0);
</script>
