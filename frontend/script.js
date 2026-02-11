let sessionId = null;
let mediaStream = null;
let recognition = null;
let recognizing = false;

// Simple real-time proxies
let blinkCount = 0;
let lastBlink = Date.now();
let gazeSum = 0;
let gazeSamples = 0;

// Audio analysis
let audioContext, analyser, sourceNode;
let lastSpeechTime = 0;
let wordCount = 0;
let fillerCount = 0;

const fillers = new Set(["um","uh","like","basically","actually","you know","so","hmm","err"]);

function log(msg) {
  const el = document.getElementById('log');
  el.textContent += msg + "\\n";
  el.scrollTop = el.scrollHeight;
}

async function startSession() {
  const candidate_name = document.getElementById('name').value || "Candidate";
  const role = document.getElementById('role').value || "SDE-1";
  const seniority = document.getElementById('seniority').value || "Beginner";

  const res = await fetch(`${API}/api/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ candidate_name, role, seniority })
  }).then(r=>r.json());

  sessionId = res.session_id;
  document.getElementById('sessionInfo').textContent = JSON.stringify(res, null, 2);
  document.getElementById('uploadCodeBtn').disabled = false;
  await initMedia();
  await nextQuestion();
}

async function uploadCode() {
  const code = document.getElementById('codeText').value || "def f(x):\\n  return x*2";
  const res = await fetch(`${API}/api/upload_code`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, language: "python", code })
  }).then(r=>r.json());
  log(`Code analyzed. Questions ready: ${res.question_count}`);
  await nextQuestion(true);
}

async function nextQuestion(force=false) {
  if (!sessionId) return;
  const res = await fetch(`${API}/api/next_question`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId })
  }).then(r=>r.json());

  document.getElementById('qText').textContent = res.text || "—";
  document.getElementById('answer').value = "";
  resetMetrics();
  if (res.id === "done" || res.id === "none") {
    await finishInterview();
  }
}

function resetMetrics() {
  blinkCount = 0;
  lastBlink = Date.now();
  gazeSum = 0;
  gazeSamples = 0;
  wordCount = 0;
  fillerCount = 0;
  lastSpeechTime = Date.now();
}

function getMetrics() {
  const elapsedMin = Math.max(1/60, (Date.now() - lastSpeechTime) / 60000);
  const eye_blink_rate = blinkCount / elapsedMin; // blinks per minute
  const gaze_variance = gazeSamples > 0 ? (gazeSum / gazeSamples) : 0.5;
  // naive speech rate from typed words + stt
  const speech_rate = wordCount / elapsedMin;
  const filler_rate = fillerCount / Math.max(1, wordCount);
  const pitch_var = 1.0; // placeholder without complex DSP

  return { eye_blink_rate, gaze_variance, speech_rate, filler_rate, pitch_var };
}

async function submitAnswer() {
  const answer = document.getElementById('answer').value;
  const metrics = getMetrics();
  const res = await fetch(`${API}/api/submit_answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, question_id: "current", answer_text: answer, metrics })
  }).then(r=>r.json());

  if (res.next_question_available) {
    await nextQuestion();
  } else {
    await finishInterview();
  }
}

async function finishInterview() {
  const res = await fetch(`${API}/api/finish`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId })
  }).then(r=>r.json());
  document.getElementById('profileOut').textContent = JSON.stringify(res, null, 2);
}

async function initMedia() {
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
    const video = document.getElementById('cam');
    video.srcObject = mediaStream;

    // Basic gaze/blink proxy using frame difference around the eyes (very naive)
    const canvas = document.getElementById('overlay');
    const ctx = canvas.getContext('2d');
    canvas.width = 420; canvas.height = 315;

    const track = () => {
      if (!video.videoWidth) { requestAnimationFrame(track); return; }
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      // compute luminance variance as a crude proxy for motion near face region
      const img = ctx.getImageData(canvas.width*0.3, canvas.height*0.2, canvas.width*0.4, canvas.height*0.2);
      let sum = 0, sumsq = 0;
      for (let i=0; i<img.data.length; i+=4) {
        const y = 0.2126*img.data[i] + 0.7152*img.data[i+1] + 0.0722*img.data[i+2];
        sum += y; sumsq += y*y;
      }
      const n = img.data.length/4;
      const mean = sum/n;
      const variance = (sumsq/n) - (mean*mean);
      // Heuristic blink detection: spikes of variance
      if (variance > 800) { // threshold tuned by trial
        const now = Date.now();
        if (now - lastBlink > 200) { // debounce
          blinkCount += 1;
          lastBlink = now;
        }
      }
      // Gaze variance proxy
      gazeSum += Math.min(1, variance/1500);
      gazeSamples += 1;

      requestAnimationFrame(track);
    };
    track();

    // Audio analysis (word counting via keypress + stt; simple RMS/pitch placeholder)
    document.getElementById('answer').addEventListener('input', (e) => {
      const txt = e.target.value;
      const tokens = txt.trim().split(/\s+/).filter(Boolean);
      wordCount = tokens.length;
      fillerCount = tokens.filter(t => fillers.has(t.toLowerCase())).length;
    });

    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    sourceNode = audioContext.createMediaStreamSource(mediaStream);
    analyser = audioContext.createAnalyser();
    sourceNode.connect(analyser);

    // Speech to text
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SR) {
      recognition = new SR();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.onresult = (event) => {
        let finalText = "";
        for (let i=event.resultIndex; i<event.results.length; i++) {
          const res = event.results[i];
          if (res.isFinal) finalText += res[0].transcript + " ";
        }
        if (finalText) {
          const area = document.getElementById('answer');
          area.value += (area.value.endsWith(" ") ? "" : " ") + finalText;
          const tokens = area.value.trim().split(/\\s+/).filter(Boolean);
          wordCount = tokens.length;
          fillerCount = tokens.filter(t => fillers.has(t.toLowerCase())).length;
        }
      };
    }
  } catch (e) {
    log("Media init failed: " + e.message);
  }
}

function toggleRecording() {
  if (!recognition) { log("SpeechRecognition not supported on this browser."); return; }
  if (!recognizing) {
    recognition.start();
    recognizing = true;
    log("Recording started.");
  } else {
    recognition.stop();
    recognizing = false;
    log("Recording stopped.");
  }
}

document.getElementById('startBtn').addEventListener('click', startSession);
document.getElementById('uploadCodeBtn').addEventListener('click', uploadCode);
document.getElementById('nextBtn').addEventListener('click', submitAnswer);
document.getElementById('recBtn').addEventListener('click', toggleRecording);