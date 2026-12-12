const CROP_REFERENCES = {
    Rice: { moisture: 70, temperature: 28, humidity: 75 },
    Wheat: { moisture: 40, temperature: 22, humidity: 55 },
    Maize: { moisture: 50, temperature: 25, humidity: 60 },
    Tomato: { moisture: 55, temperature: 25, humidity: 60 }
};

const cropSelect = document.getElementById("crop");
const cropReference = document.getElementById("crop-reference");

function updateCropReference() {
    const reference = CROP_REFERENCES[cropSelect.value];
    if (!reference) return;

    cropReference.textContent =
        `Target moisture: ${reference.moisture}% · ` +
        `Reference temperature: ${reference.temperature}°C · ` +
        `Humidity: ${reference.humidity}%`;
}

cropSelect.addEventListener("change", updateCropReference);
updateCropReference();

async function predictMoisture() {
    const error = document.getElementById("error");
    const results = document.getElementById("results");
    const button = document.getElementById("predict-button");

    error.textContent = "";
    results.style.display = "none";

    const fields = [
        "temperature",
        "humidity",
        "rainfall",
        "previous_soil_moisture"
    ];
    const values = { crop: cropSelect.value };

    for (const field of fields) {
        const input = document.getElementById(field);
        const rawValue = input.value.trim();

        if (rawValue === "") {
            error.textContent = "Please enter all sensor values.";
            input.focus();
            return;
        }

        const numericValue = Number(rawValue);
        if (!Number.isFinite(numericValue)) {
            error.textContent = `Please enter a valid number for ${field.replaceAll("_", " ")}.`;
            input.focus();
            return;
        }
        values[field] = numericValue;
    }

    button.disabled = true;
    button.textContent = "Predicting…";

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(values)
        });

        const data = await response.json();
        if (!response.ok || !data.success) {
            throw new Error(data.error || "Prediction failed.");
        }

        document.getElementById("moisture").textContent =
            `${data.predicted_moisture} %`;
        document.getElementById("target").textContent =
            `Crop target: ${data.target_moisture}%`;
        document.getElementById("status").textContent = data.status;
        document.getElementById("irrigation").textContent = data.irrigation;
        document.getElementById("water").textContent = data.water_level;
        document.getElementById("pump").textContent = `PUMP: ${data.pump}`;
        document.getElementById("pump").classList.toggle("pump-on", data.pump === "ON");
        document.getElementById("result-context").textContent =
            `${data.crop} · Based on the entered sensor readings`;

        results.style.display = "block";
        results.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (err) {
        error.textContent = err.message || "Unable to get a prediction.";
    } finally {
        button.disabled = false;
        button.innerHTML = 'Predict Soil Moisture <span aria-hidden="true">→</span>';
    }
}
