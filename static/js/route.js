// Ruta de aprendizaje: confirmación de desbloqueo manual, avisos tras recargar y resaltado del mapa.
(() => {
  const feedback = () => window.NumLearnFeedback;
  const PENDING = 'numlearn:pending-toast';

  // Un aviso guardado antes de recargar (p. ej. «Tema completado») se muestra en la página siguiente.
  try {
    const pending = sessionStorage.getItem(PENDING);
    if (pending) {
      sessionStorage.removeItem(PENDING);
      const {message, kind} = JSON.parse(pending);
      setTimeout(() => feedback()?.toast(message, kind || 'success'), 150);
    }
  } catch (error) { /* almacenamiento no disponible */ }
  window.NumLearnRoute = {
    toastAfterReload(message, kind = 'success') {
      try { sessionStorage.setItem(PENDING, JSON.stringify({message, kind})); } catch (error) { /* ignorar */ }
    },
  };

  // Los mensajes del servidor (desbloqueo, unidad bloqueada) aparecen también como aviso emergente.
  document.querySelectorAll('.flash-messages .flash').forEach(flash => {
    const kind = flash.classList.contains('flash-success') ? 'success' : flash.classList.contains('flash-warning') || flash.classList.contains('flash-error') ? 'error' : 'info';
    setTimeout(() => feedback()?.toast(flash.textContent.trim(), kind, 6000), 200);
  });

  // Desbloquear de todas formas: pide una confirmación simple antes de enviar.
  document.querySelectorAll('[data-unlock]').forEach(form => form.addEventListener('submit', event => {
    const ok = confirm(`¿Desbloquear «${form.dataset.unitTitle}» sin terminar «${form.dataset.previous}»?\n\nLa unidad quedará marcada como desbloqueada manualmente en tu ruta.`);
    if (!ok) { event.preventDefault(); return; }
    form.querySelector('button').disabled = true;
  }));

  // La unidad recién desbloqueada o la indicada en la URL se anima al llegar.
  const target = location.hash && document.querySelector(location.hash);
  if (target?.classList.contains('unit-block')) {
    target.classList.add('is-arriving');
    setTimeout(() => target.classList.remove('is-arriving'), 1600);
  }

  // El paso del mapa correspondiente a la unidad visible se resalta.
  const steps = [...document.querySelectorAll('.rmap-step a')];
  if (steps.length && window.IntersectionObserver) {
    const byId = new Map(steps.map(link => [link.hash.slice(1), link.parentElement]));
    const visible = new Set();
    const spy = new IntersectionObserver(entries => {
      entries.forEach(entry => entry.isIntersecting ? visible.add(entry.target.id) : visible.delete(entry.target.id));
      const current = [...byId.keys()].find(id => visible.has(id));
      byId.forEach((step, id) => step.classList.toggle('is-active', id === current));
    }, {rootMargin: '-20% 0px -60% 0px'});
    byId.forEach((_, id) => { const section = document.getElementById(id); if (section) spy.observe(section); });
  }

  // Botón de autoevaluación bloqueado: explica por qué al pulsarlo.
  document.querySelectorAll('.btn-locked').forEach(button => button.addEventListener('click', event => {
    event.preventDefault();
    feedback()?.toast(button.title || 'Abre todos los temas de la unidad para habilitar la autoevaluación.', 'info');
  }));
})();
