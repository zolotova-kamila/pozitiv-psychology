// Форма заявки: отправляет заявку Камиле в Telegram через сервер сайта.
// Посетителю не нужен Telegram — достаточно оставить телефон, @username или e-mail.
(function () {
  var ENDPOINT = 'https://pozitiv-psychology.ru/api/chat.php';
  // Корень сайта — по адресу этого скрипта (работает и на основном домене, и на GitHub Pages)
  var me = document.currentScript && document.currentScript.src;
  var ROOT = me ? me.replace(/js\/lead-form\.js.*$/, '') : '';

  function isEmail(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim());
  }

  function isValidContact(value) {
    var v = value.trim();
    if (/^@[a-zA-Z0-9_]{4,32}$/.test(v)) return true;
    if (isEmail(v)) return true;
    return isPhone(v);
  }

  function isPhone(value) {
    var v = value.trim();
    var digits = v.replace(/\D/g, '');
    return /^[\d\s()+\-.]+$/.test(v) && digits.length >= 10 && digits.length <= 15;
  }

  var PHONE_ERROR = 'Укажите номер телефона с кодом страны, например +7 900 000-00-00.';
  // Как человек хочет получить ответ. Звонок, WhatsApp и MAX работают по номеру, в Telegram можно ещё и @username.
  var CHANNELS = [
    { value: 'Звонок', label: 'Позвонить', placeholder: 'Телефон, например +7 900 000-00-00', error: PHONE_ERROR, accepts: isPhone },
    { value: 'Telegram', label: 'Telegram', placeholder: '@username или телефон', error: 'Укажите @username в Telegram или номер телефона с кодом страны.',
      accepts: function (v) { return /^@[a-zA-Z0-9_]{4,32}$/.test(v.trim()) || isPhone(v); } },
    { value: 'WhatsApp', label: 'WhatsApp', placeholder: 'Телефон, например +7 900 000-00-00', error: PHONE_ERROR, accepts: isPhone },
    { value: 'Email', label: 'Эл. почта', placeholder: 'name@example.com', error: 'Укажите адрес электронной почты.', accepts: isEmail },
    { value: 'MAX', label: 'MAX', placeholder: 'Телефон, например +7 900 000-00-00', error: PHONE_ERROR, accepts: isPhone }
  ];

  function channelOf(form) {
    var checked = form.querySelector('input[name="messenger"]:checked, select[name="messenger"]');
    if (!checked) return null;
    for (var i = 0; i < CHANNELS.length; i++) if (CHANNELS[i].value === checked.value) return CHANNELS[i];
    return null;
  }

  function injectChannelStyles() {
    if (document.getElementById('lead-channel-styles')) return;
    var st = document.createElement('style');
    st.id = 'lead-channel-styles';
    st.textContent =
      '.lead-channel{margin:0 0 14px}' +
      '.lead-channel-title{display:block;margin-bottom:8px;font-weight:600}' +
      '.lead-channel-options{display:flex;flex-wrap:wrap;gap:8px}' +
      '.lead-channel-option{position:relative;cursor:pointer}' +
      '.lead-channel-option input{position:absolute;opacity:0;width:1px;height:1px}' +
      '.lead-channel-option span{display:inline-block;padding:10px 16px;border:1px solid #cfc8bd;border-radius:10px;background:#fff;line-height:1.2}' +
      '.lead-channel-option input:checked+span{background:#2D5A4A;border-color:#2D5A4A;color:#fff}' +
      '.lead-channel-option input:focus-visible+span{outline:2px solid #2D5A4A;outline-offset:2px}';
    document.head.appendChild(st);
  }

  // Только название события, без содержимого полей и выбранного способа связи.
  function report(name) {
    if (typeof window.pozitivGoal === 'function') window.pozitivGoal(name);
  }

  function showError(form, text, sendFailed) {
    report(sendFailed ? 'lead_send_error' : 'lead_validation_error');
    var box = form.querySelector('.lead-error');
    box.textContent = text;
    box.hidden = false;
  }

  document.querySelectorAll('form[data-lead-form]').forEach(function (form) {
    form.addEventListener('input', function () { report('lead_start'); }, { once: true });
    // Браузер может одновременно отметить несколько обязательных полей.
    var reportingInvalid = false;
    form.addEventListener('invalid', function () {
      if (reportingInvalid) return;
      reportingInvalid = true;
      setTimeout(function () { reportingInvalid = false; }, 0);
      report('lead_validation_error');
    }, true);
    var contactInput = form.querySelector('[name="contact"]');
    var meeting = form.querySelector('[name="meeting"]');
    if (meeting) {
      document.querySelectorAll('a[data-meeting]').forEach(function (link) {
        link.addEventListener('click', function () {
          meeting.value = link.dataset.meeting;
        });
      });
    }
    var messageInput = form.querySelector('[name="message"]');
    // Способ связи: человек сам выбирает, как ему ответить (звонок или мессенджер).
    // Выбор добавляется ко всем формам, где такого поля ещё нет.
    var channelBox = form.querySelector('select[name="messenger"]');
    var channelSelect = channelBox;
    if (!channelSelect) {
      injectChannelStyles();
      channelBox = document.createElement('div');
      channelBox.className = 'lead-channel';
      channelBox.innerHTML = '<span class="lead-channel-title">Как вам удобнее получить ответ</span>' +
        '<div class="lead-channel-options" role="radiogroup" aria-label="Как вам удобнее получить ответ">' +
        CHANNELS.map(function (c) {
          return '<label class="lead-channel-option"><input type="radio" name="messenger" value="' + c.value + '"><span>' + c.label + '</span></label>';
        }).join('') + '</div>';
      var anchor = contactInput.closest('label, .form-group') || contactInput;
      anchor.parentNode.insertBefore(channelBox, anchor);
    }

    function updateContact() {
      var c = channelOf(form);
      if (!c) {
        contactInput.placeholder = 'Телефон, @username или e-mail';
        contactInput.inputMode = 'text';
        contactInput.autocomplete = 'on';
      } else {
        contactInput.placeholder = c.placeholder;
        contactInput.inputMode = c.accepts === isPhone ? 'tel' : c.value === 'Email' ? 'email' : 'text';
        contactInput.autocomplete = c.value === 'Email' ? 'email' : c.accepts === isPhone ? 'tel' : 'on';
      }
      contactInput.classList.remove('lead-invalid');
      form.querySelector('.lead-error').hidden = true;
    }
    channelBox.addEventListener('change', updateContact);
    updateContact();

    contactInput.addEventListener('input', function () {
      contactInput.classList.remove('lead-invalid');
      form.querySelector('.lead-error').hidden = true;
    });

    if (messageInput) messageInput.addEventListener('input', function () {
      form.querySelector('.lead-error').hidden = true;
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var button = form.querySelector('[type="submit"]');
      if (button.disabled) return;
      var field = function (name) {
        var els = form.querySelectorAll('[name="' + name + '"]');
        for (var i = 0; i < els.length; i++) {
          var el = els[i];
          if (el.type === 'radio' || el.type === 'checkbox') {
            if (el.checked) return el.value.trim();
          } else {
            return el.value.trim();
          }
        }
        return '';
      };

      var channel = channelOf(form);
      if (!channel && !channelSelect) {
        showError(form, 'Выберите, как вам удобнее получить ответ.');
        channelBox.querySelector('input').focus();
        channelBox.scrollIntoView({ block: 'center', behavior: 'smooth' });
        return;
      }

      if (!isValidContact(field('contact'))) {
        contactInput.classList.add('lead-invalid');
        contactInput.focus();
        showError(form, channel ? channel.error : 'Укажите телефон с кодом страны, @username в Telegram или e-mail — так я смогу ответить.');
        return;
      }

      if (channel && !channel.accepts(field('contact'))) {
        contactInput.classList.add('lead-invalid');
        contactInput.focus();
        showError(form, channel.error);
        return;
      }

      if (messageInput && messageInput.required && !/\p{L}.*\p{L}/su.test(field('message'))) {
        messageInput.focus();
        showError(form, 'Укажите тему встречи. Можно одним словом, например «Вина».');
        return;
      }

      var source = form.getAttribute('data-lead-form');
      if (meeting && meeting.value) {
        source += meeting.value === 'pair' ? ' · Для пары' : ' · Индивидуально';
      }
      if (field('source')) source += ' · узнали: ' + field('source');
      var utm = window.pozitivUtm ? window.pozitivUtm() : '';
      if (utm) source += ' · реклама: ' + utm;
      var comment = field('message') || 'Без описания';
      if (field('messenger')) comment = 'Ответить: ' + field('messenger') + ' · ' + comment;

      var label = button.textContent;
      button.disabled = true;
      button.textContent = 'Отправляю…';

      fetch(ENDPOINT, {
        method: 'POST',
        // text/plain — "простой" запрос без CORS-предзапроса; сервер всё равно читает тело как JSON
        headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
        body: JSON.stringify({
          type: 'lead',
          name: field('name'),
          phone: field('contact'),
          comment: comment,
          source: source,
          website: field('website')
        })
      })
        .then(function (res) {
          return res.json().then(function (data) {
            if (!res.ok || !data.success) throw new Error(data.error || 'Ошибка отправки');
          });
        })
        .then(function () {
          // Цель lead_sent засчитывает страница «Спасибо» — её же удобно указать целью в рекламе
          try { sessionStorage.setItem('pozitiv_lead', source); } catch (e) {}
          if (ROOT) { location.href = ROOT + 'spasibo.html'; return; }
          if (window.pozitivGoal) window.pozitivGoal('lead_sent');
          form.hidden = true;
          form.parentNode.querySelector('.lead-success').hidden = false;
        })
        .catch(function (err) {
          button.disabled = false;
          button.textContent = label;
          // Технический текст ошибки посетителю не показываем
          showError(form, 'Не получилось отправить заявку. Пожалуйста, напишите мне в WhatsApp или Telegram или позвоните: +7 (909) 903-00-00.', true);
        });
    });

    // Показываем форму только после установки обработчика отправки.
    if (typeof window.fetch !== 'function') return;
    form.querySelector('[type="submit"]').disabled = false;
    form.style.removeProperty('display');
    var fallback = form.previousElementSibling;
    if (fallback && fallback.classList.contains('lead-fallback')) fallback.hidden = true;
  });
})();
