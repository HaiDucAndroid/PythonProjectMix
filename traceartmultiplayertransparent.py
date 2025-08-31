import os
import json
import re

# Thư mục chứa các bài học
base_dir = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataMultiplayerTransparent"
output_json = "/Users/haiduc/Downloads/output_data_multiplayer_transparent_2.json"

data = []

# Duyệt qua tất cả các thư mục bài học
for lesson_name in sorted(os.listdir(base_dir)):
    lesson_path = os.path.join(base_dir, lesson_name)
    if not os.path.isdir(lesson_path):
        continue

    # Tìm preview và full
    preview = None
    full = None
    for f in os.listdir(lesson_path):
        if f.startswith("preview"):
            preview = f"DataMultiplayerTransparent/{lesson_name}/{f}"
        elif f.startswith("full"):
            full = f"DataMultiplayerTransparent/{lesson_name}/{f}"

    # Tìm tất cả các bước step_xx
    step_files = sorted([
        f for f in os.listdir(lesson_path)
        if f.startswith("step_") and f.endswith(".png")
    ])

    steps = []
    for filename in step_files:
        match = re.match(r"step_\d+_([A-Fa-f0-9]{6})\.png", filename)
        if match:
            color = match.group(1)
            draw_type = "fill" if color.upper() != "#000000" else "stroke"
            steps.append({
                "name": f"DataMultiplayerTransparent/{lesson_name}/{filename}",
                "color": color,
                "drawType": draw_type
            })

    if steps and preview and full:
        data.append({
            "name": lesson_name,
            "steps": steps,
            "preview": preview,
            "full": full
        })

# Ghi ra file JSON
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"✅ Đã tạo JSON thành công: {output_json}")