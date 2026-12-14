
import os
import json
import numpy as np

from io import BytesIO
from PIL import Image

from flask import Flask, request, jsonify
from flask_cors import CORS

import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

from src.recommendation.predict_crop import recommend_with_context, list_districts, recommend_bangladesh_manual, list_bangladesh_districts


app = Flask(__name__)
CORS(app)

# Load Leaf Disease CNN model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LEAF_MODEL_PATH = os.path.join(
    BASE_DIR, "models", "leaf_mobilenet_best.keras"
)

CLASS_NAMES_PATH = os.path.join(
    BASE_DIR, "models", "leaf_mobilenet_classes.json"
)

leaf_model = tf.keras.models.load_model(LEAF_MODEL_PATH)

with open(CLASS_NAMES_PATH, "r") as file:
    class_data = json.load(file)

CLASS_NAMES = [
    class_data[str(i)]
    for i in range(len(class_data))
]


# API status
@app.route('/')
def home():
    return jsonify({
        "message": "SmartCrop API is running"
    })


# Districts
@app.route('/api/districts', methods=['GET'])
def get_districts():
    try:
        districts = list_districts()

        return jsonify({
            "districts": districts
        })

    except Exception as e:
        print("District error:", e)

        return jsonify({
            "error": str(e)
        }), 500


# ANN crop prediction
@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()

        district = data.get('district', '').strip()
        season = data.get('season', '').strip()

        if not district:
            return jsonify({
                "error": "District is required."
            }), 400

        if season not in ['Maha', 'Yala']:
            return jsonify({
                "error": "Season must be Maha or Yala."
            }), 400

        weather_mode = data.get(
            'weather_mode', 'forecast'
        ).strip().lower()

        if weather_mode not in ['historical', 'forecast']:
            return jsonify({
                "error": "weather_mode must be historical or forecast."
            }), 400

        result = recommend_with_context(
            district=district,
            season=season,
            weather_mode=weather_mode,
            top_k=int(data.get('top_k', 3))
        )

        recommended_crops = [
            {
                "name": item["crop"],
                "score": item["confidence"]
            }
            for item in result["predictions"]
        ]

        return jsonify({
            "district": district,
            "season": season,
            "features": result["features"],
            "recommended_crops": recommended_crops
        })

    except Exception as e:
        print("Prediction error:", e)

        return jsonify({
            "error": str(e)
        }), 500



# Bangladesh district list
@app.route('/api/bangladesh/districts', methods=['GET'])
def get_bangladesh_districts():
    try:
        return jsonify({
            "districts": list_bangladesh_districts(),
            "seasons": ["Rabi", "Kharif-I", "Kharif-II"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Bangladesh ANN crop prediction
@app.route('/api/bangladesh/predict', methods=['POST'])
def predict_bangladesh():
    try:
        data = request.get_json(silent=True) or {}

        district = str(data.get("district", "")).strip()
        season = str(data.get("season", "")).strip()

        if district not in list_bangladesh_districts():
            return jsonify({"error": "Invalid Bangladesh district."}), 400

        if season not in ["Rabi", "Kharif-I", "Kharif-II"]:
            return jsonify({"error": "Invalid Bangladesh season."}), 400

        values = {}
        for key in ["N", "P", "K", "ph"]:
            try:
                values[key] = float(data[key])
            except (KeyError, TypeError, ValueError):
                return jsonify({"error": f"Valid {key} value is required."}), 400

            if not np.isfinite(values[key]):
                return jsonify({"error": f"{key} must be a finite number."}), 400

        top_k = int(data.get("top_k", 3))
        if not 1 <= top_k <= 15:
            return jsonify({"error": "top_k must be between 1 and 15."}), 400

        result = recommend_bangladesh_manual(
            district=district,
            season=season,
            N=values["N"],
            P=values["P"],
            K=values["K"],
            ph=values["ph"],
            top_k=top_k
        )

        return jsonify({
            **result,
            "recommended_crops": [
                {"name": item["crop"], "score": item["confidence"]}
                for item in result["predictions"]
            ],
            "model_note": "Prototype: existing ANN model trained on Sri Lankan crop data; Bangladesh-specific validation is not yet completed."
        })

    except Exception as e:
        print("Bangladesh prediction error:", e)
        return jsonify({"error": str(e)}), 500


# CNN leaf disease prediction
@app.route('/api/predict-leaf', methods=['POST'])
def predict_leaf():
    try:
        if 'image' not in request.files:
            return jsonify({
                "error": "Please upload a leaf image using the image field."
            }), 400

        file = request.files['image']

        if file.filename == '':
            return jsonify({
                "error": "No image selected."
            }), 400

        # Read and preprocess image
        image = Image.open(BytesIO(file.read())).convert("RGB")
        image = image.resize((160, 160))

        image_array = np.array(image, dtype=np.float32)
        image_array = np.expand_dims(image_array, axis=0)

        image_array = preprocess_input(image_array)

        # CNN prediction
        predictions = leaf_model.predict(image_array, verbose=0)[0]

        predicted_index = int(np.argmax(predictions))
        predicted_class = CLASS_NAMES[predicted_index]
        confidence = float(predictions[predicted_index] * 100)

        all_predictions = [
            {
                "disease": CLASS_NAMES[i],
                "confidence": round(float(predictions[i] * 100), 2)
            }
            for i in range(len(CLASS_NAMES))
        ]

        all_predictions.sort(
            key=lambda item: item["confidence"],
            reverse=True
        )

        return jsonify({
            "predicted_disease": predicted_class,
            "confidence": round(confidence, 2),
            "all_predictions": all_predictions
        })

    except Exception as e:
        print("Leaf prediction error:", e)

        return jsonify({
            "error": str(e)
        }), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', debug=True, port=5001)
