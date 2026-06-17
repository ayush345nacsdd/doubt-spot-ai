import requests

ANN_API_URL = "http://127.0.0.1:5001/predict"


def predict_issues(features):
    try:
        # ================= VALIDATION =================
        if not features or not isinstance(features, list):
            print("⚠️ Invalid features")
            return empty_response()

        print("📊 Features:", features)

        # ================= API CALL =================
        try:
            response = requests.post(
                ANN_API_URL,
                json={"features": features},
                timeout=5
            )
        except requests.exceptions.RequestException as e:
            print("❌ ANN connection error:", str(e))
            return empty_response()

        # ================= STATUS CHECK =================
        if response.status_code != 200:
            print("❌ ANN API Error:", response.text)
            return empty_response()

        # ================= PARSE RESPONSE =================
        try:
            data = response.json()
        except Exception:
            print("❌ Invalid JSON from ANN")
            return empty_response()

        labels = data.get("labels")

        if not isinstance(labels, dict):
            print("⚠️ Invalid labels format")
            return empty_response()

        print("🤖 Raw Predictions:", labels)

        # ================= BUILD RESPONSE =================
        result = {
            "scores": {
                "too_fast": float(labels.get("too_fast", 0)),
                "not_clear": float(labels.get("not_clear", 0)),
                "missing_examples": float(labels.get("missing_examples", 0)),
                "too_complex": float(labels.get("too_complex", 0))
            },
            "flags": {
                "too_fast": labels.get("too_fast", 0) > 0.5,
                "not_clear": labels.get("not_clear", 0) > 0.5,
                "missing_examples": labels.get("missing_examples", 0) > 0.5,
                "too_complex": labels.get("too_complex", 0) > 0.5
            }
        }

        return result

    except Exception as e:
        print("❌ ANN Error:", str(e))
        return empty_response()


# ================= FALLBACK =================
def empty_response():
    return {
        "scores": {
            "too_fast": 0,
            "not_clear": 0,
            "missing_examples": 0,
            "too_complex": 0
        },
        "flags": {
            "too_fast": False,
            "not_clear": False,
            "missing_examples": False,
            "too_complex": False
        }
    }