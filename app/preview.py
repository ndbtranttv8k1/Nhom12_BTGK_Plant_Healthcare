import os, uuid, time
from flask import Flask, render_template, request, send_from_directory, jsonify
from werkzeug.utils import secure_filename
app = Flask(__name__)
from urllib.parse import quote

def get_reference_images(class_name, limit=3):
    name = os.path.basename(str(class_name))
    folder = os.path.join(app.static_folder, "reference_images", name)
    if not os.path.isdir(folder):
        return []
    files = sorted(f for f in os.listdir(folder)
                   if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    return [f"/static/reference_images/{quote(name)}/{quote(f)}" for f in files[:limit]]

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    file = request.files.get("file")
    if file is None or file.filename == "":
        return "Chưa chọn ảnh", 400

    filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    file.save(os.path.join(UPLOAD_DIR, filename))

    # TODO: 
    top3 = [
        {"name": "Apple___Black_rot", "confidence": 87.5},
        {"name": "Apple___Apple_scab", "confidence": 8.2},
        {"name": "Apple___Cedar_apple_rust", "confidence": 2.1},
    ]

    return render_template("result.html",
                           image_url=f"/uploads/{filename}",
                           top3=top3)

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/result")
def result():
     top3 = [
        {"name": "Apple___Black_rot", "confidence": 87.5},
        {"name": "Apple___Apple_scab", "confidence": 8.2},
        {"name": "Apple___Cedar_apple_rust", "confidence": 2.1},
    ]
     return render_template("result.html", image_url="", top3=top3)

@app.route("/api/predict/v2", methods=["POST"])
def fake_predict():
    time.sleep(1)  

    return jsonify({
        "plant": "Apple",
        "prediction": {
            "name": "Apple___Black_rot",
            "symptoms": [
                "Đốm nâu tím nhỏ trên lá, lớn dần thành vết tròn có viền sẫm",
                "Quả thối đen, khô cứng và nhăn lại",
                "Cành xuất hiện vết loét, vỏ bong tróc",
            ],
            "care": [
                "Cắt bỏ cành, lá và quả bị bệnh rồi tiêu hủy",
                "Phun thuốc diệt nấm theo hướng dẫn trên nhãn",
                "Tỉa cành cho vườn thông thoáng, tránh để đọng nước",
            ],
        },
        "top3": [
            {"name": "Apple___Black_rot", "confidence": 87.5},
            {"name": "Apple___Apple_scab", "confidence": 8.2},
            {"name": "Apple___Cedar_apple_rust", "confidence": 2.1},
        ],
        "reference_images": get_reference_images("Apple___Black_rot"),
        "score_note": "Dữ liệu giả để xem trước giao diện.",
    })
    
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)