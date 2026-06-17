from flask import Blueprint, request, jsonify
from services.lecture_service import process_lecture

lecture_routes = Blueprint("lecture_routes", __name__)


# 🔥 API: Process Lecture
@lecture_routes.route("/process", methods=["POST"])
def process():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "Request body must be JSON"
            }), 400

        lecture_text = data.get("lecture", "").strip()
        mode = data.get("mode", "full")  # "new" or "full"

        if not lecture_text:
            return jsonify({
                "error": "Lecture text is required"
            }), 400

        print(f"📥 /process received ({mode}):", lecture_text[:200])

        # 🔹 Call service
        result = process_lecture(lecture_text)

        print("📤 /process result:", result)

        # 🔥 Ensure result is always dict
        if not isinstance(result, dict):
            result = {}

        # ======================================================
        # 🔥 RESPONSE CONTROL (ALIGNED WITH FRONTEND)
        # ======================================================

        if mode == "new":
         return jsonify({
        "doubts": result.get("doubts", []),
        "analysis": result.get("analysis", {}),
        "suggestions": result.get("suggestions", {}) 
            # 🔥 THIS IS THE FIX
    }), 200

        elif mode == "full":
            # 🔥 FULL RESPONSE
            return jsonify({
                "analysis": result.get("analysis", {}),
                "suggestions": result.get("suggestions", {})
            }), 200

        else:
            # 🔥 SAFE DEFAULT (FULL STRUCTURE)
            return jsonify({
                "doubts": result.get("doubts", []),
                "analysis": result.get("analysis", {}),
                "suggestions": result.get("suggestions", {})
            }), 200

    except Exception as e:
        print("❌ Error in /process:", str(e))

        return jsonify({
            "error": "Internal Server Error"
        }), 500