"""Xu ly anh la cay va du doan Top 3 bang mo hinh CNN da huan luyen.
Cau truc du kien:
    image_processor.py
    model/plant_model.h5
    model/class_indices.json
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from crop_predictor import predict_crop_and_top3

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "model" / "model.h5"
LABELS_PATH = PROJECT_DIR / "model" / "class_indices.json"
IMAGE_SIZE = (224, 224)

@lru_cache(maxsize=1)
def load_class_names():
    if not LABELS_PATH.is_file():
        raise FileNotFoundError(f"Khong tim thay file nhan: {LABELS_PATH}")

    with LABELS_PATH.open("r", encoding="utf-8") as file:
        class_indices = json.load(file)

    labels = [class_indices[str(i)] for i in range(len(class_indices))]
    return labels

@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Khong tim thay model CNN: {MODEL_PATH}")

    import tensorflow as tf

    model = tf.keras.models.load_model(str(MODEL_PATH), compile=False)
    number_of_classes = int(model.output_shape[-1])

    if number_of_classes != len(load_class_names()):
        raise ValueError("So lop dau ra cua model khong khop voi file nhan.")

    return model


def preprocess_image(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    image = image.resize(IMAGE_SIZE)

    image_array = np.asarray(image, dtype=np.float32) / 255.0
    image_batch = np.expand_dims(image_array, axis=0)
    return image_batch


def predict_image(image):
    image_batch = preprocess_image(image)
    model = load_model()
    scores = np.asarray(model.predict(image_batch, verbose=0))[0]
    labels = load_class_names()

    if scores.ndim != 1 or len(scores) != len(labels):
        raise ValueError("Ket qua CNN khong khop voi 38 nhan phan loai.")
    if not np.all(np.isfinite(scores)):
        raise ValueError("Model tra ve gia tri du doan khong hop le.")

    top_indices = np.argsort(scores)[::-1][:3]
    results = []

    for index in top_indices:
        results.append({
            "label": labels[int(index)],
            "score": round(float(scores[index]) * 100, 2),
        })

    return results

def predict_crop_image(image):
    """
    Chay CNN va chon Top 3 theo loai cay.
    Khong thay doi ham predict_image cu.
    """
    image_batch = preprocess_image(image)

    model = load_model()
    scores = np.asarray(
        model.predict(image_batch, verbose=0)
    )[0]

    labels = load_class_names()

    return predict_crop_and_top3(scores, labels)


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print('Cach dung: python image_processor.py "duong_dan_anh.jpg"')
        sys.exit(1)

    with Image.open(sys.argv[1]) as input_image:
        predictions = predict_image(input_image)

    print("TOP 3 KET QUA DU DOAN:")
    for i, item in enumerate(predictions, start=1):
        print(f"{i}. {item['label']}: {item['score']:.2f}%")
