"""Flask API cho dự án nhận diện bệnh lá cây.

POST /api/predict: nhận ảnh ở trường form-data ``image`` và trả về JSON.
GET  /api/health: kiểm tra API đang hoạt động, không nạp mô hình CNN.

"""

from flask import Flask, request, jsonify, render_template
from PIL import Image, UnidentifiedImageError
from reference_library import get_reference_images

import base64
from io import BytesIO
from PIL import ImageOps

from image_processor import predict_image, predict_crop_image
from disease_info import get_disease_info, PLANT_NAMES

from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "app"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static")
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    """Kiểm tra Flask chạy được mà không cần nạp CNN."""
    return jsonify({"success": True, "message": "Backend dang hoat dong"})

@app.post("/predict")
def predict_page():
    uploaded_file = request.files.get("file")

    if uploaded_file is None or not uploaded_file.filename:
        return "Bạn chưa chọn ảnh", 400

    try:
        with Image.open(uploaded_file.stream) as image:
            if image.format not in ("JPEG", "PNG", "WEBP"):
                return "Chỉ hỗ trợ JPG, PNG hoặc WEBP", 400

            image.load()
            image_for_model = image.copy()

    except (UnidentifiedImageError, OSError, ValueError,
            Image.DecompressionBombError):
        return "Ảnh không hợp lệ", 400

    try:
        predictions = predict_crop_image(image_for_model)["top3"]

        top3 = []

        for item in predictions:
            info = get_disease_info(item["label"])

            top3.append({
                "name": info["plant_name"] + " – " + info["disease_name"],
                "confidence": item["score"]
            })

        main_info = get_disease_info(predictions[0]["label"])
        
        reference_images = []

        for item in predictions:
            info = get_disease_info(item["label"])

            images = get_reference_images(item["label"])

            for image_url in images:
                reference_images.append({
                    "label": item["label"],
                    "disease_name": info["disease_name"],
                    "url": image_url
                })


        preview = ImageOps.exif_transpose(image_for_model).convert("RGB")
        preview.thumbnail((480, 480))

        buffer = BytesIO()
        preview.save(buffer, format="JPEG", quality=85)

        image_url = (
            "data:image/jpeg;base64,"
            + base64.b64encode(buffer.getvalue()).decode("ascii")
        )

        return render_template(
            "result.html",
            image_url=image_url,
            top3=top3,
            prediction=main_info,
            reference_images=reference_images
        )

    except Exception:
        app.logger.exception("Lỗi phân tích ảnh")
        return "Không thể phân tích ảnh", 500

@app.post("/api/predict")
def predict():
    """Nhận ảnh, dự đoán Top 3 và bổ sung thông tin bệnh tiếng Việt."""
    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "Chua gui anh. Hay gui form-data voi ten truong la 'image'.",
        }), 400

    uploaded_file = request.files["image"]
    if not uploaded_file.filename:
        return jsonify({
            "success": False,
            "error": "Ban chua chon tep anh.",
        }), 400

    try:
        with Image.open(uploaded_file.stream) as image:
            if image.format not in ("JPEG", "PNG", "WEBP"):
                return jsonify({
                    "success": False,
                    "error": "Chi ho tro anh JPG, PNG hoac WEBP.",
                }), 400

            image.load() 
            image_for_model = image.copy()

    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return jsonify({
            "success": False,
            "error": "Tep tai len khong phai anh hop le hoac anh bi hong.",
        }), 400

    try:
        predictions = predict_image(image_for_model)
        if not predictions:
            raise ValueError("Mo hinh khong tra ve du doan.")

        top3 = []
        for item in predictions:
            info = get_disease_info(item["label"])
            top3.append({
                "label": item["label"],
                "plant_name": info["plant_name"],
                "disease_name": info["disease_name"],
                "score": item["score"],
            })

        first = predictions[0]
        main_result = get_disease_info(first["label"])
        main_result["confidence"] = first["score"]

        return jsonify({
            "success": True,
            "prediction": main_result,
            "top3": top3,
        })

    except Exception:
        app.logger.exception("Loi trong qua trinh du doan")
        return jsonify({
            "success": False,
            "error": "Khong the du doan anh luc nay. Kiem tra log Backend.",
        }), 500


@app.errorhandler(413)
def image_too_large(error):
    return jsonify({
        "success": False,
        "error": "Tep qua lon. Vui long chon anh khong qua 10 MB.",
    }), 413


@app.post("/api/predict/v2")
def predict_v2():
    uploaded_file = request.files.get("image")

    if uploaded_file is None or not uploaded_file.filename:
        return jsonify({
            "success": False,
            "error": "Ban chua chon anh."
        }), 400

    try:
        with Image.open(uploaded_file.stream) as image:
            if image.format not in ("JPEG", "PNG", "WEBP"):
                return jsonify({
                    "success": False,
                    "error": "Chi ho tro JPG, PNG, WEBP."
                }), 400

            image.load()
            image_for_model = image.copy()

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):
        return jsonify({
            "success": False,
            "error": "Anh khong hop le."
        }), 400

    try:
        result = predict_crop_image(image_for_model)

        
        top3 = []
        reference_images = []

        for item in result["top3"]:
            info = get_disease_info(item["label"])

            images = get_reference_images(item["label"])

            top3.append({
                **info,
                "score": item["score"],
                "raw_score": item["raw_score"],
                "reference_images": images
            })

            for image_url in images:
                reference_images.append({
                    "label": item["label"],
                    "disease_name": info["disease_name"],
                    "url": image_url
                })


        plant_code = result["plant_code"]

        return jsonify({
            "success": True,
            "plant": {
                "code": plant_code,
                "name": PLANT_NAMES.get(
                    plant_code, plant_code
                ),
                "confidence": result["plant_score"]
            },
            "prediction": top3[0],
            "top3": top3,
            "reference_images": reference_images,
            "score_note": (
                "score la diem chuan hoa trong nhom cay; "
                "raw_score la diem tren tat ca cac lop."
            )
        })

    except Exception:
        app.logger.exception("Loi API predict v2")

        return jsonify({
            "success": False,
            "error": "Khong the phan tich anh."
        }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
