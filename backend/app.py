
from flask import Flask, render_template, request, jsonify
import numpy as np
import joblib
import os

# Project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# Flask configuration
app = Flask(
    __name__,
    template_folder=os.path.join(PROJECT_DIR, "templates"),
    static_folder=os.path.join(PROJECT_DIR, "static")
)

# Load Machine Learning model
MODEL_PATH = os.path.join(PROJECT_DIR, "soil_model.pkl")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"ML model not found at: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

print("Machine Learning Model Loaded Successfully!")


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Soil moisture prediction
@app.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "No input data received"
            }), 400

        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
        rainfall = float(data["rainfall"])
        previous_moisture = float(
            data["previous_soil_moisture"]
        )

        # Input validation
        if not -10 <= temperature <= 60:
            raise ValueError("Temperature must be between -10 and 60")

        if not 0 <= humidity <= 100:
            raise ValueError("Humidity must be between 0 and 100")

        if not 0 <= rainfall <= 500:
            raise ValueError("Rainfall must be between 0 and 500 mm")

        if not 0 <= previous_moisture <= 100:
            raise ValueError("Soil moisture must be between 0 and 100")

        # Prepare ML input
        input_data = np.array([[
            temperature,
            humidity,
            rainfall,
            previous_moisture
        ]])

        # Predict soil moisture
        prediction = float(model.predict(input_data)[0])

        prediction = max(0, min(100, prediction))
        prediction = round(prediction, 2)

        # Irrigation recommendation
        if prediction < 30:

            status = "Low Soil Moisture"
            irrigation = "Irrigation Required"
            water = "High"
            pump = "ON"

        elif prediction < 50:

            status = "Medium Soil Moisture"
            irrigation = "Irrigation Recommended"
            water = "Moderate"
            pump = "OFF"

        else:

            status = "Sufficient Soil Moisture"
            irrigation = "Irrigation Not Required"
            water = "Low"
            pump = "OFF"

        return jsonify({
            "success": True,
            "predicted_moisture": prediction,
            "status": status,
            "irrigation": irrigation,
            "water_level": water,
            "pump": pump
        })

    except (ValueError, TypeError, KeyError) as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:

        return jsonify({
            "success": False,
            "error": "Prediction failed: " + str(e)
        }), 500


# Run Flask server
if __name__ == "__main__":
    app.run(debug=True)
