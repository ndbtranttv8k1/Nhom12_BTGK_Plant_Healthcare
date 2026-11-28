"""Flask API cho dự án nhận diện bệnh lá cây.
Cả ba endpoint dự đoán dùng CHUNG một logic (predict_crop_image) nên cùng một ảnh
luôn cho cùng một kết quả. Điểm hiển thị là ``raw_score`` (điểm thật trên cả 38 lớp).
"""

import base64
from io import BytesIO
from pathlib import Path

from flask import Flask, request, jsonify, render_template
from PIL import Image, ImageOps, UnidentifiedImageError

from disease_info import get_disease_info, PLANT_NAMES
from image_processor import predict_crop_image, get_model_info
from reference_library import get_reference_images

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "app"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static")
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def log_model_status():
    """Ghi log model đang dùng ngay khi khởi động để phát hiện đặt nhầm file model."""
    try:
        info = get_model_info()
    except Exception:
        app.logger.exception("Khong doc duoc thong tin model")
        return

    if not info["exists"]:
        app.logger.error("Khong tim thay model: %s", info["path"])
    elif info["verified"] is False:
        app.logger.error("MODEL SAI PHIEN BAN: %s", info.get("meta_error"))
    elif info["verified"] is None:
        app.logger.warning(
            "Model %s chua co model_meta.json nen khong xac minh duoc phien ban "
            "(sha256=%s). Chay: python image_processor.py --write-meta",
            info["path"], info["sha256"][:12],
        )
    else:
        app.logger.info(
            "Model: %s %s (sha256=%s)", info["name"], info["version"], info["sha256"][:12]
        )


log_model_status()

ALLOWED_FORMATS = ("JPEG", "PNG", "WEBP")

PAGE_ERRORS = {
    "missing": "Bạn chưa chọn ảnh",
    "format": "Chỉ hỗ trợ JPG, PNG hoặc WEBP",
    "invalid": "Ảnh không hợp lệ",
}

API_ERRORS = {
    "missing": "Ban chua chon tep anh.",
    "format": "Chi ho tro anh JPG, PNG hoac WEBP.",
    "invalid": "Tep tai len khong phai anh hop le hoac anh bi hong.",
}

