
const API = window.APP_CONFIG.API_BASE_URL;


async function talk(session) {
  const rec = await navigator.mediaDevices.getUserMedia({ audio: true });
  const mr = new MediaRecorder(rec);
  let chunks = [];
  mr.ondataavailable = e => chunks.push(e.data);
  mr.start();

  setTimeout(async () => {
    mr.stop();
    mr.onstop = async () => {
      const blob = new Blob(chunks, { type: "audio/webm" });
      const fd = new FormData();
      fd.append("file", blob, "a.webm");

      const stt = await fetch(`${API}/stt`, { method: "POST", body: fd });
      const { text } = await stt.json();

      const chat = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session, text })
      });
      const { answer } = await chat.json();

      const u = new SpeechSynthesisUtterance(answer);
      speechSynthesis.cancel();
      speechSynthesis.speak(u);
    };
  }, 4000);
}
