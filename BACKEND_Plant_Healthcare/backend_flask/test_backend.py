"""Kiem thu Flask Backend, khong can Frontend hay Postman.
"""

from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
from app import app


so_bai = 0
so_dat = 0


def kiem_tra(ten, response, status_mong_doi, success_mong_doi):
    """Kiem tra ma HTTP va truong success trong JSON."""
    global so_bai, so_dat
    so_bai += 1

    data = response.get_json(silent=True)
    dung = (
        response.status_code == status_mong_doi
        and isinstance(data, dict)
        and data.get("success") is success_mong_doi
    )

    if dung:
        so_dat += 1
        print(f"[PASS] {ten}: HTTP {response.status_code}")
    else:
        print(f"[FAIL] {ten}")
        print(f"       Mong doi: HTTP {status_mong_doi}, success={success_mong_doi}")
        print(f"       Thuc te: HTTP {response.status_code}, JSON={data}")

    return dung, data


def kiem_tra_anh_dung(client, duong_dan):
    """Gui anh that qua Flask va kiem tra ket qua CNN + thong tin benh."""
    global so_bai, so_dat
    so_bai += 1

    with duong_dan.open("rb") as file:
        response = client.post(
            "/api/predict",
            data={"image": (BytesIO(file.read()), duong_dan.name)},
            content_type="multipart/form-data",
        )

    data = response.get_json(silent=True)
    du_doan = data.get("prediction", {}) if isinstance(data, dict) else {}
    top3 = data.get("top3", []) if isinstance(data, dict) else []

    hop_le = (
        response.status_code == 200
        and isinstance(data, dict)
        and data.get("success") is True
        and isinstance(du_doan, dict)
        and all(du_doan.get(k) is not None for k in (
            "label", "plant_name", "disease_name", "confidence",
            "symptoms", "care", "is_healthy"
        ))
        and isinstance(du_doan.get("care"), list)
        and isinstance(du_doan.get("confidence"), (int, float))
        and 0 <= du_doan.get("confidence", -1) <= 100
        and isinstance(top3, list)
        and len(top3) == 3
        and all(isinstance(x, dict) and isinstance(x.get("score"), (int, float)) for x in top3)
        and all(top3[i]["score"] >= top3[i + 1]["score"] for i in range(2))
        and top3[0].get("label") == du_doan.get("label")
    )

    if hop_le:
        so_dat += 1
        print("[PASS] Anh hop le: HTTP 200, nhan duoc prediction va top3")
        print("       Ten benh:", du_doan["disease_name"])
        print("       Diem du doan:", du_doan["confidence"], "%")
    else:
        print("[FAIL] Anh hop le / ket qua CNN")
        print("       HTTP:", response.status_code)
        print("       JSON:", data)


def main():
    client = app.test_client()

    print("=== KIEM THU BACKEND PLANT DISEASE PREDICTION ===")
    print("(Dung Flask test client, khong can mo trinh duyet)")

    kiem_tra("GET /api/health", client.get("/api/health"), 200, True)

    kiem_tra("Khong gui anh", client.post("/api/predict"), 400, False)

    response = client.post(
        "/api/predict",
        data={"image": (BytesIO(b""), "")},
        content_type="multipart/form-data",
    )
    kiem_tra("Chua chon tep", response, 400, False)

    response = client.post(
        "/api/predict",
        data={"image": (BytesIO(b"Day khong phai du lieu anh"), "anh_gia.jpg")},
        content_type="multipart/form-data",
    )
    kiem_tra("Tep anh khong hop le", response, 400, False)

    anh_gif = BytesIO()
    Image.new("RGB", (8, 8), (10, 120, 50)).save(anh_gif, format="GIF")
    anh_gif.seek(0)
    response = client.post(
        "/api/predict",
        data={"image": (anh_gif, "test.gif")},
        content_type="multipart/form-data",
    )
    kiem_tra("Dinh dang GIF khong ho tro", response, 400, False)

    tap_tin_lon = BytesIO(b"0" * (10 * 1024 * 1024 + 1))
    response = client.post(
        "/api/predict",
        data={"image": (tap_tin_lon, "qua_lon.jpg")},
        content_type="multipart/form-data",
    )
    kiem_tra("Tep vuot 10 MB", response, 413, False)

    if len(sys.argv) >= 2:
        duong_dan = Path(sys.argv[1])
        if not duong_dan.is_file():
            print("[LOI] Khong tim thay anh:", duong_dan)
            sys.exit(1)
        kiem_tra_anh_dung(client, duong_dan)
    else:
        print("[SKIP] Anh that: ban chua nhap duong dan anh mau")

    print(f"\nKET QUA: {so_dat}/{so_bai} bai kiem thu DAT")
    if so_dat != so_bai:
        sys.exit(1)


if __name__ == "__main__":
    main()
