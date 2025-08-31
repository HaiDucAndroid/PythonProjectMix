import os
import json
import re

# Thư mục chứa các bài học
base_dir = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataMultiplayer"
output_json = "/Users/haiduc/Downloads/output_data_multiplayer3.json"

data = []

print(f"🔍 Bắt đầu quét thư mục: {base_dir}")
def extract_number_from_lesson(name: str) -> int:
    match = re.match(r"\((\d+)\)", name)
    return int(match.group(1)) if match else 9999  # fallback nếu không match

for lesson_name in sorted(os.listdir(base_dir), key=extract_number_from_lesson):

    lesson_path = os.path.join(base_dir, lesson_name)
    if not os.path.isdir(lesson_path):
        continue

    print(f"\n📂 Đang xử lý bài học: {lesson_name}")

    # Tìm preview và full
    preview = None
    full = None
    for f in os.listdir(lesson_path):
        if f.startswith("preview"):
            preview = f"DataMultiplayer/{lesson_name}/{f}"
        elif f.startswith("full"):
            full = f"DataMultiplayer/{lesson_name}/{f}"

    if not preview:
        print("⚠️ Không tìm thấy preview.png")
    if not full:
        print("⚠️ Không tìm thấy full.png")

    # Tìm tất cả các bước step_xx
    step_files = sorted([
        f for f in os.listdir(lesson_path)
        if f.startswith("step_") and f.endswith(".png")
    ])

    if not step_files:
        print("⚠️ Không tìm thấy step_*.png nào")

    steps = []
    for filename in step_files:
        match = re.match(r"step_\d+_([A-Fa-f0-9]{6})\.png", filename)
        if match:
            color = match.group(1)
            draw_type = "fill" if color.upper() != "000000" else "stroke"
            steps.append({
                "name": f"DataMultiplayer/{lesson_name}/{filename}",
                "color": color,
                "drawType": draw_type
            })
        else:
            print(f"⚠️ Bỏ qua file step không đúng định dạng: {filename}")

    if steps and preview and full:
        data.append({
            "name": lesson_name,
            "steps": steps,
            "preview": preview,
            "full": full
        })
        print(f"✅ Đã thêm bài học: {lesson_name} với {len(steps)} bước")
    else:
        print("❌ Bỏ qua bài học vì thiếu thông tin cần thiết.")

# Ghi ra file JSON
if data:
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n🎉 Đã tạo JSON thành công: {output_json}")
else:
    print("\n❌ Không có dữ liệu nào được ghi ra JSON. Vui lòng kiểm tra lại folder và file.")
