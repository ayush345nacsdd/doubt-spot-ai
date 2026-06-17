from flask import Flask, request, jsonify
import numpy as np
import joblib
import keras
from keras.models import load_model
import os

app = Flask(__name__)

# 🔥 Get current directory (models folder)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 🔥 Correct paths
model_path = os.path.join(BASE_DIR, "ann_model_fixed.h5")
scaler_path = os.path.join(BASE_DIR, "scaler.pkl")

# 🔥 Load model + scaler ONCE
model = load_model(model_path, compile=False)
scaler = joblib.load(scaler_path)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()  # ✅ safer than request.json
        features = data.get("features") if data else None

        if not features:
            return jsonify({"error": "No features provided"}), 400

        # 🔥 Convert & scale
        features = np.array(features).reshape(1, -1)
        features_scaled = scaler.transform(features)

        # 🔥 Predict
        prediction = model.predict(features_scaled, verbose=0)[0]

        # 🔥 Ensure consistent output format (VERY IMPORTANT)
        labels = {
            "too_fast": float(prediction[0]),
            "not_clear": float(prediction[1]),
            "missing_examples": float(prediction[2]) if len(prediction) > 2 else 0.0,
            "too_complex": float(prediction[3]) if len(prediction) > 3 else 0.0
        }

        return jsonify({"labels": labels})

    except Exception as e:
        print("❌ ANN API Error:", str(e))  # ✅ debugging
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(port=5001)