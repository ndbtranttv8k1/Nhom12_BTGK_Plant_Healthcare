
import json
from pathlib import Path, PurePosixPath
from flask import url_for

# Duong dan Backend
BACKEND_DIR = Path(__file__).resolve().parent

# Duong dan thu muc goc cua nhom
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Duong dan JSON
JSON_PATH = BACKEND_DIR / "reference_images.json"

# Duong dan thu vien anh
REFERENCE_DIR = (
    PROJECT_ROOT / "app" / "static" / "reference_images"
)


def get_reference_images(label):
    """Lay danh sach URL anh tham khao theo nhan benh."""

    if not JSON_PATH.is_file():
        return []

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    images = data.get(label, [])
    results = []

    if not isinstance(images, list):
        return results

    root = REFERENCE_DIR.resolve()

    for image_name in images:
        if not isinstance(image_name, str):
            continue

        relative = PurePosixPath(image_name)

        if (
            relative.is_absolute()
            or ".." in relative.parts
            or "\\" in image_name
        ):
            continue

        image_path = (
            root.joinpath(*relative.parts).resolve()
        )

        if (
            image_path.is_file()
            and image_path.is_relative_to(root)
            and image_path.suffix.lower()
            in (".jpg", ".jpeg", ".png", ".webp")
        ):
            results.append(
                url_for(
                    "static",
                    filename=(
                        "reference_images/"
                        + relative.as_posix()
                    )
                )
            )

    return results
