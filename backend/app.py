from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os

# Import routes
from routes.lecture_routes import lecture_routes
from routes.analysis_routes import analysis_routes
from routes.speech_routes import speech_routes


def create_app():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FRONTEND_PATH = os.path.join(BASE_DIR, "..", "frontend")

    app = Flask(__name__, static_folder=FRONTEND_PATH, static_url_path="")

    # ✅ Controlled CORS (can tighten later)
    CORS(app)

    # ================= API ROUTES =================
    # ✅ Prefix all APIs with /api (VERY IMPORTANT)
    app.register_blueprint(speech_routes, url_prefix="/api")
    app.register_blueprint(lecture_routes, url_prefix="/api")
    app.register_blueprint(analysis_routes, url_prefix="/api")

    # ================= HEALTH =================
    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # ================= FRONTEND =================
    @app.route("/")
    def serve_index():
        return send_from_directory(FRONTEND_PATH, "index.html")

    # ✅ Serve static files ONLY (no API conflict)
    @app.route("/<path:path>")
    def serve_static(path):
        file_path = os.path.join(FRONTEND_PATH, path)

        if os.path.exists(file_path):
            return send_from_directory(FRONTEND_PATH, path)

        # ❗ IMPORTANT: Do NOT override API routes
        if path.startswith("api/"):
            return jsonify({"error": "API route not found"}), 404

        # SPA fallback
        return send_from_directory(FRONTEND_PATH, "index.html")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)