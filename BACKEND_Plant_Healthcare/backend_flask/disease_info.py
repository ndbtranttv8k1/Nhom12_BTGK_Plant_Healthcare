# Thong tin benh la cay cho 38 nhan PlantVillage.

import json
from pathlib import Path

PLANT_NAMES = {
    "Apple": "Táo",
    "Blueberry": "Việt quất",
    "Cherry_(including_sour)": "Anh đào",
    "Corn_(maize)": "Ngô (bắp)",
    "Grape": "Nho",
    "Orange": "Cam",
    "Peach": "Đào",
    "Pepper,_bell": "Ớt chuông",
    "Potato": "Khoai tây",
    "Raspberry": "Mâm xôi đỏ",
    "Soybean": "Đậu tương (đậu nành)",
    "Squash": "Bí",
    "Strawberry": "Dâu tây",
    "Tomato": "Cà chua",
}
# symptoms: trieu chung thuong gap (khong du de chan doan chac chan).
# care: cac buoc cham soc va phong ngua co ban.
DISEASE_DETAILS = {
    "Apple___Apple_scab": {
        "disease_name": "Bệnh ghẻ táo",
        "symptoms": "Trên lá xuất hiện đốm màu xanh ô liu hoặc nâu sẫm, đôi khi có bề mặt như nhung; lá có thể biến dạng và rụng sớm.",
        "care": [
            "Thu gom lá rụng và tàn dư mang bệnh, không để tích tụ dưới gốc.",
            "Tỉa cành để tán cây thông thoáng; theo dõi bệnh khi thời tiết ẩm.",
        ],
    },
    "Apple___Black_rot": {
        "disease_name": "Bệnh thối đen trên táo",
        "symptoms": "Lá có đốm nâu lan rộng, đôi khi thấy các vòng đồng tâm; quả có thể bị thối và teo đen.",
        "care": [
            "Loại bỏ quả hỏng, cành khô và bộ phận có dấu hiệu nhiễm bệnh.",
            "Giữ vườn sạch, tỉa cành và hạn chế tạo vết thương trên cây.",
        ],
    },
    "Apple___Cedar_apple_rust": {
        "disease_name": "Bệnh gỉ sắt táo",
        "symptoms": "Mặt trên lá có đốm vàng cam; mặt dưới có thể xuất hiện cấu trúc dạng sợi hoặc nốt gỉ.",
        "care": [
            "Kiểm tra và xử lý lá bị nhiễm nặng, vệ sinh vườn.",
            "Theo dõi nguồn bệnh trên cây ký chủ phụ thuộc nhóm bách/xù (nếu có) và hỏi cán bộ chuyên môn về quản lý bệnh.",
        ],
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "disease_name": "Bệnh phấn trắng trên anh đào",
        "symptoms": "Trên lá và chồi non xuất hiện lớp bột trắng; lá có thể quăn, nhỏ hoặc phát triển kém.",
        "care": [
            "Tỉa cành, tạo độ thông thoáng và tránh để tán lá quá rậm.",
            "Kiểm tra chồi non thường xuyên; loại bỏ bộ phận nhiễm nặng theo hướng dẫn tại địa phương.",
        ],
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "disease_name": "Bệnh đốm lá xám trên ngô",
        "symptoms": "Vết bệnh hình chữ nhật thuôn dài, màu xám hoặc nâu nhạt, thường bị giới hạn bởi các gân lá.",
        "care": [
            "Luân canh cây trồng và xử lý tàn dư ngô sau thu hoạch.",
            "Ưu tiên giống ít nhiễm bệnh, theo dõi ruộng khi độ ẩm cao.",
        ],
    },
    "Corn_(maize)___Common_rust_": {
        "disease_name": "Bệnh gỉ sắt thông thường trên ngô",
        "symptoms": "Có nhiều ổ gỉ nhỏ nhô lên, màu nâu đỏ hoặc cam trên hai mặt lá; lá nặng bệnh có thể vàng và khô.",
        "care": [
            "Thường xuyên kiểm tra lá để phát hiện bệnh sớm.",
            "Sử dụng giống phù hợp có khả năng chống chịu và vệ sinh đồng ruộng sau vụ.",
        ],
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "disease_name": "Bệnh cháy lá lớn phía Bắc trên ngô",
        "symptoms": "Lá xuất hiện vết cháy dài, màu nâu xám, thường có hình dạng giống điếu xì gà; vết bệnh có thể nhập lại.",
        "care": [
            "Luân canh và quản lý tàn dư cây bệnh sau thu hoạch.",
            "Chọn giống chống chịu và duy trì mật độ gieo trồng hợp lý.",
        ],
    },
    "Grape___Black_rot": {
        "disease_name": "Bệnh thối đen trên nho",
        "symptoms": "Lá có đốm nâu viền sẫm, đôi khi có chấm đen nhỏ; quả nhiễm bệnh có thể khô quắt thành màu đen.",
        "care": [
            "Thu gom quả khô, lá và cành bị bệnh để giảm nguồn lây.",
            "Tỉa tán, buộc dây leo gọn và giữ giàn nho thông thoáng.",
        ],
    },
    "Grape___Esca_(Black_Measles)": {
        "disease_name": "Bệnh Esca (đốm đen quả nho)",
        "symptoms": "Lá có những dải vàng hoặc đỏ xen kẽ vùng hoại tử giữa các gân; quả đôi khi có nhiều đốm sẫm nhỏ.",
        "care": [
            "Theo dõi các cành suy yếu, ghi nhận mức độ bệnh và tránh gây thương tích khi cắt tỉa.",
            "Nhờ cán bộ chuyên môn đánh giá thân gỗ và hướng xử lý; bệnh không có biện pháp chữa khỏi đơn giản.",
        ],
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "disease_name": "Bệnh cháy lá, đốm lá Isariopsis trên nho",
        "symptoms": "Trên lá có các mảng nâu hình góc cạnh, thường được giới hạn bởi gân lá; lá nặng có thể khô và rụng.",
        "care": [
            "Thu gom lá bệnh và vệ sinh khu vực trồng.",
            "Tỉa cành cho thông thoáng, hạn chế để lá ẩm kéo dài.",
        ],
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "disease_name": "Bệnh vàng lá gân xanh (Huanglongbing) trên cam",
        "symptoms": "Lá vàng loang lổ không đối xứng; cây còi cọc, quả nhỏ và có thể chín không đều.",
        "care": [
            "Không lấy mắt ghép hoặc cây giống từ cây nghi nhiễm; ưu tiên giống sạch bệnh.",
            "Liên hệ cán bộ bảo vệ thực vật để kiểm tra và quản lý rầy chổng cánh; bệnh hiện chưa có cách chữa khỏi đáng tin cậy.",
        ],
    },
    "Peach___Bacterial_spot": {
        "disease_name": "Bệnh đốm vi khuẩn trên đào",
        "symptoms": "Lá có đốm nâu nhỏ, một số vết bị thủng; quả có thể xuất hiện đốm sẫm hoặc nứt vỏ.",
        "care": [
            "Dùng giống và cây con khỏe; vệ sinh cành, lá bị bệnh.",
            "Tránh làm ướt lá khi tưới và giữ tán cây thông thoáng.",
        ],
    },
    "Pepper,_bell___Bacterial_spot": {
        "disease_name": "Bệnh đốm vi khuẩn trên ớt chuông",
        "symptoms": "Lá có đốm nhỏ sẫm màu, có thể bắt đầu dạng úng nước; lá vàng, rụng và quả có thể xuất hiện vết sần.",
        "care": [
            "Dùng hạt giống, cây giống sạch bệnh; tránh tưới phun làm bắn nước từ lá này sang lá khác.",
            "Loại bỏ tàn dư bệnh và luân canh với cây không cùng họ cà.",
        ],
    },
    "Potato___Early_blight": {
        "disease_name": "Bệnh cháy lá sớm trên khoai tây",
        "symptoms": "Lá già xuất hiện đốm nâu sẫm với nhiều vòng tròn đồng tâm như hình bia bắn; vùng quanh đốm thường vàng dần.",
        "care": [
            "Loại bỏ lá bệnh nặng và vệ sinh tàn dư cây sau vụ.",
            "Tưới vào gốc, hạn chế làm ướt lá và cung cấp dinh dưỡng cân đối để cây ít bị suy yếu.",
        ],
    },
    "Potato___Late_blight": {
        "disease_name": "Bệnh mốc sương (cháy lá muộn) trên khoai tây",
        "symptoms": "Vết úng nước chuyển nâu đen, lan nhanh trên lá và thân; khi ẩm cao có thể có lớp mốc trắng ở rìa vết bệnh.",
        "care": [
            "Nhanh chóng kiểm tra cả ruộng vì bệnh có thể lan rất nhanh trong điều kiện ẩm mát.",
            "Hạn chế làm ướt lá, cách ly nguồn bệnh và hỏi cán bộ nông nghiệp về biện pháp xử lý phù hợp.",
        ],
    },
    "Squash___Powdery_mildew": {
        "disease_name": "Bệnh phấn trắng trên cây bí",
        "symptoms": "Mặt lá có các mảng bột trắng lan rộng; lá bị bệnh nặng thường vàng, khô và giảm quang hợp.",
        "care": [
            "Tạo khoảng cách trồng hợp lý để cây thông thoáng.",
            "Loại bỏ lá đã suy kiệt và kiểm tra định kỳ các lá non.",
        ],
    },
    "Strawberry___Leaf_scorch": {
        "disease_name": "Bệnh cháy lá trên dâu tây",
        "symptoms": "Lá có nhiều đốm nhỏ đỏ tím đến nâu sẫm; đốm có thể hợp lại khiến phần lớn lá khô như bị cháy.",
        "care": [
            "Tỉa lá già và lá nhiễm nặng, thu gom khỏi luống.",
            "Giữ luống thông thoáng, thoát nước tốt và hạn chế tưới trực tiếp lên tán.",
        ],
    },
    "Tomato___Bacterial_spot": {
        "disease_name": "Bệnh đốm vi khuẩn trên cà chua",
        "symptoms": "Lá xuất hiện nhiều đốm nhỏ nâu đen, có thể có quầng vàng; quả có các đốm sần hoặc đóng vảy.",
        "care": [
            "Dùng cây giống sạch bệnh; tránh thao tác khi lá đang ướt.",
            "Tưới vào gốc, vệ sinh dụng cụ và luân canh cây trồng.",
        ],
    },
    "Tomato___Early_blight": {
        "disease_name": "Bệnh cháy lá sớm trên cà chua",
        "symptoms": "Lá già gần gốc có đốm nâu với vòng đồng tâm rõ; vùng quanh vết thường vàng và lá có thể rụng.",
        "care": [
            "Tỉa lá bệnh ở phần gốc, thu gom tàn dư và tránh để đất bắn lên lá.",
            "Tưới vào gốc, làm giàn thông thoáng và luân canh khi có thể.",
        ],
    },
    "Tomato___Late_blight": {
        "disease_name": "Bệnh mốc sương (cháy lá muộn) trên cà chua",
        "symptoms": "Lá có mảng úng nước chuyển nâu đen và lan nhanh; thân có thể thâm đen, quả xuất hiện vết nâu cứng.",
        "care": [
            "Tách bỏ bộ phận nhiễm nặng, hạn chế di chuyển cây bệnh và kiểm tra các cây xung quanh.",
            "Giữ lá khô, tăng thông thoáng và liên hệ cán bộ chuyên môn nếu bệnh lan nhanh.",
        ],
    },
    "Tomato___Leaf_Mold": {
        "disease_name": "Bệnh mốc lá trên cà chua",
        "symptoms": "Mặt trên lá có đốm vàng nhạt, mặt dưới thường hình thành lớp mốc mịn màu ô liu đến nâu.",
        "care": [
            "Giảm độ ẩm kéo dài trong nhà màng, tăng thông gió và hạn chế tưới lên lá.",
            "Tỉa lá bệnh, giữ mật độ trồng phù hợp.",
        ],
    },
    "Tomato___Septoria_leaf_spot": {
        "disease_name": "Bệnh đốm lá Septoria trên cà chua",
        "symptoms": "Nhiều đốm nhỏ hình tròn có tâm xám nhạt và viền nâu sẫm; bệnh thường bắt đầu ở lá thấp.",
        "care": [
            "Loại bỏ lá già bị bệnh, phủ gốc để hạn chế đất bắn lên lá.",
            "Luân canh, vệ sinh tàn dư và tưới vào gốc.",
        ],
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "disease_name": "Nhện đỏ hai chấm gây hại trên cà chua",
        "symptoms": "Lá có nhiều chấm vàng li ti, có thể chuyển màu đồng hoặc khô; mặt dưới lá đôi khi có tơ mỏng và nhện rất nhỏ.",
        "care": [
            "Kiểm tra mặt dưới lá, đặc biệt khi thời tiết khô nóng.",
            "Loại bỏ lá hại nặng và ưu tiên biện pháp quản lý nhện hại phù hợp, bảo vệ thiên địch.",
        ],
    },
    "Tomato___Target_Spot": {
        "disease_name": "Bệnh đốm vòng (Target spot) trên cà chua",
        "symptoms": "Lá có đốm nâu hình tròn, thường xuất hiện các vòng đồng tâm; trong trường hợp nặng vết bệnh lan lên cuống và quả.",
        "care": [
            "Tỉa lá bệnh, vệ sinh tàn dư và tăng thông thoáng.",
            "Hạn chế làm ướt lá kéo dài, theo dõi sự lan rộng của vết đốm.",
        ],
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "disease_name": "Bệnh xoăn vàng lá cà chua do virus",
        "symptoms": "Lá non nhỏ lại, mép lá cuộn lên, vàng ở rìa; cây có thể lùn và đậu quả kém.",
        "care": [
            "Theo dõi và quản lý bọ phấn trắng là môi giới truyền bệnh; dùng cây giống khỏe.",
            "Cách ly hoặc loại bỏ cây nhiễm nặng theo hướng dẫn chuyên môn; virus không được chữa khỏi bằng thuốc trừ nấm.",
        ],
    },
    "Tomato___Tomato_mosaic_virus": {
        "disease_name": "Bệnh khảm lá cà chua do virus",
        "symptoms": "Lá có mảng xanh đậm và xanh nhạt xen kẽ như khảm, đôi khi biến dạng hoặc nhăn; cây có thể sinh trưởng kém.",
        "care": [
            "Vệ sinh tay và dụng cụ khi chăm sóc, tránh truyền mầm bệnh cơ học giữa các cây.",
            "Dùng giống sạch bệnh; cách ly hoặc loại bỏ cây bệnh nặng theo hướng dẫn chuyên môn.",
        ],
    },
}


