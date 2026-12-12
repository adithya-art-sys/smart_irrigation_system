from flask import Flask, render_template, request, jsonify
import numpy as np
import joblib
import os

# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
MODEL_PATH = os.path.join(PROJECT_DIR, "soil_model.pkl")

app = Flask(
    __name__,
    template_folder=os.path.join(PROJECT_DIR, "templates"),
    static_folder=os.path.join(PROJECT_DIR, "static")
)

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"ML model not found at: {MODEL_PATH}. Place soil_model.pkl in the project root."
    )

model = joblib.load(MODEL_PATH)
print("Machine Learning Model Loaded Successfully!")

# Demonstration reference values from the handoff document.
# Validate these values against trusted local agricultural guidance before real use.
CROP_DATA = {
    "Rice": {"target_moisture": 70, "temperature": 28, "humidity": 75},
    "Wheat": {"target_moisture": 40, "temperature": 22, "humidity": 55},
    "Maize": {"target_moisture": 50, "temperature": 25, "humidity": 60},
    "Tomato": {"target_moisture": 55, "temperature": 25, "humidity": 60},
}


@app.route("/")
def home():
    return render_template("index.html", crops=list(CROP_DATA.keys()))


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"success": False, "error": "No input data received"}), 400

        crop = data.get("crop")
        if crop not in CROP_DATA:
            return jsonify({
                "success": False,
                "error": "Please select a valid crop: Rice, Wheat, Maize or Tomato."
            }), 400

        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
        rainfall = float(data["rainfall"])
        previous_moisture = float(data["previous_soil_moisture"])

        if not np.all(np.isfinite([
            temperature, humidity, rainfall, previous_moisture
        ])):
            raise ValueError("All sensor values must be finite numbers.")
        if not -10 <= temperature <= 60:
            raise ValueError("Temperature must be between -10 and 60 °C.")
        if not 0 <= humidity <= 100:
            raise ValueError("Humidity must be between 0 and 100%.")
        if not 0 <= rainfall <= 500:
            raise ValueError("Rainfall must be between 0 and 500 mm.")
        if not 0 <= previous_moisture <= 100:
            raise ValueError("Previous soil moisture must be between 0 and 100%.")

        # Keep the existing model's four-feature order unchanged.
        # Crop is used for the crop-specific recommendation, not by this model.
        input_data = np.array([[
            temperature, humidity, rainfall, previous_moisture
        ]])
        prediction = float(model.predict(input_data)[0])
        if not np.isfinite(prediction):
            raise ValueError("The model returned an invalid prediction.")

        prediction = round(max(0.0, min(100.0, prediction)), 2)
        crop_reference = CROP_DATA[crop]
        target = crop_reference["target_moisture"]
        moisture_gap = target - prediction

        if moisture_gap > 10:
            status = "Low Soil Moisture"
            irrigation = "High Irrigation Required"
            water = "High"
            pump = "ON"
        elif moisture_gap > 0:
            status = "Below Target Moisture"
            irrigation = "Irrigation Required"
            water = "Moderate"
            pump = "ON"
        else:
            status = "Sufficient Soil Moisture"
            irrigation = "Irrigation Not Required"
            water = "Low"
            pump = "OFF"

        return jsonify({
            "success": True,
            "crop": crop,
            "predicted_moisture": prediction,
            "target_moisture": target,
            "reference_temperature": crop_reference["temperature"],
            "reference_humidity": crop_reference["humidity"],
            "temperature": temperature,
            "humidity": humidity,
            "rainfall": rainfall,
            "previous_soil_moisture": previous_moisture,
            "status": status,
            "irrigation": irrigation,
            "water_level": water,
            "pump": pump
        })

    except (ValueError, TypeError, KeyError) as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Prediction failed")
        return jsonify({
            "success": False,
            "error": "Prediction failed. Check the server logs for details."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
