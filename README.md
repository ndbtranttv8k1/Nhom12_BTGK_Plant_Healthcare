# PLANT HEALTHCARE — CÀI ĐẶT & CÁCH CHẠY

## 1. Thành viên nhóm / người dùng truy cập website

**Không cần cài Python, TensorFlow, Flask, Waitress hay ngrok trên máy của người dùng.** Website và mô hình CNN chạy trên **máy chủ của nhóm**.

Mở trình duyệt và truy cập:

**https://facedown-laziness-lizard.ngrok-free.dev**

> Link ngrok có thể thay đổi khi khởi động lại; nếu không truy cập được, xin link `Forwarding` mới từ người chạy server. Máy chủ phải đang bật, có Internet và đang chạy cả Backend lẫn ngrok.

## 2. Cài đặt lần đầu (chỉ dành cho thành viên cần mở/chạy mã nguồn bằng VS Code)

Yêu cầu: **Python 3.11 (64-bit)** và **VS Code**. Mở Terminal **PowerShell tại thư mục gốc của dự án** (nơi có `app/` và `BACKEND_Plant_Healthcare/`).

```powershell
cd .\BACKEND_Plant_Healthcare\backend_flask
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nếu muốn chạy CNN trên máy đó, phải có thêm file `model/model.h5` được nhóm cung cấp **riêng** (không có trong GitHub). File `model/class_indices.json` nằm sẵn trong mã nguồn.

## 3. Chạy thử mã nguồn trên máy cá nhân (chỉ khi cần lập trình/kiểm thử)

Mở Terminal **PowerShell tại thư mục gốc dự án**:

```powershell
cd .\BACKEND_Plant_Healthcare\backend_flask
.\.venv\Scripts\python.exe main.py
```

Truy cập: http://127.0.0.1:5000

**Không cần cài hoặc chạy ngrok / Waitress trên máy của thành viên khác.** Đây chỉ là chế độ thử nghiệm cục bộ, không thay thế máy chủ chính.

## 4. Lệnh mở lại máy chủ chính (chỉ dành cho người đang host)

**Terminal 1 — Backend:** Mở Terminal tại thư mục gốc dự án:

```powershell
cd .\BACKEND_Plant_Healthcare\backend_flask
.\.venv\Scripts\python.exe -m waitress --host=127.0.0.1 --port=5000 --threads=2 app:app
```

**Terminal 2 — ngrok:** Mở thêm một PowerShell mới:

```powershell
$ngrok = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet" -Filter ngrok.exe -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
& $ngrok http 5000
```

Chia sẻ **link HTTPS ở dòng `Forwarding`** cho các thành viên. Không chia sẻ Authtoken ngrok.

**Dừng chương trình:** Nhấn `Ctrl + C` trong Terminal tương ứng. Khi máy chủ tắt hoặc Sleep, website qua ngrok sẽ không hoạt động.
