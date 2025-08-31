import os
import json
import re

base_dir = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2"
output_json = "/Users/haiduc/Downloads/output_trace_neon.json"

category_order = [
    "Trending", "Neon", "BodyPart", "Animal", "Anime", "Cartoon",
    "Comic", "Food", "Misc", "People", "Vehicle"
]

def build_lesson_from_folder(lesson_path, lesson_name, category_name):
    print(f"🔍 Đang xử lý lesson: {lesson_name} trong category: {category_name}")

    files = sorted(os.listdir(lesson_path))
    steps = []
    preview = None

    for filename in files:
        file_path = os.path.join("DataV2", category_name, lesson_name, filename)

        # Tìm file zpreview.webp
        if filename.lower() == "zpreview.webp":
            preview = file_path
            continue

        # Match tên step có màu: step_1_FF1C1C.webp
        match = re.match(r"step_\d+_([A-Fa-f0-9]{6})\.webp", filename)
        if match:
            hex_color = f"#{match.group(1).upper()}"
            draw_type = "stroke"
            steps.append({
                "name": file_path,
                "color": hex_color,
                "drawType": draw_type
            })
        else:
            print(f"  ⚠️ Bỏ qua file không hợp lệ: {filename}")

    if not steps:
        print(f"  ❌ Không có step nào hợp lệ trong lesson: {lesson_name}")
        return None

    if not preview:
        print(f"  ⚠️ Không có zpreview.webp trong {lesson_name}, sẽ dùng ảnh cuối")
        preview = steps[-1]["name"]

    return {
        "name": lesson_name,
        "steps": steps,
        "preview": preview,
        "full": preview  # optional: nếu bạn không cần "full" thì có thể bỏ
    }

all_categories = []

for category_name in category_order:
    category_path = os.path.join(base_dir, category_name)
    if not os.path.isdir(category_path):
        print(f"❌ Category không tồn tại: {category_name}")
        continue

    print(f"\n📂 Đang xử lý category: {category_name}")
    lessons = []
    for lesson_name in sorted(os.listdir(category_path)):
        lesson_path = os.path.join(category_path, lesson_name)
        if os.path.isdir(lesson_path):
            lesson_data = build_lesson_from_folder(lesson_path, lesson_name, category_name)
            if lesson_data:
                lessons.append(lesson_data)

    if not lessons:
        print(f"⚠️ Không có lesson nào hợp lệ trong category: {category_name}")
        continue

    category_image = lessons[0]['steps'][0]['name'] if lessons[0]['steps'] else None

    all_categories.append({
        "name": category_name,
        "image": category_image,
        "lesson": lessons
    })

# Ghi ra file JSON
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(all_categories, f, indent=2, ensure_ascii=False)

print(f"\n✅ Đã tạo JSON thành công: {output_json}")