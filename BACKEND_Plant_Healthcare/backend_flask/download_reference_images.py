# -*- coding: utf-8 -*-
r"""Tải 3 ảnh PlantVillage cho mỗi nhãn CNN và cập nhật reference_images.json.

Đặt file này trong BACKEND_Plant_Healthcare/backend_flask/, cạnh app.py.
Chạy trong PowerShell tại thư mục backend_flask:
    .\.venv\Scripts\python.exe download_reference_images.py

Nguồn: https://github.com/spMohanty/PlantVillage-Dataset/tree/master/raw/color
"""

import json
import time
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from PIL import Image, ImageOps, UnidentifiedImageError

IMAGES_PER_CLASS = 3
MAX_IMAGE_SIDE = 512
API_ROOT = "https://api.github.com/repos/spMohanty/PlantVillage-Dataset"
RAW_ROOT = "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color"
USER_AGENT = "PlantHealthcare-ReferenceLibrary/1.0"
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

# Đường dẫn ĐÚNG cho cấu trúc mới: .../BACKEND_Plant_Healthcare/backend_flask/*.py
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parents[1]
FRONTEND_DIR = PROJECT_ROOT / "app"
REFERENCE_DIR = FRONTEND_DIR / "static" / "reference_images"
LABELS_PATH = BACKEND_DIR / "model" / "class_indices.json"
MAPPING_PATH = BACKEND_DIR / "reference_images.json"


def fetch_bytes(url, tries=3):
    for attempt in range(tries):
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/vnd.github+json",
            },
        )
        try:
            with urlopen(request, timeout=35) as response:
                return response.read()
        except HTTPError as error:
            if error.code in (403, 429):
                raise RuntimeError(
                    "GitHub đang giới hạn số lượt tải (403/429). "
                    "Chạy lại sau khi giới hạn được làm mới; ảnh đã tải được giữ nguyên."
                ) from error
            if error.code not in (500, 502, 503, 504) or attempt == tries - 1:
                raise RuntimeError(f"HTTP {error.code}: {url}") from error
        except (URLError, TimeoutError) as error:
            if attempt == tries - 1:
                raise RuntimeError(f"Lỗi kết nối: {url} ({error})") from error
        time.sleep(1 + attempt)
    raise RuntimeError(f"Không tải được {url}")


def get_json(url):
    return json.loads(fetch_bytes(url).decode("utf-8"))


def get_labels():
    if not LABELS_PATH.is_file():
        raise FileNotFoundError(f"Không tìm thấy nhãn CNN: {LABELS_PATH}")
    data = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    if isinstance(data, dict) and all(str(i) in data for i in range(len(data))):
        labels = [data[str(i)] for i in range(len(data))]
    elif isinstance(data, dict) and all(isinstance(v, int) for v in data.values()):
        labels = [key for key, _ in sorted(data.items(), key=lambda item: item[1])]
    elif isinstance(data, list):
        labels = data
    else:
        raise ValueError("Định dạng class_indices.json chưa được hỗ trợ")
    if not all(isinstance(label, str) and "___" in label for label in labels):
        raise ValueError("Danh sách nhãn không đúng định dạng 'Cay___Benh'")
    return labels


def load_mapping():
    if not MAPPING_PATH.is_file():
        return {}
    mapping = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))
    if not isinstance(mapping, dict):
        raise ValueError("reference_images.json phải là một JSON object")
    return mapping


