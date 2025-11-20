async function getRecommendation() {
    const emotion = document.getElementById("emotionInput").value;

    if (!emotion) {
        document.getElementById("output").innerHTML = "⚠️ Please enter an emotion!";
        document.getElementById("output").style.display = "block";
        return;
    }

    try {
        const response = await fetch(`http://127.0.0.1:5000/recommend?mood=${emotion}`);
        const data = await response.json();

        if (data.error) {
            document.getElementById("output").innerHTML = `❌ ${data.error}`;
        } else {
            document.getElementById("output").innerHTML = `
                <h2>🌿 Plant Suggestion for "${emotion}"</h2>
                <br>
                <br>
                <p><b>Plant:</b> ${data.plant || data["plant name"]}</p>
                <p><b>Benefit:</b> ${data.benefit}</p>
                <p><b>Growth:</b> ${data.growth}</p>
                <p><b>Soil:</b> ${data.soil}</p>
                <p><b>Sunlight:</b> ${data.sunlight}</p>
                <p><b>Watering:</b> ${data.watering}</p>
                <p><b>Fertilization:</b> ${data.fertilization || data["fertilization type"]}</p>
            `;
        }
        document.getElementById("output").style.display = "block";
    } catch (error) {
        document.getElementById("output").innerHTML = "🚨 Error fetching recommendation!";
        document.getElementById("output").style.display = "block";
    }
}