def get_disease_info(label):
    plant_code = label.split("___", 1)[0]
    plant_name = PLANT_NAMES.get(plant_code, "Không xác định")

    if plant_code in PLANT_NAMES and label == plant_code + "___healthy":
        return {
            "label": label,
            "plant_name": plant_name,
            "disease_name": "Cây khỏe mạnh",
            "symptoms": "Chưa phát hiện dấu hiệu bệnh đặc trưng trên ảnh lá theo mô hình.",
            "care": [
                "Duy trì tưới nước, ánh sáng và dinh dưỡng phù hợp với loại cây.",
                "Kiểm tra lá, thân và rễ định kỳ; kết quả ảnh không thay thế kiểm tra thực tế.",
            ],
            "is_healthy": True,
        }

    disease = DISEASE_DETAILS.get(label)
    if disease is not None:
        return {
            "label": label,
            "plant_name": plant_name,
            "disease_name": disease["disease_name"],
            "symptoms": disease["symptoms"],
            "care": disease["care"].copy(),
            "is_healthy": False,
        }

    return {
        "label": label,
        "plant_name": plant_name,
        "disease_name": "Chưa có thông tin tiếng Việt",
        "symptoms": "Chưa có dữ liệu triệu chứng cho nhãn này.",
        "care": ["Kiểm tra lại nhãn CNN và bổ sung dữ liệu trong disease_info.py."],
        "is_healthy": False,
    }


