/* Balearic Works: no analytics or third-party scripts. Form requests occur on submission only. */
(() => {
  'use strict';
  const menu = document.getElementById('menu');
  const open = document.getElementById('menu-open');
  const close = document.getElementById('menu-close');
  if (menu && open && close) {
    function dismiss() {
      menu.close();
      open.setAttribute('aria-expanded', 'false');
      document.documentElement.classList.remove('menu-lock');
      open.focus();
    }
    open.addEventListener('click', event => {
      event.preventDefault();
      menu.showModal();
      open.setAttribute('aria-expanded', 'true');
      document.documentElement.classList.add('menu-lock');
      close.focus();
    });
    close.addEventListener('click', dismiss);
    menu.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
    menu.querySelectorAll('nav a').forEach(a => a.addEventListener('click', () => {
      document.documentElement.classList.remove('menu-lock');
    }));
    matchMedia('(min-width: 960px)').addEventListener('change', event => {
      if (event.matches && menu.open) dismiss();
    });
  }
  const form = document.getElementById('formulario');
  if (form) {
    const preview = form.dataset.preview === 'true';
    const loadedAt = Date.now();
    const submit = form.querySelector('button[type="submit"]');
    form.setAttribute('novalidate', '');
    const status = document.getElementById('form-status');
    const phone = form.elements.telefono;
    const email = form.elements.email;
    const preference = form.querySelector('.contact-preference');
    function updatePreference() {
      preference.hidden = !(phone.value.trim() && email.value.trim());
    }
    [phone, email].forEach(field => field.addEventListener('input', updatePreference));
    const params = new URLSearchParams(location.search);
    const requested = params.get('servicio');
    if (requested && [...form.elements.proyecto.options].some(o => o.value === requested)) {
      form.elements.proyecto.value = requested;
    }
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (submit.disabled) return;
      status.hidden = true;
      form.querySelectorAll('[aria-invalid]').forEach(n => n.removeAttribute('aria-invalid'));
      let first = null;
      let message = '';
      const fail = (field, text) => {
        field.setAttribute('aria-invalid', 'true');
        if (!first) { first = field; message = text; }
      };
      ['nombre', 'proyecto', 'municipio', 'mensaje'].forEach(name => {
        const field = form.elements[name];
        if (!field.value.trim()) fail(field, 'Completa el campo «' + ({nombre: 'Nombre', proyecto: 'Servicio', municipio: 'Municipio', mensaje: 'Qué necesitas'})[name] + '».');
      });
      if (!phone.value.trim() && !email.value.trim()) {
        fail(phone, 'Facilita un teléfono o un correo electrónico para que podamos responderte.');
        email.setAttribute('aria-invalid', 'true');
      }
      if (phone.value.trim() && phone.value.replace(/\D/g, '').length < 9) fail(phone, 'Revisa el teléfono: debe tener al menos 9 cifras.');
      if (email.value.trim() && !email.validity.valid) fail(email, 'Revisa el correo electrónico.');
      if (!form.elements.privacidad.checked) fail(form.elements.privacidad, 'Debes aceptar la política de privacidad.');
      const captcha = form.querySelector('textarea[name="h-captcha-response"]');
      if (!preview && (!captcha || !captcha.value.trim())) {
        const captchaBox = form.querySelector('.h-captcha');
        fail(captchaBox || submit, 'Completa la verificación de seguridad antes de enviar la consulta.');
      }
      status.hidden = false;
      status.classList.toggle('is-error', Boolean(first));
      status.setAttribute('role', first ? 'alert' : 'status');
      if (first) {
        status.textContent = message;
        first.focus();
        return;
      }
      if (preview) {
        status.textContent = 'Datos correctos. Esta es una previsualización: no se ha enviado ninguna solicitud.';
        status.focus();
        return;
      }
      if (form.elements.botcheck?.checked) return;
      if (Date.now() - loadedAt < 3000) {
        status.textContent = 'Un segundo… vuelve a pulsar «Enviar consulta».';
        return;
      }
      form.elements.consentimiento.value = 'Acepta la política de privacidad el ' + new Date().toISOString();
      form.elements.subject.value = 'Solicitud web · ' + form.elements.proyecto.value + ' · ' + form.elements.nombre.value.trim();
      const payload = Object.fromEntries(new FormData(form));
      delete payload.botcheck;
      delete payload.redirect;
      if (!payload.email?.trim()) delete payload.email;
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 15000);
      submit.disabled = true;
      form.setAttribute('aria-busy', 'true');
      status.textContent = 'Enviando tu consulta…';
      try {
        const response = await fetch(form.action, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify(payload),
          signal: controller.signal
        });
        const result = await response.json();
        if (!response.ok || result.success !== true) throw new Error('Submission failed');
        location.assign(new URL('../solicitud-enviada/', location.href).href);
      } catch (_) {
        status.classList.add('is-error');
        status.setAttribute('role', 'alert');
        status.textContent = 'No hemos podido enviar la consulta. Tus datos siguen en el formulario. Inténtalo de nuevo o contacta por teléfono, WhatsApp o correo electrónico.';
        status.focus();
        submit.disabled = false;
      } finally {
        clearTimeout(timeout);
        form.removeAttribute('aria-busy');
      }
    });
  }
  document.getElementById('return-to-form')?.addEventListener('click', () => {
    if (document.referrer && new URL(document.referrer).origin === location.origin && document.referrer.includes('/contacto/')) history.back();
    else location.href = '../contacto/#formulario';
  });
  document.querySelectorAll('button.enlace-boton').forEach(button => {
    button.addEventListener('click', () => alert('Esta web no carga analítica ni cookies opcionales.'));
  });
})();