class UploadError(Exception):
    """Lỗi ảnh tải lên. ``code`` là một trong: missing, format, invalid."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def load_uploaded_image(uploaded_file):
    """Đọc và kiểm tra ảnh tải lên, trả về bản sao ảnh đã nạp hẳn vào bộ nhớ."""
    if uploaded_file is None or not uploaded_file.filename:
        raise UploadError("missing")

    try:
        with Image.open(uploaded_file.stream) as image:
            if image.format not in ALLOWED_FORMATS:
                raise UploadError("format")

            image.load()
            return image.copy()

    except UploadError:
        raise
    except (UnidentifiedImageError, OSError, ValueError,
            Image.DecompressionBombError):
        raise UploadError("invalid")


def build_top3(result):
    """Ghép thông tin bệnh tiếng Việt + ảnh tham khảo vào Top 3 của CNN.

    Trả về (top3, reference_images):
        top3 : mỗi phần tử gồm thông tin bệnh + score + raw_score + reference_images
        reference_images : danh sách phẳng (label, disease_name, url) cho trang kết quả
    """
    top3 = []
    reference_images = []

    for item in result["top3"]:
        info = get_disease_info(item["label"])
        images = get_reference_images(item["label"])

        top3.append({
            **info,
            "score": item["score"],          # chuẩn hóa trong nhóm cây (CHỈ để so sánh bệnh)
            "raw_score": item["raw_score"],  # điểm thật trên 38 lớp (dùng để hiển thị)
            "reference_images": images,
        })

        for image_url in images:
            reference_images.append({
                "label": item["label"],
                "disease_name": info["disease_name"],
                "url": image_url,
            })

    return top3, reference_images


def confidence_fields(result):
    """Các trường độ tin cậy dùng chung cho mọi phản hồi."""
    return {
        "reliable": result["reliable"],
        "warnings": result["warnings"],
        "notes": result["notes"],
    }

@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    """Kiểm tra Flask chạy được mà không cần nạp CNN."""
    return jsonify({"success": True, "message": "Backend dang hoat dong"})


@app.get("/api/model-info")
def model_info():
    """Cho biết đang dùng file model nào, để phát hiện đặt nhầm model."""
    try:
        info = get_model_info()
    except Exception:
        app.logger.exception("Loi doc thong tin model")
        return jsonify({"success": False, "error": "Khong doc duoc thong tin model."}), 500

    return jsonify({"success": True, "model": info})


@app.post("/predict")
def predict_page():
    try:
        image_for_model = load_uploaded_image(request.files.get("file"))
    except UploadError as error:
        return PAGE_ERRORS[error.code], 400

    try:
        result = predict_crop_image(image_for_model)
        top3_full, reference_images = build_top3(result)

        # Trang kết quả hiển thị raw_score (điểm thật), không phải điểm chuẩn hóa trong nhóm.
        top3 = [
            {
                "name": item["plant_name"] + " – " + item["disease_name"],
                "confidence": item["raw_score"],
                "score_in_plant": item["score"],
            }
            for item in top3_full
        ]

        main_info = get_disease_info(result["top3"][0]["label"])
        main_info["confidence"] = result["top3"][0]["raw_score"]
        main_info.update(confidence_fields(result))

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
            reference_images=reference_images,
            plant_name=PLANT_NAMES.get(result["plant_code"], result["plant_code"]),
            plant_score=result["plant_score"],
            **confidence_fields(result),
        )

    except Exception:
        app.logger.exception("Lỗi phân tích ảnh")
        return "Không thể phân tích ảnh", 500

@app.post("/api/predict")
def predict():
    """Nhận ảnh, dự đoán Top 3 (cùng loại cây) và bổ sung thông tin bệnh tiếng Việt."""
    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "Chua gui anh. Hay gui form-data voi ten truong la 'image'.",
        }), 400

    try:
        image_for_model = load_uploaded_image(request.files["image"])
    except UploadError as error:
        return jsonify({"success": False, "error": API_ERRORS[error.code]}), 400

    try:
        result = predict_crop_image(image_for_model)
        if not result["top3"]:
            raise ValueError("Mo hinh khong tra ve du doan.")

        top3 = []
        for item in result["top3"]:
            info = get_disease_info(item["label"])
            top3.append({
                "label": item["label"],
                "plant_name": info["plant_name"],
                "disease_name": info["disease_name"],
                "score": item["raw_score"],  # diem that tren 38 lop (giong y nghia ban cu)
            })

        first = result["top3"][0]
        main_result = get_disease_info(first["label"])
        main_result["confidence"] = first["raw_score"]

        return jsonify({
            "success": True,
            "prediction": main_result,
            "top3": top3,
            **confidence_fields(result),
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
    try:
        image_for_model = load_uploaded_image(request.files.get("image"))
    except UploadError as error:
        return jsonify({"success": False, "error": API_ERRORS[error.code]}), 400

    try:
        result = predict_crop_image(image_for_model)
        top3, reference_images = build_top3(result)

        plant_code = result["plant_code"]

        return jsonify({
            "success": True,
            "plant": {
                "code": plant_code,
                "name": PLANT_NAMES.get(plant_code, plant_code),
                "confidence": result["plant_score"],
            },
            "prediction": top3[0],
            "top3": top3,
            "reference_images": reference_images,
            "confidence": result["confidence"],
            "margin": result["margin"],
            "thresholds": result["thresholds"],
            "model_version": result.get("model_version"),
            **confidence_fields(result),
            "score_note": (
                "raw_score la diem that tren tat ca 38 lop (dung de hien thi); "
                "score chi la diem chuan hoa trong nhom cay de so sanh cac benh voi nhau, "
                "luon bang 100 voi cay chi co 1 lop nen khong phan anh do tin cay."
            )
        })

    except Exception:
        app.logger.exception("Loi API predict v2")

        return jsonify({
            "success": False,
            "error": "Khong the phan tich anh."
        }), 500


@app.get("/result")
def result_page():
    return render_template("result.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)