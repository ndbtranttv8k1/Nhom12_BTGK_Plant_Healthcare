"""Chọn loại cây và Top 3 bệnh thuộc cùng loại cây, kèm đánh giá độ tin cậy.

Quy ước điểm (đều tính theo %):
    raw_score : điểm thật của CNN trên TẤT CẢ 38 lớp  -> dùng để HIỂN THỊ cho người dùng.
    score     : raw_score chuẩn hóa lại trong nhóm cây được chọn.
                Với cây chỉ có 1 lớp (Soybean, Blueberry, Raspberry) score luôn = 100%
                nên KHÔNG phản ánh độ tin cậy; chỉ dùng để so sánh các bệnh trong cùng cây.
"""

import os

import numpy as np

MIN_TOP_RAW_SCORE = float(os.environ.get("PLANT_MIN_CONFIDENCE", "60"))

AMBIGUOUS_MARGIN = 20.0

SOFTMAX_SUM_TOLERANCE = 0.05


def _validate_scores(scores, class_names, require_probabilities):
    scores = np.asarray(scores, dtype=float).reshape(-1)

    if len(scores) != len(class_names):
        raise ValueError("So diem khong khop so nhan CNN.")

    if len(scores) == 0:
        raise ValueError("Danh sach nhan rong.")

    if not np.all(np.isfinite(scores)):
        raise ValueError("Diem du doan khong hop le.")

    if np.any(scores < 0) or np.sum(scores) <= 0:
        raise ValueError("Diem du doan phai khong am.")

    if require_probabilities and abs(float(np.sum(scores)) - 1.0) > SOFTMAX_SUM_TOLERANCE:
        raise ValueError(
            "Tong diem khac 1: model khong tra ve xac suat softmax "
            "(co the da dat nham file model)."
        )

    return scores


def predict_crop_and_top3(scores, class_names, require_probabilities=True):
    """Chọn loại cây và Top 3 bệnh thuộc cùng loại cây.

    scores: điểm của tất cả 38 lớp CNN
    class_names: tên nhãn đúng thứ tự đầu ra CNN
    """
    scores = _validate_scores(scores, class_names, require_probabilities)

    plant_groups = {}

    for index, label in enumerate(class_names):
        if "___" not in label:
            raise ValueError(f"Nhãn không hợp lệ: {label}")

        plant = label.split("___", 1)[0]
        plant_groups.setdefault(plant, []).append(index)

    plant_scores = {
        plant: float(np.sum(scores[indices]))
        for plant, indices in plant_groups.items()
    }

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
        top3.append({
            "label": class_names[index],
            "score": round(float(scores[index]) / plant_total * 100, 2),
            "raw_score": round(float(scores[index]) / all_total * 100, 2),
        })

    top_raw = top3[0]["raw_score"]

    # Lớp mạnh nhất KHÁC lớp đang đứng đầu (tìm trên cả 38 lớp, kể cả cây khác).
    best_index = top_indices[0]
    other_best = max(
        (float(scores[i]) / all_total * 100 for i in range(len(scores)) if i != best_index),
        default=0.0,
    )
    margin = round(top_raw - other_best, 2)

    reliable = top_raw >= MIN_TOP_RAW_SCORE
    warnings = []
    notes = []

    if not reliable:
        warnings.append(
            f"Độ tin cậy thấp ({top_raw:.1f}%). Kết quả chỉ mang tính tham khảo; "
            "hãy chụp lại một chiếc lá rõ nét, đủ sáng, nền đơn giản."
        )
        if margin < AMBIGUOUS_MARGIN:
            warnings.append(
                f"Hai khả năng đứng đầu rất gần nhau ({top_raw:.1f}% và "
                f"{other_best:.1f}%), mô hình khó phân biệt."
            )

    if len(selected_indices) == 1:
        notes.append(
            "Mô hình chỉ có duy nhất một lớp cho loại cây này nên không thể phân biệt "
            "được bệnh của nó. Đừng dựa vào kết quả này để kết luận cây khỏe mạnh."
        )

    return {
        "plant_code": best_plant,
        "plant_score": round(plant_total / all_total * 100, 2),
        "top3": top3,
        "confidence": top_raw,
        "margin": margin,
        "reliable": reliable,
        "warnings": warnings,
        "notes": notes,
        "thresholds": {
            "min_top_raw_score": MIN_TOP_RAW_SCORE,
            "ambiguous_margin": AMBIGUOUS_MARGIN,
        },
    }