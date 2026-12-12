async function predictMoisture() {

    const error = document.getElementById("error");
    const results = document.getElementById("results");

    error.textContent = "";
    results.style.display = "none";

    const fields = [
        "temperature",
        "humidity",
        "rainfall",
        "previous_soil_moisture"
    ];

    const values = {};

    for (const field of fields) {
        const value = document.getElementById(field).value;

        if (value.trim() === "") {
            error.textContent = "Please enter all sensor values.";
            return;
        }

        values[field] = Number(value);
    }

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(values)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Prediction failed");
        }

        document.getElementById("moisture").textContent =
            data.predicted_moisture + " %";

        document.getElementById("status").textContent =
            data.status;

        document.getElementById("irrigation").textContent =
            data.irrigation;

        document.getElementById("water").textContent =
            data.water_level;

        results.style.display = "block";

    } catch (err) {
        error.textContent = err.message;
    }
}