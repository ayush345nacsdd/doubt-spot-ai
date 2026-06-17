from flask import Blueprint, request, jsonify
import os
import uuid

from services.speech_service import speech_to_text

speech_routes = Blueprint("speech_routes", __name__)


@speech_routes.route("/speech", methods=["POST"])
def handle_speech():
    file_path = f"temp_{uuid.uuid4().hex}.webm"

    try:
        # ================= VALIDATION =================
        if "audio" not in request.files:
            return jsonify({"error": "No audio file received"}), 400

        audio = request.files["audio"]

        if audio.filename == "":
            return jsonify({"error": "Empty file"}), 400

        # ================= SAVE FILE =================
        audio.save(file_path)
        print("✅ Audio saved:", file_path)

        # ================= SPEECH → TEXT =================
        text = speech_to_text(file_path)
        print("📝 Transcription:", text)

        # ================= RESPONSE =================
        return jsonify({
            "chunk_text": text or ""   # always return string
        })

    except Exception as e:
        print("❌ Speech Route Error:", str(e))
        return jsonify({"error": str(e)}), 500

    finally:
        # ================= CLEANUP =================
        if os.path.exists(file_path):
            os.remove(file_path)