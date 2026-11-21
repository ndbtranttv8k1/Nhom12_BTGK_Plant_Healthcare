
from crop_predictor import predict_crop_and_top3

labels = [
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Early_blight",
    "Tomato___healthy"
]

scores = [0.60, 0.20, 0.10, 0.05, 0.05]

result = predict_crop_and_top3(scores, labels)

print("Loai cay:", result["plant_code"])
print("Diem nhom cay:", result["plant_score"])

for item in result["top3"]:
    print(item["label"], item["score"], "%")

assert result["plant_code"] == "Potato"
assert len(result["top3"]) == 3
assert all(
    item["label"].startswith("Potato___")
    for item in result["top3"]
)

print("TEST PASSED")
