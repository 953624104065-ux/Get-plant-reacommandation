from flask import Flask, request, jsonify
import pandas as pd
from flask_cors import CORS
from difflib import get_close_matches
from deepface import DeepFace   # ✅ Emotion detection
import tempfile
import os

app = Flask(__name__)
CORS(app)

# ✅ Load dataset
df = pd.read_excel("plants.xlsx")

# ✅ Normalize column names
df.columns = df.columns.str.strip().str.lower()

# ✅ Rename inconsistent columns
rename_map = {
    "plant name": "plant",
    "fertilization type": "fertilization"
}
df = df.rename(columns=rename_map)

# ✅ Check required column
if "mood" not in df.columns:
    raise ValueError("Excel file must contain a 'mood' column")

@app.route("/recommend", methods=["POST"])
def recommend():
    """
    POST an image (from camera or file) → Detect emotion → Recommend plant
    """
    if "image" not in request.files:
        return jsonify({"error": "Please upload an image"}), 400

    # Save uploaded image temporarily
    file = request.files["image"]
    temp_path = os.path.join(tempfile.gettempdir(), file.filename)
    file.save(temp_path)

    try:
        # ✅ Analyze emotion using DeepFace
        result = DeepFace.analyze(img_path=temp_path, actions=['emotion'], enforce_detection=False)
        emotion = result[0]['dominant_emotion'].lower()

        # ✅ Match emotion with dataset mood
        match = df[df["mood"].str.lower() == emotion]

        if not match.empty:
            return jsonify({
                "detected_emotion": emotion,
                "recommendation": match.iloc[0].to_dict()
            })

        # ✅ If no exact match, use fuzzy matching
        all_moods = df["mood"].str.lower().unique().tolist()
        close = get_close_matches(emotion, all_moods, n=1, cutoff=0.5)

        if close:
            alt_match = df[df["mood"].str.lower() == close[0]]
            return jsonify({
                "detected_emotion": emotion,
                "note": f"No exact match for '{emotion}', showing closest: '{close[0]}'",
                "recommendation": alt_match.iloc[0].to_dict()
            })
        else:
            return jsonify({
                "detected_emotion": emotion,
                "error": f"No plant found for emotion '{emotion}'"
            })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        # Cleanup temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)


if __name__ == "__main__":
    app.run(debug=True)
