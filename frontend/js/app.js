// ================= ELEMENTS =================
const lectureInput = document.getElementById("lectureInput");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const statusText = document.getElementById("statusText");
const statusIndicator = document.getElementById("statusIndicator");
const doubtContainer = document.getElementById("doubtContainer");
const analysisBtn = document.getElementById("analysisBtn");

const transcriptBox = document.getElementById("transcript");

// ================= STATE =================
let isListening = false;
let fullLectureText = "";
let lastProcessedIndex = 0;
let allDoubts = [];

let mediaRecorder = null;
let audioChunks = [];

// ================= RESET =================
function resetSession() {
    localStorage.clear();

    fullLectureText = "";
    allDoubts = [];
    lastProcessedIndex = 0;

    if (lectureInput) lectureInput.value = "";
    renderDoubts([]);

    console.log("🔄 Session Reset");
}

// ================= RESTORE =================
window.addEventListener("DOMContentLoaded", () => {
    fullLectureText = localStorage.getItem("lectureText") || "";
    allDoubts = JSON.parse(localStorage.getItem("doubts") || "[]");

    if (lectureInput) lectureInput.value = fullLectureText;

    renderDoubts(allDoubts);
});

// ================= TRANSCRIPT =================
function appendTranscript(text) {
    if (!transcriptBox) return;

    const p = document.createElement("p");
    p.innerText = text;
    transcriptBox.appendChild(p);
    transcriptBox.scrollTop = transcriptBox.scrollHeight;
}

// ================= STATUS =================
function updateStatus(text, color) {
    if (statusText) statusText.innerText = text;
    if (statusIndicator) statusIndicator.style.background = color;
}

// ================= START =================
startBtn?.addEventListener("click", async () => {
    try {
        if (isListening) return;

        isListening = true;
        updateStatus("Listening...", "green");

        await startLiveLecture();
    } catch (err) {
        console.error(err);
        updateStatus("Mic Error", "red");
    }
});

// ================= STOP =================
stopBtn?.addEventListener("click", async () => {
    isListening = false;
    updateStatus("Stopped", "red");

    if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
    }

    await processFinalChunk();
});

// ================= RECORDING =================
async function startLiveLecture() {
    let stream;

    try {
        stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                deviceId: "default",
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true
            }
        });
    } catch (err) {
        console.error("🎤 Mic Error:", err);
        updateStatus("Mic Error: " + err.name, "red");
        return;
    }

    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = e => {
        if (e.data.size > 0) audioChunks.push(e.data);
    };

    mediaRecorder.onstop = async () => {
        try {
            if (audioChunks.length === 0) return;

            const blob = new Blob(audioChunks, { type: "audio/webm" });
            audioChunks = [];

            if (blob.size < 1000) return;

            await sendChunk(blob);
        } catch (err) {
            console.error("Processing Error:", err);
        }

        // 🔥 ALWAYS RELEASE MIC
        stream.getTracks().forEach(track => track.stop());

        if (isListening) {
            setTimeout(startLiveLecture, 200);
        }
    };

mediaRecorder.start(1000);

const CHUNK_DURATION = 30000;

const stopRecorder = () => {
    if (mediaRecorder?.state === "recording") {
        mediaRecorder.stop();
    }
};

setTimeout(stopRecorder, CHUNK_DURATION);
}    

// ================= FINAL CHUNK =================
async function processFinalChunk() {
    if (audioChunks.length === 0) return;

    const blob = new Blob(audioChunks, { type: "audio/webm" });
    audioChunks = [];

    if (blob.size > 1000) {
        await sendChunk(blob);
    }
}

// ================= SEND AUDIO =================
async function sendChunk(audioBlob) {
    try {
        const formData = new FormData();
        formData.append("audio", audioBlob);

        const res = await fetch("http://localhost:5000/api/speech", {
            method: "POST",
            body: formData
        });

        if (!res.ok) throw new Error("Speech API failed");

        const data = await res.json(); //
        // 🔥 SAVE ANALYSIS
        console.log("📥 FULL API RESPONSE:", data);

// 🔥 SAVE ANALYSIS PROPERLY


        if (data.chunk_text) {
            const text = data.chunk_text;

            lectureInput.value += " " + text;
            appendTranscript(text);
            fullLectureText += " " + text;
            localStorage.setItem("lectureText", fullLectureText);

            // 🔥 REAL-TIME DOUBTS
            if (fullLectureText.split(" ").length > 50) {
                const words = fullLectureText.split(" ");
                const recentText = words.slice(-120).join(" ");

                const result = await processLectureChunk(recentText, "new");
                // 🔥 SAVE ANALYSIS FROM PROCESS API
                 if (result && result.analysis) {
                 console.log("📊 Saving analysis:", result.analysis);

                  localStorage.setItem("analysis", JSON.stringify(result.analysis));
                }

                // 🔥 SAVE SUGGESTIONS
                    if (result && result.suggestions) {
                   console.log("💡 Saving suggestions:", result.suggestions);

                   localStorage.setItem("suggestions", JSON.stringify(result.suggestions));
                    }

                if (result?.doubts) {
                    const existing = new Set(allDoubts.map(d => d.question));

                    const filtered = result.doubts.filter(d =>
                        !existing.has(d.question)
                    );

                    allDoubts = [...allDoubts, ...filtered];
                    // 🔥 SAVE TO LOCAL STORAGE
                    localStorage.setItem("doubts", JSON.stringify(allDoubts));
                    renderDoubts(allDoubts);
                }
            }
        }

    } catch (err) {
        console.error("Speech Error:", err);
    }
}

// ================= PROCESS =================
async function processLectureChunk(text, mode = "full") {
    try {
        const res = await fetch("http://localhost:5000/api/process", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ lecture: text, mode })
        });

        if (!res.ok) throw new Error("Process API failed");

        return await res.json();

    } catch (err) {
        console.error("Process Error:", err);
        return null;
    }
}

// ================= DOUBTS =================
function renderDoubts(doubts) {
    if (!doubtContainer) return;

    doubtContainer.innerHTML = "";

    const grouped = { Beginner: [], Intermediate: [], Advanced: [] };

    doubts.forEach(d => {
        if (grouped[d.level]) {
            grouped[d.level].push(d.question);
        }
    });

    Object.keys(grouped).forEach(level => {
        if (!grouped[level].length) return;

        const section = document.createElement("div");
        section.innerHTML = `<h4>${level}</h4>`;

        grouped[level].forEach(q => {
            const card = document.createElement("div");
            card.className = "doubt-card";
            card.innerText = "❓ " + q;
            section.appendChild(card);
        });

        doubtContainer.appendChild(section);
    });
}

// ================= NAV =================
analysisBtn?.addEventListener("click", () => {
    window.location.href = "./dashboard.html";
});
