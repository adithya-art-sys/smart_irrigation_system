# Smart Irrigation System

Integrated Flask prototype based on the supplied handoff and original dashboard files.

## Project structure

```text
smart_irrigation_system/
├── backend/
│   └── app.py
├── templates/
│   └── index.html
├── static/
│   ├── script.js
│   └── style.css
└── soil_model.pkl   # add your existing trained model here
```

## Run

Install dependencies:

```bash
python -m pip install flask numpy scikit-learn joblib
```

Copy the existing `soil_model.pkl` into this project root, then run from the project root:

```bash
python backend/app.py
```

Open http://127.0.0.1:5000.

## Integration notes

- Preserves the existing dashboard's sensor inputs, prediction button, result cards and Flask `/predict` flow.
- Adds the four crops from the handoff: Rice, Wheat, Maize and Tomato.
- Displays the illustrative crop reference moisture, temperature and humidity values.
- Uses the crop's target moisture for the irrigation recommendation.
- Keeps the existing ML model input unchanged and in the same order: temperature, humidity, rainfall, previous soil moisture. Crop is not an ML feature until the model is retrained with crop type.
- Pump state is simulated only. Do not connect this prototype directly to a physical pump without safeguards and validation.

The crop reference values are illustrative and must be validated for the local crop variety, soil, growth stage and irrigation method before practical use.
