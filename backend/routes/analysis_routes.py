from flask import Blueprint, request, jsonify

from services.feature_service import extract_features
from services.ann_service import predict_issues

analysis_routes = Blueprint("analysis_routes", __name__)


@analysis_routes.route("/analysis", methods=["POST"])
def analyze_lecture():
    try:
        data = request.get_json(silent=True)  # ✅ safer parsing

        if not data or "lecture" not in data:
            return jsonify({"error": "No lecture provided"}), 400

        lecture_text = data.get("lecture", "").strip()

        if not lecture_text:
            return jsonify({"analysis": {}}), 200

        print("📥 Received lecture for analysis:", lecture_text[:200])

        # 🔥 Feature Extraction
        features = extract_features(lecture_text)

        # 🔥 STRICT VALIDATION (IMPORTANT for ANN API)
        if (
            features is None or
            not isinstance(features, list) or
            len(features) != 6
        ):
            print("⚠️ Invalid features for ANN")
            return jsonify({
                "analysis": {}
            }), 200

        # 🔥 ANN Prediction (API-based)
        issues = predict_issues(features)

        print("📊 Analysis Result:", issues)

        # 🔥 Ensure safe output
        if not isinstance(issues, dict):
            issues = {}

        return jsonify({
            "analysis": issues
        }), 200

    except Exception as e:
        print("❌ Analysis Route Error:", str(e))
        return jsonify({"error": "Internal Server Error"}), 500