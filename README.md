Plant Healthcare – Hệ thống nhận diện bệnh cây trồng

Giới thiệu:

    Plant Healthcare là ứng dụng web thử nghiệm việc nhận diện bệnh trên lá cây qua hình ảnh bằng mô hình mạng nơ-ron tích chập (CNN). Người dùng tải ảnh lá cây lên, hệ thống dự đoán loại cây, tình trạng bệnh và đưa ra thông tin chăm sóc để tham khảo.

    Mô hình được huấn luyện trên bộ dữ liệu PlantVillage, gồm 14 loại cây với 38 nhãn phân loại (các loại bệnh và trạng thái khỏe mạnh).

Chức năng chính:

    - Tải ảnh lá cây lên hệ thống.
    - Tự động tiền xử lý ảnh đầu vào.
    - Dự đoán loại cây và bệnh trên lá.
    - Hiển thị tối đa 3 kết quả dự đoán thuộc cùng một loại cây, kèm điểm dự đoán của mô hình.
    - Hiển thị ảnh tham khảo cho kết quả có điểm cao nhất.
    - Cung cấp thông tin triệu chứng và hướng chăm sóc cây.
    - Hỗ trợ giao diện trên máy tính và điện thoại.

Cây trồng được hỗ trợ:

    | Loại cây  | Số nhãn | Tình trạng nhận diện 
    |           |         |                       
    | Táo       | 4       | Ghẻ táo, thối đen, gỉ sắt, khỏe mạnh 
    | Việt quất | 1       | Khỏe mạnh 
    | Anh đào   | 2       | Phấn trắng, khỏe mạnh 
    | Ngô       | 4       | Đốm lá xám, gỉ sắt, cháy lá phương Bắc, khỏe mạnh 
    | Nho       | 4       | Thối đen, Esca (sởi đen), cháy lá Isariopsis, khỏe mạnh 
    | Cam       | 1       | Vàng lá gân xanh (Huanglongbing) 
    | Đào       | 2       | Đốm vi khuẩn, khỏe mạnh 
    | Ớt chuông | 2       | Đốm vi khuẩn, khỏe mạnh 
    | Khoai tây | 3       | Cháy sớm, mốc sương, khỏe mạnh 
    | Mâm xôi   | 1       | Khỏe mạnh 
    | Đậu tương | 1       | Khỏe mạnh 
    | Bí        | 1       | Phấn trắng 
    | Dâu tây   | 2       | Cháy lá, khỏe mạnh 
    | Cà chua   | 10      |  Đốm vi khuẩn, cháy sớm, mốc sương, mốc lá, đốm lá Septoria, nhện đỏ hai chấm, 
                            đốm đích (Target Spot), virus xoăn vàng lá, virus khảm, khỏe mạnh 

Yêu cầu cài đặt:

    - Python 3.11 (64-bit)
    - Các thư viện và phiên bản tương ứng được khai báo trong file `BACKEND_Plant_Healthcare/backend_flask/requirements.txt`.

Chạy hệ thống:

    ```powershell
    cd .\BACKEND_Plant_Healthcare\backend_flask
    .\.venv\Scripts\python.exe main.py
    ```

    Khi hệ thống khởi động thành công, mở trình duyệt và truy cập <http://127.0.0.1:5000>.

    Để dừng hệ thống, nhấn `Ctrl + C` trong Terminal.

Lưu ý:

    - Dữ liệu PlantVillage chủ yếu là ảnh một chiếc lá trên nền đơn giản, nên độ chính xác với ảnh chụp ngoài thực tế còn hạn chế và không đảm bảo 100% đúng với lá thật. 
    - Hệ thống chỉ nhận diện được các cây và bệnh trong danh sách hỗ trợ. Ảnh ngoài danh sách vẫn có thể bị gán vào một nhãn nào đó.
    - Không nên dùng kết quả làm căn cứ duy nhất để xử lý cây trồng, cần thông qua chuyên gia nông nghiệp trước khi thực hiện. 

