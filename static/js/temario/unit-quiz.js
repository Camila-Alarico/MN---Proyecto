// Autoevaluación de unidad: cada pregunta responde al instante; al final, porcentaje y veredicto.
const feedback = () => window.NumLearnFeedback;
const quiz = document.querySelector('[data-quick-check]');
const cards = quiz ? [...quiz.querySelectorAll('.check-card')] : [];
const result = document.getElementById('quiz-result');
const progress = document.getElementById('quiz-progress');
const PASS = 0.7;
let answered = 0, right = 0;

function finish() {
  const percent = Math.round(right / cards.length * 100);
  const passed = right / cards.length >= PASS;
  result.hidden = false;
  result.classList.toggle('is-pass', passed);
  result.classList.toggle('is-fail', !passed);
  document.getElementById('quiz-percent').textContent = `${percent}%`;
  requestAnimationFrame(() => document.getElementById('quiz-ring').style.setProperty('--value', percent));
  document.getElementById('quiz-title').textContent = passed ? '¡Unidad dominada!' : 'Todavía falta repasar';
  document.getElementById('quiz-text').textContent = passed
    ? `${right} de ${cards.length} correctas. Superaste el ${Math.round(PASS * 100)} % de referencia: puedes seguir con la siguiente unidad.`
    : `${right} de ${cards.length} correctas. Vuelve a las lecciones indicadas bajo cada pregunta fallada y repite la autoevaluación.`;
  result.scrollIntoView({block: 'center', behavior: 'smooth'});
  feedback()?.toast(passed ? `Autoevaluación superada: ${percent} %` : `Resultado: ${percent} %. Repasa y vuelve a intentarlo.`, passed ? 'success' : 'info', 6000);
}

cards.forEach(card => {
  const correct = Number(card.dataset.answer);
  const options = [...card.querySelectorAll('.check-option')];
  const note = card.querySelector('.check-feedback');
  options.forEach(option => option.addEventListener('click', () => {
    const chosen = Number(option.dataset.index), ok = chosen === correct;
    options.forEach((item, index) => {
      item.disabled = true;
      item.classList.toggle('is-correct', index === correct);
      item.classList.toggle('is-wrong', index === chosen && !ok);
      item.classList.toggle('is-muted', index !== correct && index !== chosen);
      item.querySelector('.check-icon').className = `check-icon bi ${index === correct ? 'bi-check-circle-fill' : index === chosen ? 'bi-x-circle-fill' : ''}`;
    });
    card.classList.add(ok ? 'is-right' : 'is-missed');
    note.hidden = false;
    note.className = `check-feedback ${ok ? 'is-right' : 'is-missed'}`;
    note.textContent = `${ok ? '¡Correcto!' : 'Incorrecto.'} ${note.dataset.why}`;
    answered++; right += ok;
    progress.textContent = `${answered} de ${cards.length} respondidas · ${right} correctas`;
    if (answered === cards.length) finish();
  }));
});

document.getElementById('quiz-retry')?.addEventListener('click', () => location.reload());
