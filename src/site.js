/* Balearic Works preview: no analytics, submissions or third-party requests. */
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
    form.addEventListener('submit', event => {
      event.preventDefault();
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
      status.hidden = false;
      status.classList.toggle('is-error', Boolean(first));
      status.setAttribute('role', first ? 'alert' : 'status');
      status.textContent = first ? message : 'Datos correctos. Esta es una previsualización: no se ha enviado ninguna solicitud.';
      if (first) first.focus(); else status.focus();
    });
  }
  document.getElementById('return-to-form')?.addEventListener('click', () => {
    if (document.referrer && new URL(document.referrer).origin === location.origin && document.referrer.includes('/contacto/')) history.back();
    else location.href = '../contacto/#formulario';
  });
  document.querySelectorAll('button.enlace-boton').forEach(button => {
    button.addEventListener('click', () => alert('Esta previsualización no carga analítica ni servicios que requieran consentimiento.'));
  });
})();
