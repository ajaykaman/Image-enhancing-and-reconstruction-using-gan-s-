from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import subprocess
import time
import shutil

app = Flask(__name__)
CORS(app)

# ------------------ PATHS ------------------
BASE = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN"

UPLOAD_FOLDER = os.path.join(BASE, "inputs")
OUTPUT_FOLDER = os.path.join(BASE, "my_outputs")
STYLEGAN_DIR = os.path.join(BASE, "pipeline2", "stylegan2-ada-pytorch")
STYLEGAN_IMAGE_FOLDER = os.path.join(STYLEGAN_DIR, "image")
STYLEGAN_FINALIZED = os.path.join(STYLEGAN_DIR, "finalized_output")

# ------------------ ENSURE FOLDERS ------------------
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(STYLEGAN_IMAGE_FOLDER, exist_ok=True)
os.makedirs(STYLEGAN_FINALIZED, exist_ok=True)

# ------------------ PYTHON EXECUTABLES ------------------
REALESRGAN_PY = os.path.join(BASE, "venv", "Scripts", "python.exe")
STYLEGAN_PY = os.path.join(BASE, "pipeline2", "stylegan_env", "Scripts", "python.exe")

# ------------------ SCRIPTS ------------------
REALESRGAN_SCRIPT = os.path.join(BASE, "inference_realesrgan.py")
STYLEGAN_SCRIPT = os.path.join(STYLEGAN_DIR, "exes.py")

# ------------------ SERVE FILES ------------------
@app.route("/my_outputs/<path:filename>")
def serve_denoised(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

@app.route("/reconstructed/<path:filename>")
def serve_reconstructed(filename):
    return send_from_directory(STYLEGAN_FINALIZED, filename)

# ------------------ UPLOAD ROUTE ------------------
@app.route("/upload", methods=["POST"])
def upload():
    if "image" not in request.files:
        return jsonify({"error": "No image"}), 400

    file = request.files["image"]
    filename = file.filename
    input_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(input_path)
    print("Uploaded:", input_path)

    # ------------------ RUN REAL-ESRGAN ------------------
    cmd = [
        REALESRGAN_PY,
        REALESRGAN_SCRIPT,
        "-n", "RealESRGAN_x4plus",
        "-i", input_path,
        "--output", OUTPUT_FOLDER,
        "--outscale", "4",
        "--fp32"
    ]
    subprocess.run(cmd, check=True)

    # ------------------ FIND OUTPUT FILE ------------------
    base = os.path.splitext(filename)[0]
    denoised = base + "_out.png"
    denoised_path = os.path.join(OUTPUT_FOLDER, denoised)

    if not os.path.exists(denoised_path):
        return jsonify({"error": "Denoised image not created"}), 500

    print("Denoised:", denoised_path)

    # ------------------ COPY TO STYLEGAN IMAGE FOLDER ------------------
    shutil.copy(denoised_path, STYLEGAN_IMAGE_FOLDER)
    print("Copied to StyleGAN myout folder")

    # ------------------ RUN STYLEGAN ------------------
    subprocess.run(
        [STYLEGAN_PY, STYLEGAN_SCRIPT],
        cwd=STYLEGAN_DIR,
        check=True
    )

    # ------------------ WAIT FOR finalized_output ------------------
    reconstructed_file = None
    for _ in range(40):
        files = os.listdir(STYLEGAN_FINALIZED)
        if files:
            # pick the latest file
            files.sort(key=lambda x: os.path.getmtime(os.path.join(STYLEGAN_FINALIZED, x)), reverse=True)
            reconstructed_file = files[0]
            break
        time.sleep(1)

    if not reconstructed_file:
        return jsonify({"error": "Reconstruction failed"}), 500

    print("Reconstruction completed:", reconstructed_file)

    # ------------------ RETURN URLs ------------------
    return jsonify({
        "denoised": f"http://127.0.0.1:5000/my_outputs/{denoised}",
        "reconstructed": f"http://127.0.0.1:5000/reconstructed/{reconstructed_file}"
    })

# ------------------ RUN SERVER ------------------
if __name__ == "__main__":
    app.run(port=5000)
