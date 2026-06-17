from faster_whisper import WhisperModel
import subprocess
import os
import uuid

# ================= LOAD MODEL ONCE =================
model = WhisperModel(
    "base",
    device="cuda",
    compute_type="int8_float16"
)

def speech_to_text(audio_path):
    wav_path = f"temp_{uuid.uuid4().hex}.wav"

    try:
        print("🎤 Processing audio:", audio_path)

        # ================= VALIDATION =================
        if not os.path.exists(audio_path):
            print("❌ Audio file not found:", audio_path)
            return ""

        # ================= CONVERT TO WAV =================
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", audio_path,
                "-ar", "16000",
                "-ac", "1",
                "-c:a", "pcm_s16le",
                wav_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        if result.returncode != 0 or not os.path.exists(wav_path):
            print("❌ FFmpeg Error:", result.stderr.decode()[:200])
            return ""

        # ================= TRANSCRIPTION =================
        segments, info = model.transcribe(
           wav_path,
           beam_size=5,
           best_of=5,
           vad_filter=True,
           condition_on_previous_text=True,
           language="en"
)
        text = " ".join(seg.text for seg in segments).strip()

        if not text:
            print("⚠️ Empty transcription")
            return ""

        print("📝 Transcription:", text)

        return text

    except Exception as e:
        print("❌ Whisper Error:", str(e))
        return ""

    finally:
        # ================= CLEANUP =================
        if os.path.exists(wav_path):
            os.remove(wav_path)