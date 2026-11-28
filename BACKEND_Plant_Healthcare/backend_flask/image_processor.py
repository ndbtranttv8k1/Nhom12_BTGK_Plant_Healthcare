"""Xu ly anh la cay va du doan Top 3 bang mo hinh CNN da huan luyen.

Cau truc du kien:
    image_processor.py
    model/model.h5              (hoac dat duong dan khac bang bien moi truong PLANT_MODEL_PATH)
    model/class_indices.json
    model/model_meta.json       (tuy chon nhung NEN co - xem phan "Kiem tra phien ban model")

Kiem tra phien ban model
------------------------
Hai model khac nhau cung ten 'model.h5' va cung 38 dau ra nen rat de dat nham.
De tranh, hay tao file model_meta.json chua ma SHA-256 cua model dang dung:

    python image_processor.py --write-meta "plant_cnn_bn" "v2"

Tu do tro di, neu file model.h5 bi doi sang file khac, backend se bao loi ngay
thay vi am tham chay bang model sai. Xem model dang chay: GET /api/model-info.

Tien xu ly theo tung model
--------------------------
Moi model can chuan hoa anh khac nhau, dung sai se lam giam do chinh xac mot cach am tham:
    "div255"   : pixel / 255            (CNN tu xay: model cu va model.h5 hien tai)
    "minus1_1" : pixel / 127.5 - 1      (MobileNetV2 transfer learning: model_1.h5)
Gia tri nay duoc luu trong model_meta.json (truong "preprocess"). Neu thieu, backend
doan theo kien truc model (co MobileNetV2 -> minus1_1) va ghi canh bao vao log.
"""

import hashlib
import json
import logging
import os
import sys
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from crop_predictor import predict_crop_and_top3

logger = logging.getLogger(__name__)

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(
    os.environ.get("PLANT_MODEL_PATH", PROJECT_DIR / "model" / "model.h5")
)
LABELS_PATH = PROJECT_DIR / "model" / "class_indices.json"
META_PATH = MODEL_PATH.with_name("model_meta.json")
IMAGE_SIZE = (224, 224)
PREPROCESS_MODES = ("div255", "minus1_1")


# --------------------------------------------------------------------------- #
# Nhan lop
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=1)
def load_class_names():
    if not LABELS_PATH.is_file():
        raise FileNotFoundError(f"Khong tim thay file nhan: {LABELS_PATH}")

    with LABELS_PATH.open("r", encoding="utf-8") as file:
        class_indices = json.load(file)

    labels = [class_indices[str(i)] for i in range(len(class_indices))]
    return labels