def save_mapping(mapping):
    temp_path = MAPPING_PATH.with_suffix(".json.tmp")
    temp_path.write_text(
        json.dumps(mapping, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temp_path.replace(MAPPING_PATH)


def valid_local_image(relative):
    if not isinstance(relative, str):
        return False
    root = REFERENCE_DIR.resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return False
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (OSError, ValueError, UnidentifiedImageError):
        return False


def list_sources(tree_sha):
    data = get_json(f"{API_ROOT}/git/trees/{tree_sha}")
    if data.get("truncated"):
        raise RuntimeError("GitHub trả thiếu danh sách ảnh (truncated=true)")
    return sorted(
        item["path"]
        for item in data.get("tree", [])
        if item.get("type") == "blob"
        and item.get("path", "").lower().endswith(IMAGE_EXTENSIONS)
    )


def write_jpg(raw_bytes, destination):
    with Image.open(BytesIO(raw_bytes)) as source:
        source.load()
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
        image.save(destination, "JPEG", quality=85, optimize=True)


def main():
    if not (FRONTEND_DIR / "templates" / "index.html").is_file():
        raise FileNotFoundError(
            f"Không thấy giao diện tại {FRONTEND_DIR}. "
            "Thư mục app phải cùng cấp với BACKEND_Plant_Healthcare."
        )

    labels = get_labels()
    mapping = load_mapping()
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Đã đọc {len(labels)} nhãn CNN; mục tiêu {IMAGES_PER_CLASS} ảnh/nhãn.", flush=True)

    # Ưu tiên ảnh đã có, không gọi GitHub nếu thư viện đã đầy đủ.
    all_complete = all(
        isinstance(mapping.get(label), list)
        and len([name for name in mapping[label] if valid_local_image(name)]) >= IMAGES_PER_CLASS
        for label in labels
    )
    if all_complete:
        print("Thư viện đã đủ ảnh theo JSON, không cần tải lại.", flush=True)
        print(f"Nhãn đủ ảnh: {len(labels)}/{len(labels)}", flush=True)
        return

    print("Đang lấy danh sách thư mục PlantVillage...", flush=True)
    listing = get_json(f"{API_ROOT}/contents/raw/color?ref=master")
    if not isinstance(listing, list):
        raise RuntimeError("GitHub không trả về danh sách thư mục hợp lệ")
    shas = {
        entry["name"]: entry["sha"]
        for entry in listing
        if entry.get("type") == "dir"
    }

    complete_count = 0
    for number, label in enumerate(labels, start=1):
        existing = mapping.get(label, [])
        if not isinstance(existing, list):
            existing = []
        existing = list(dict.fromkeys(
            name for name in existing if valid_local_image(name)
        ))

        if len(existing) >= IMAGES_PER_CLASS:
            mapping[label] = existing
            complete_count += 1
            print(f"[{number}/{len(labels)}] {label}: đã có {len(existing)} ảnh", flush=True)
            continue

        tree_sha = shas.get(label)
        if not tree_sha:
            mapping[label] = existing
            save_mapping(mapping)
            print(f"[{number}/{len(labels)}] Không tìm thấy nhãn: {label}", flush=True)
            continue

        try:
            filenames = list_sources(tree_sha)
        except Exception as error:
            mapping[label] = existing
            save_mapping(mapping)
            print(f"[{number}/{len(labels)}] Không đọc được nhãn {label}: {error}", flush=True)
            continue

        folder = REFERENCE_DIR / label
        folder.mkdir(parents=True, exist_ok=True)
        positions = [
            round(i * (len(filenames) - 1) / max(1, IMAGES_PER_CLASS - 1))
            for i in range(IMAGES_PER_CLASS)
        ] if filenames else []
        indices = list(dict.fromkeys(
            positions + list(range(min(len(filenames), 15)))
        ))

        for index in indices:
            if len(existing) >= IMAGES_PER_CLASS:
                break
            filename = filenames[index]
            file_number = 1
            while (folder / f"plantvillage_{file_number:02d}.jpg").exists():
                file_number += 1
            output_name = f"plantvillage_{file_number:02d}.jpg"
            destination = folder / output_name
            url = (
                f"{RAW_ROOT}/{quote(label, safe='')}/"
                f"{quote(filename, safe='')}"
            )
            try:
                write_jpg(fetch_bytes(url), destination)
                existing.append(f"{label}/{output_name}")
            except Exception as error:
                destination.unlink(missing_ok=True)
                print(f"    Bỏ qua {filename}: {error}", flush=True)

        mapping[label] = existing
        save_mapping(mapping)
        if len(existing) >= IMAGES_PER_CLASS:
            complete_count += 1
        print(f"[{number}/{len(labels)}] {label}: {len(existing)}/{IMAGES_PER_CLASS} ảnh", flush=True)

    total = sum(len(mapping.get(label, [])) for label in labels)
    print("\nHOÀN TẤT", flush=True)
    print(f"Nhãn đủ ảnh: {complete_count}/{len(labels)}", flush=True)
    print(f"Số đường dẫn ảnh trong JSON: {total}", flush=True)
    print(f"Ảnh lưu ở: {REFERENCE_DIR}", flush=True)
    if complete_count < len(labels):
        print("Một số nhãn còn thiếu. Chạy lại để tải bổ sung.", flush=True)


if __name__ == "__main__":
    main()
