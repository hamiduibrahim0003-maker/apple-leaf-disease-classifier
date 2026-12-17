
import os
import uuid
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from huggingface_hub import hf_hub_download
from ultralytics import YOLO

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Download trained model from Hugging Face if not available locally
MODEL_PATH = os.path.join(BASE_DIR, "models", "best.pt")

if not os.path.exists(MODEL_PATH):
    MODEL_PATH = hf_hub_download(
        repo_id="hamiduibrahim/apple-leaf-disease-classifier",
        filename="best.pt"
    )

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

# Load trained model once
model = YOLO(MODEL_PATH)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only JPG, JPEG and PNG images are allowed"}), 400

    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    filepath = os.path.join(UPLOAD_FOLDER, unique_filename)

    try:
        file.save(filepath)

        results = model.predict(
            source=filepath,
            device="cpu",
            verbose=False
        )

        probabilities = results[0].probs
        class_id = int(probabilities.top1)

        predicted_class = model.names[class_id]
        confidence = float(probabilities.top1conf) * 100

        return jsonify({
            "success": True,
            "predicted_disease": predicted_class,
            "confidence": round(confidence, 2)
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
