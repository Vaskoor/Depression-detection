/**
 * MindScan — Video Recorder Module
 * Handles 60-second webcam capture, upload, and emotion analysis triggering.
 */

(function () {
  'use strict';

  let mediaRecorder = null;
  let stream        = null;
  let chunks        = [];
  let timerInterval = null;
  let secondsLeft   = 60;
  let isRecording   = false;

  // DOM refs
  const preview        = document.getElementById('preview');
  const timerEl        = document.getElementById('timer');
  const recIndicator   = document.getElementById('rec-indicator');
  const btnStart       = document.getElementById('btn-start');
  const btnStop        = document.getElementById('btn-stop');
  const btnSkip        = document.getElementById('btn-skip');
  const uploadProgress = document.getElementById('upload-progress');
  const statusMsg      = document.getElementById('status-msg');
  const permError      = document.getElementById('perm-error');

  // ── Camera Setup ──────────────────────────────────────────────────────────
  async function initCamera() {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      preview.srcObject = stream;
      preview.play();
      btnStart.disabled = false;
      if (permError) permError.style.display = 'none';
    } catch (err) {
      console.error('Camera error:', err);
      if (permError) {
        permError.style.display = 'block';
        permError.textContent   = 'Camera access denied. Please allow camera access and refresh.';
      }
    }
  }

  // ── Recording ─────────────────────────────────────────────────────────────
  function startRecording() {
    if (!stream) { alert('Camera not ready.'); return; }
    chunks        = [];
    secondsLeft   = 60;
    isRecording   = true;

    // Choose best supported format
    const mimeType = MediaRecorder.isTypeSupported('video/webm;codecs=vp9')
      ? 'video/webm;codecs=vp9'
      : MediaRecorder.isTypeSupported('video/webm')
        ? 'video/webm'
        : 'video/mp4';

    mediaRecorder = new MediaRecorder(stream, { mimeType });
    mediaRecorder.ondataavailable = (e) => { if (e.data.size > 0) chunks.push(e.data); };
    mediaRecorder.onstop = onRecordingStop;
    mediaRecorder.start(250); // collect data every 250ms

    // UI updates
    btnStart.style.display     = 'none';
    btnStop.style.display      = 'inline-flex';
    recIndicator.classList.add('active');
    timerEl.style.display      = 'block';
    updateTimer();

    // Countdown
    timerInterval = setInterval(() => {
      secondsLeft--;
      updateTimer();
      if (secondsLeft <= 0) stopRecording();
    }, 1000);
  }

  function stopRecording() {
    if (!isRecording) return;
    isRecording = false;
    clearInterval(timerInterval);
    mediaRecorder.stop();
    stream.getTracks().forEach(t => t.stop());  // release camera

    recIndicator.classList.remove('active');
    btnStop.style.display = 'none';
    timerEl.style.display = 'none';
  }

  function updateTimer() {
    const m = String(Math.floor(secondsLeft / 60)).padStart(2, '0');
    const s = String(secondsLeft % 60).padStart(2, '0');
    timerEl.textContent = `${m}:${s}`;
    // Turn red in last 10 seconds
    timerEl.style.background = secondsLeft <= 10 ? 'rgba(239,68,68,0.85)' : 'rgba(0,0,0,0.70)';
  }

  // ── Upload ────────────────────────────────────────────────────────────────
  async function onRecordingStop() {
    setStatus('Uploading and analysing your facial expressions…', true);

    const blob = new Blob(chunks, { type: chunks[0]?.type || 'video/webm' });
    const form = new FormData();
    form.append('video', blob, `recording_${Date.now()}.webm`);

    try {
      const resp = await fetch('/api/video/analyze/', {
        method:  'POST',
        headers: { 'X-CSRFToken': getCsrfToken() },
        body:    form,
      });

      const data = await resp.json();

      if (!resp.ok || !data.success) {
        throw new Error(data.error || 'Analysis failed.');
      }

      setStatus('Analysis complete! Redirecting to your results…', false, 'success');
      sessionStorage.setItem('videoId', data.video_analysis_id);

      // Redirect to results — quiz_id comes from session on server side
      const quizId = sessionStorage.getItem('quizId') || '';
      window.location.href = `/results/?quiz_id=${quizId}`;

    } catch (err) {
      setStatus(`Error: ${err.message}. Redirecting without video analysis…`, false, 'error');
      setTimeout(() => {
        const quizId = sessionStorage.getItem('quizId') || '';
        window.location.href = `/results/?quiz_id=${quizId}`;
      }, 3000);
    }
  }

  // ── Skip Video ────────────────────────────────────────────────────────────
  function skipVideo() {
    const quizId = sessionStorage.getItem('quizId') || '';
    window.location.href = `/results/?quiz_id=${quizId}`;
  }

  // ── UI Helpers ─────────────────────────────────────────────────────────────
  function setStatus(msg, showSpinner = false, type = 'info') {
    if (!statusMsg) return;
    statusMsg.style.display = 'block';
    statusMsg.className     = `alert alert-${type === 'success' ? 'success' : type === 'error' ? 'danger' : 'info'}`;
    statusMsg.innerHTML     = showSpinner
      ? `<span class="spinner-small"></span> ${msg}`
      : msg;
  }

  function getCsrfToken() {
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
  }

  // ── Event Listeners ────────────────────────────────────────────────────────
  document.addEventListener('DOMContentLoaded', () => {
    initCamera();
    if (btnStart)  btnStart.addEventListener('click', startRecording);
    if (btnStop)   btnStop.addEventListener('click',  stopRecording);
    if (btnSkip)   btnSkip.addEventListener('click',  skipVideo);
  });

})();
