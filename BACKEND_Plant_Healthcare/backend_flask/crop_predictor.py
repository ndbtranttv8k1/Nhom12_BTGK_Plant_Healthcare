"""
    Chon loai cay va Top 3 benh thuoc cung loai cay.

    scores: diem cua tat ca 38 lop CNN
    class_names: ten nhan dung thu tu dau ra CNN
    """
import numpy as np


def predict_crop_and_top3(scores, class_names):

    scores = np.asarray(scores, dtype=float).reshape(-1)

    if len(scores) != len(class_names):
        raise ValueError("So diem khong khop so nhan CNN.")

    if len(scores) == 0:
        raise ValueError("Danh sach nhan rong.")

    if not np.all(np.isfinite(scores)):
        raise ValueError("Diem du doan khong hop le.")

    if np.any(scores < 0) or np.sum(scores) <= 0:
        raise ValueError("Diem du doan phai khong am.")

    plant_groups = {}

    for index, label in enumerate(class_names):
        if "___" not in label:
            raise ValueError(f"Nhãn không hợp lệ: {label}")

        plant = label.split("___", 1)[0]
        plant_groups.setdefault(plant, []).append(index)

    plant_scores = {}

    for plant, indices in plant_groups.items():
        plant_scores[plant] = float(np.sum(scores[indices]))

    best_plant = max(plant_scores, key=plant_scores.get)

    selected_indices = plant_groups[best_plant]

    top_indices = sorted(
        selected_indices,
        key=lambda i: scores[i],
        reverse=True
    )[:3]

    plant_total = plant_scores[best_plant]
    all_total = float(np.sum(scores))

    top3 = []

    for index in top_indices:
        label = class_names[index]

        top3.append({
            "label": label,
            "score": round(
                float(scores[index]) / plant_total * 100, 2
            ),
            "raw_score": round(
                float(scores[index]) / all_total * 100, 2
            )
        })

    return {
        "plant_code": best_plant,
        "plant_score": round(
            plant_total / all_total * 100, 2
        ),
        "top3": top3
    }
