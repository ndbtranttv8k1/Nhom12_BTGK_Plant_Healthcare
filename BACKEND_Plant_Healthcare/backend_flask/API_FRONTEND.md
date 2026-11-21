# Hướng dẫn tích hợp Frontend – Plant Disease Prediction API

## 1. Trạng thái Backend

Backend Flask được kiểm thử bằng `test_backend.py`: 7/7 trường hợp đạt trên máy phát triển (03/11/2026). Đây là kiểm thử chức năng API, không phải phép đo độ chính xác CNN trên tập dữ liệu độc lập.

- Backend local: `http://127.0.0.1:5000`
- Xác minh hoạt động: `GET /api/health`
- Gửi ảnh: `POST /api/predict`
- Khi chạy trên máy khác, `127.0.0.1` chỉ trỏ tới **chính máy đó**. Người tích hợp phải dùng địa chỉ Backend thực tế.

## 2. Kiểm tra API

**Request:** `GET http://127.0.0.1:5000/api/health`

**HTTP 200:**

```json
{
  "success": true,
  "message": "Backend dang hoat dong"
}
```

Endpoint này không nạp CNN; chỉ dùng để kiểm tra Flask chạy.

## 3. API dự đoán bệnh cây

**Request:** `POST http://127.0.0.1:5000/api/predict`

- Body: `multipart/form-data`
- Form field: **`image`** (tệp ảnh)
- Hỗ trợ ảnh JPEG/JPG, PNG, WEBP (kiểm tra từ nội dung ảnh)
- Giới hạn kích thước toàn bộ request: 10 MB
- Không gửi JSON/base64 cho endpoint này

**HTTP 200, ví dụ rút gọn theo ca kiểm thử khoai tây:**

```json
{
  "success": true,
  "prediction": {
    "label": "Potato___Early_blight",
    "plant_name": "Khoai tây",
    "disease_name": "Bệnh cháy lá sớm trên khoai tây",
    "symptoms": "Lá già xuất hiện đốm nâu sẫm ...",
    "care": [
      "Loại bỏ lá bệnh nặng và vệ sinh tàn dư cây sau vụ.",
      "Tưới vào gốc, hạn chế làm ướt lá ..."
    ],
    "is_healthy": false,
    "confidence": 99.99
  },
  "top3": [
    {
      "label": "Potato___Early_blight",
      "plant_name": "Khoai tây",
      "disease_name": "Bệnh cháy lá sớm trên khoai tây",
      "score": 99.99
    },
    {
      "label": "Pepper,_bell___Bacterial_spot",
      "plant_name": "Ớt chuông",
      "disease_name": "Bệnh đốm vi khuẩn trên ớt chuông",
      "score": 0.01
    },
    {
      "label": "Tomato___Early_blight",
      "plant_name": "Cà chua",
      "disease_name": "Bệnh cháy lá sớm trên cà chua",
      "score": 0.0
    }
  ]
}
```

Các trường trong `prediction`:

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `label` | string | Nhãn gốc CNN |
| `plant_name` | string | Tên cây bằng tiếng Việt |
| `disease_name` | string | Tên bệnh bằng tiếng Việt, hoặc "Cây khỏe mạnh" |
| `symptoms` | string | Mô tả triệu chứng / trạng thái |
| `care` | string[] | Các gợi ý chăm sóc (hiển thị thành danh sách) |
| `is_healthy` | boolean | `true` nếu nhãn CNN có đuôi `___healthy` |
| `confidence` | number | Điểm mô hình, đơn vị phần trăm 0–100 |

`top3` là một mảng gồm 3 kết quả được sắp theo `score` giảm dần. `score` cũng theo phần trăm 0–100. `confidence` không nên được diễn giải như xác suất cây chắc chắn bị bệnh ngoài thực tế.

### Xử lý lỗi

JSON lỗi có dạng `{ "success": false, "error": "..." }`:

| HTTP | Tình huống |
| --- | --- |
| 400 | Thiếu trường `image`, không chọn file, ảnh lỗi hoặc định dạng không hỗ trợ |
| 413 | Request vượt 10 MB |
| 500 | Lỗi nội bộ khi chạy CNN hoặc nạp dữ liệu |

## 4. Ví dụ Frontend bằng JavaScript

```js
async function duDoanBenh(fileAnh) {
  const formData = new FormData();
  formData.append("image", fileAnh);

  const response = await fetch("http://127.0.0.1:5000/api/predict", {
    method: "POST",
    body: formData
    // KHÔNG tự đặt header Content-Type cho FormData.
  });

  const data = await response.json();
  if (!response.ok || !data.success) {
    throw new Error(data.error || "Không thể dự đoán ảnh");
  }
  return data;
}

// Ví dụ xử lý kết quả:
// const data = await duDoanBenh(inputFile.files[0]);
// document.querySelector("#tenBenh").textContent = data.prediction.disease_name;
// document.querySelector("#doTinCay").textContent = data.prediction.confidence + "%";
// data.prediction.care.forEach(/* hiển thị từng mục trong danh sách */);
```

Nếu Frontend ở origin khác (khác cổng/host) và gọi trực tiếp từ trình duyệt, cần cấu hình **CORS** cho Flask; bản Backend hiện tại chưa cấu hình CORS. Chỉ cho phép origin cụ thể khi biết địa chỉ Frontend. Nếu giao diện được Flask phục vụ cùng origin, thường không cần CORS.

## 5. Hướng dẫn phối hợp

- Frontend gọi đúng `/api/predict` với key `image`.
- Dùng trường `success` và mã HTTP để xử lý thông báo lỗi.
- `symptoms` là chuỗi; `care` là mảng các chuỗi, không nối chúng như cùng một kiểu.
- Chỉ hiển thị ảnh người dùng chọn như ảnh xem trước; Backend hiện không trả lại ảnh dưới dạng URL.
- Trong quá trình phát triển, giữ nguyên `app.py`, `image_processor.py`, `disease_info.py` đã kiểm thử thành công. Mọi thay đổi trong API cần báo cả hai phía.
- Chưa có bước xác nhận ảnh đầu vào thực sự là lá cây: mô hình vẫn có thể dự đoán cả ảnh ngoài miền dữ liệu. Hãy cảnh báo người dùng rằng kết quả là tham khảo.