# --------------------------------------------------------------------------- #
# Kiem tra phien ban model (khong can TensorFlow)
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=4)
def _sha256_cached(path, size, mtime):
    """Tinh SHA-256 mot lan cho moi (file, kich thuoc, thoi gian sua)."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def model_sha256():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Khong tim thay model CNN: {MODEL_PATH}")
    stat = MODEL_PATH.stat()
    return _sha256_cached(str(MODEL_PATH), stat.st_size, stat.st_mtime_ns)


def read_model_meta():
    """Doc model_meta.json. Tra ve None neu chua co."""
    if not META_PATH.is_file():
        return None
    try:
        meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"model_meta.json khong phai JSON hop le: {error}") from error
    if not isinstance(meta, dict):
        raise ValueError("model_meta.json phai la mot JSON object.")
    return meta


def verify_model_file():
    """Doi chieu model.h5 voi model_meta.json.

    Tra ve True (khop), None (chua co meta nen khong kiem tra duoc).
    Nem ValueError neu file model khong khop meta (dat nham model).
    """
    meta = read_model_meta()
    expected = (meta or {}).get("sha256")
    if not expected:
        return None

    actual = model_sha256()
    if actual.lower() != str(expected).lower():
        raise ValueError(
            f"File {MODEL_PATH.name} KHONG khop model_meta.json "
            f"(dang co sha256={actual[:12]}..., can {str(expected)[:12]}...). "
            "Co the da dat nham file model."
        )
    return True


def detect_preprocess_mode():
    """Doan cach chuan hoa theo kien truc trong file .h5 (khong can TensorFlow)."""
    try:
        import h5py

        with h5py.File(MODEL_PATH, "r") as file:
            config = file.attrs.get("model_config")
        if isinstance(config, bytes):
            config = config.decode("utf-8")
        if config and "mobilenetv2" in config.lower():
            return "minus1_1"
    except Exception:
        logger.exception("Khong doc duoc kien truc model de doan tien xu ly")
    return "div255"


@lru_cache(maxsize=1)
def get_preprocess_mode():
    """Cach chuan hoa anh cua model dang dung: lay tu model_meta.json, thieu thi doan."""
    try:
        meta = read_model_meta() or {}
    except ValueError:
        meta = {}

    mode = meta.get("preprocess")
    if mode in PREPROCESS_MODES:
        return mode
    if mode is not None:
        raise ValueError(
            f'model_meta.json: "preprocess" phai la mot trong {PREPROCESS_MODES}, '
            f"khong phai {mode!r}."
        )

    mode = detect_preprocess_mode()
    logger.warning(
        'model_meta.json chua co "preprocess" - tam doan la "%s" theo kien truc model. '
        "Chay lai: python image_processor.py --write-meta",
        mode,
    )
    return mode


def get_model_info():
    """Thong tin model dang dung. Khong nap TensorFlow nen goi nhanh duoc."""
    info = {
        "path": str(MODEL_PATH),
        "exists": MODEL_PATH.is_file(),
        "name": None,
        "version": None,
        "verified": None,
        "preprocess": None,
    }
    if not info["exists"]:
        return info

    stat = MODEL_PATH.stat()
    info["size_mb"] = round(stat.st_size / 1024 / 1024, 2)
    info["modified"] = datetime.fromtimestamp(
        stat.st_mtime, tz=timezone.utc
    ).isoformat(timespec="seconds")
    info["sha256"] = model_sha256()
    try:
        info["preprocess"] = get_preprocess_mode()
    except ValueError as error:
        info["meta_error"] = str(error)

    try:
        meta = read_model_meta()
    except ValueError as error:
        info["meta_error"] = str(error)
        meta = None

    if meta:
        info["name"] = meta.get("name")
        info["version"] = meta.get("version")
        try:
            info["verified"] = verify_model_file()
        except ValueError as error:
            info["verified"] = False
            info["meta_error"] = str(error)
    return info


def write_model_meta(name=None, version=None, preprocess=None):
    """Ghi model_meta.json cho model dang dat o MODEL_PATH."""
    if preprocess is not None and preprocess not in PREPROCESS_MODES:
        raise ValueError(f"preprocess phai la mot trong {PREPROCESS_MODES}")
    meta = {
        "name": name or MODEL_PATH.stem,
        "version": version or "v1",
        "preprocess": preprocess or detect_preprocess_mode(),
        "sha256": model_sha256(),
        "size_bytes": MODEL_PATH.stat().st_size,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    META_PATH.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    get_preprocess_mode.cache_clear()
    return meta


# --------------------------------------------------------------------------- #
# Nap model
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Khong tim thay model CNN: {MODEL_PATH}")

    # Phat hien dat nham file model TRUOC khi mat thoi gian nap TensorFlow.
    verified = verify_model_file()
    if verified is None:
        logger.warning(
            "Chua co %s - khong the xac minh dang dung dung model. "
            "Chay: python image_processor.py --write-meta",
            META_PATH.name,
        )

    import tensorflow as tf

    model = tf.keras.models.load_model(str(MODEL_PATH), compile=False)

    input_size = tuple(model.input_shape[1:3])
    if input_size != IMAGE_SIZE:
        raise ValueError(
            f"Model nhan anh {input_size} nhung backend dang resize {IMAGE_SIZE}."
        )

    number_of_classes = int(model.output_shape[-1])
    if number_of_classes != len(load_class_names()):
        raise ValueError("So lop dau ra cua model khong khop voi file nhan.")

    meta = read_model_meta() or {}
    logger.info(
        "Da nap model %s %s (%s tham so, tien xu ly=%s, sha256=%s)",
        meta.get("name", MODEL_PATH.name),
        meta.get("version", "?"),
        f"{model.count_params():,}",
        get_preprocess_mode(),
        model_sha256()[:12],
    )
    return model


# --------------------------------------------------------------------------- #
# Tien xu ly + du doan
# --------------------------------------------------------------------------- #
def preprocess_image(image):
    # Resize 224x224 roi chuan hoa theo dung cach luc huan luyen (xem get_preprocess_mode).
    image = ImageOps.exif_transpose(image).convert("RGB")
    image = image.resize(IMAGE_SIZE)

    image_array = np.asarray(image, dtype=np.float32)
    if get_preprocess_mode() == "minus1_1":
        image_array = image_array / 127.5 - 1.0
    else:
        image_array = image_array / 255.0

    image_batch = np.expand_dims(image_array, axis=0)
    return image_batch


def _predict_scores(image):
    """Chay CNN va tra ve (diem 38 lop, ten 38 nhan). Dung chung cho moi ham du doan."""
    image_batch = preprocess_image(image)
    model = load_model()
    scores = np.asarray(model.predict(image_batch, verbose=0))[0]
    labels = load_class_names()

    if scores.ndim != 1 or len(scores) != len(labels):
        raise ValueError("Ket qua CNN khong khop voi 38 nhan phan loai.")
    if not np.all(np.isfinite(scores)):
        raise ValueError("Model tra ve gia tri du doan khong hop le.")

    return scores, labels


def predict_image(image):
    """Top 3 lop co diem cao nhat tren ca 38 lop (khong gom nhom theo cay)."""
    scores, labels = _predict_scores(image)

    top_indices = np.argsort(scores)[::-1][:3]
    results = []

    for index in top_indices:
        results.append({
            "label": labels[int(index)],
            "score": round(float(scores[index]) * 100, 2),
        })

    return results


def predict_crop_image(image):
    """Chon loai cay, Top 3 benh cung cay, kem raw_score va canh bao do tin cay."""
    scores, labels = _predict_scores(image)
    result = predict_crop_and_top3(scores, labels)

    try:
        meta = read_model_meta() or {}
    except ValueError:
        meta = {}
    result["model_version"] = (
        f"{meta['name']} {meta.get('version', '')}".strip() if meta.get("name") else None
    )
    return result


if __name__ == "__main__":
    usage = (
        'Cach dung:\n'
        '  python image_processor.py "duong_dan_anh.jpg"         # du doan thu\n'
        '  python image_processor.py --info                      # xem model dang dung\n'
        '  python image_processor.py --write-meta [ten] [phien_ban] [div255|minus1_1]'
        '                                                        # ghi model_meta.json'
    )

    if len(sys.argv) < 2:
        print(usage)
        sys.exit(1)

    if sys.argv[1] == "--info":
        print(json.dumps(get_model_info(), ensure_ascii=False, indent=2))
        sys.exit(0)

    if sys.argv[1] == "--write-meta":
        name = sys.argv[2] if len(sys.argv) > 2 else None
        version = sys.argv[3] if len(sys.argv) > 3 else None
        preprocess = sys.argv[4] if len(sys.argv) > 4 else None
        print(json.dumps(write_model_meta(name, version, preprocess), ensure_ascii=False, indent=2))
        print(f"\nDa ghi {META_PATH}")
        sys.exit(0)

    with Image.open(sys.argv[1]) as input_image:
        result = predict_crop_image(input_image)

    print(f"LOAI CAY: {result['plant_code']} (chac chan nhom cay: {result['plant_score']:.2f}%)")
    print("TOP 3 KET QUA DU DOAN (raw_score = diem tren ca 38 lop):")
    for i, item in enumerate(result["top3"], start=1):
        print(f"{i}. {item['label']}: raw {item['raw_score']:.2f}% | trong nhom {item['score']:.2f}%")
    print("DO TIN CAY:", "TOT" if result["reliable"] else "THAP")
    for text in result["warnings"] + result["notes"]:
        print(" !", text)
