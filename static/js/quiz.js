/**
 * MindScan — Quiz Module
 * Handles multi-step question navigation, validation, and AJAX submission.
 */

(function () {
  'use strict';

  const TOTAL   = document.querySelectorAll('.question-card').length;
  let   current = 0;
  const answers = new Array(TOTAL).fill(null);

  // DOM refs
  const progressFill  = document.getElementById('progress-fill');
  const progressLabel = document.getElementById('progress-label');
  const progressCount = document.getElementById('progress-count');
  const btnPrev       = document.getElementById('btn-prev');
  const btnNext       = document.getElementById('btn-next');
  const btnSubmit     = document.getElementById('btn-submit');
  const crisisModal   = document.getElementById('crisis-modal');
  const loadingOverlay = document.getElementById('loading-overlay');

  // ── Init ──────────────────────────────────────────────────────────────────
  function init() {
    showQuestion(0);
    btnPrev.addEventListener('click',   prevQuestion);
    btnNext.addEventListener('click',   nextQuestion);
    btnSubmit.addEventListener('click', handleSubmit);

    // Keyboard navigation
    document.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'Enter') nextQuestion();
      if (e.key === 'ArrowLeft')                       prevQuestion();
    });
  }

  // ── Navigation ────────────────────────────────────────────────────────────
  function showQuestion(index) {
    document.querySelectorAll('.question-card').forEach((el, i) => {
      el.classList.toggle('active', i === index);
    });
    current = index;
    updateProgress();
    updateButtons();
  }

  function nextQuestion() {
    if (!validateCurrent()) {
      shakeCard();
      return;
    }
    if (current < TOTAL - 1) {
      showQuestion(current + 1);
    }
  }

  function prevQuestion() {
    if (current > 0) showQuestion(current - 1);
  }

  function updateProgress() {
    const pct = Math.round(((current + 1) / TOTAL) * 100);
    progressFill.style.width  = pct + '%';
    progressLabel.textContent = `Question ${current + 1} of ${TOTAL}`;
    if (progressCount) progressCount.textContent = pct + '%';
  }

  function updateButtons() {
    // 1. Logic for PREVIOUS button
    if (current === 0) {
      btnPrev.style.display = 'none'; // Hide on first question
    } else {
      btnPrev.style.display = 'inline-flex'; // Show on all other questions
    }

    // 2. Logic for NEXT vs SUBMIT button
    if (current < TOTAL - 1) {
      btnNext.style.display = 'inline-flex';
      btnSubmit.style.display = 'none';
    } else {
      btnNext.style.display = 'none';
      btnSubmit.style.display = 'inline-flex';
    }
  }

  // ── Validation ────────────────────────────────────────────────────────────
  function validateCurrent() {
    const card    = document.querySelectorAll('.question-card')[current];
    const checked = card.querySelector('input[type=radio]:checked');
    if (!checked) return false;
    answers[current] = parseInt(checked.value, 10);
    return true;
  }

  function shakeCard() {
    const card = document.querySelectorAll('.question-card')[current];
    card.style.animation = 'none';
    void card.offsetHeight;
    card.classList.add('shake');
    card.addEventListener('animationend', () => card.classList.remove('shake'), { once: true });
    showInlineError(card, 'Please select an answer before continuing.');
  }

  function showInlineError(card, msg) {
    let err = card.querySelector('.inline-error');
    if (!err) {
      err = document.createElement('p');
      err.className = 'inline-error';
      err.style.cssText = 'color:#EF4444;font-size:0.85rem;margin-top:0.75rem;font-weight:600;';
      card.appendChild(err);
    }
    err.textContent = msg;
    setTimeout(() => { if (err) err.remove(); }, 3000);
  }

  // ── Submit ─────────────────────────────────────────────────────────────────
  async function handleSubmit() {
    if (!validateCurrent()) { shakeCard(); return; }

    // Final validation — all questions answered
    const unanswered = answers.findIndex(a => a === null);
    if (unanswered !== -1) {
      showQuestion(unanswered);
      shakeCard();
      return;
    }

    // Crisis check: Q18 (index 17) answer >= 3
    if (answers[17] >= 3 && crisisModal) {
      crisisModal.classList.add('active');
      // Proceed after user acknowledges
      return;
    }

    await submitToServer();
  }

  // Called from crisis modal "I understand, continue" button
  window.continuAfterCrisis = async function () {
    if (crisisModal) crisisModal.classList.remove('active');
    await submitToServer();
  };

  async function submitToServer() {
    if (loadingOverlay) loadingOverlay.style.display = 'flex';
    btnSubmit.disabled = true;

    try {
      const resp = await fetch('/api/quiz/submit/', {
        method:  'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken':  getCsrfToken(),
        },
        body: JSON.stringify({ answers }),
      });

      const data = await resp.json();

      if (!resp.ok || !data.success) {
        throw new Error(data.error || 'Submission failed.');
      }

      // Store in sessionStorage for the video page to know quiz is done
      sessionStorage.setItem('quizDone', '1');
      sessionStorage.setItem('quizId', data.quiz_response_id);

      // Redirect to video recording page
      window.location.href = '/video/record/';

    } catch (err) {
      if (loadingOverlay) loadingOverlay.style.display = 'none';
      btnSubmit.disabled = false;
      alert('Error: ' + err.message);
    }
  }

  // ── Utility ───────────────────────────────────────────────────────────────
  function getCsrfToken() {
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
  }

  // ── Start ─────────────────────────────────────────────────────────────────
  document.addEventListener('DOMContentLoaded', init);

})();