if __name__ == "__main__":
    example = get_disease_info("Potato___Early_blight")

    print("LOAI CAY:", example["plant_name"])
    print("TEN BENH:", example["disease_name"])
    print("TRIEU CHUNG:", example["symptoms"])
    print("CACH CHAM SOC:")
    for i, step in enumerate(example["care"], 1):
        print(f"{i}. {step}")

    labels_path = Path(__file__).resolve().parent / "model" / "class_indices.json"
    if labels_path.is_file():
        with labels_path.open("r", encoding="utf-8") as file:
            class_indices = json.load(file)

        if isinstance(class_indices, dict):
            values = list(class_indices.values())
            keys = list(class_indices.keys())
            if all(isinstance(v, str) and "___" in v for v in values):
                labels = values
            elif all(isinstance(k, str) and "___" in k for k in keys):
                labels = keys
            else:
                raise ValueError("Dinh dang class_indices.json khong hop le.")
        elif isinstance(class_indices, list):
            labels = class_indices
        else:
            raise ValueError("class_indices.json phai la object hoac list.")

        missing = [
            label for label in labels
            if get_disease_info(label)["disease_name"] == "Chưa có thông tin tiếng Việt"
        ]

        print()
        print(f"DA KHAI BAO: {len(labels) - len(missing)}/{len(labels)} NHAN")
        if missing:
            print("NHAN CON THIEU:")
            for label in missing:
                print("-", label)
        else:
            print("TAT CA NHAN DEU CO THONG TIN.")
    else:
        print("Chua tim thay model/class_indices.json de kiem tra 38 nhan.")
