import os
import json
import re

base_dir = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2"
output_json = "/Users/haiduc/Downloads/output_trace_category_fixed.json"

category_order = [
    "Trending", "Neon", "BodyPart", "Animal", "Anime", "Cartoon",
    "Comic", "Food", "Misc", "People", "Vehicle"
]


def build_lesson_from_folder(lesson_path, lesson_name, category_name):
    print(f"🔍 Đang xử lý lesson: {lesson_name} trong category: {category_name}")

    webp_files = sorted([
        f for f in os.listdir(lesson_path)
        if f.lower().endswith(".webp")
    ])

    if not webp_files:
        print(f"  ⚠️ Không tìm thấy file .webp nào trong {lesson_name}")
        return None

    steps = []
    for filename in webp_files:
        steps.append({
            "name": os.path.join("DataV2", category_name, lesson_name, filename),
            "color": "#FF000000",
            "drawType": "stroke"
        })

    last_image = steps[-1]["name"]
    return {
        "name": lesson_name,
        "steps": steps,
        "preview": last_image,
        "full": last_image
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

    # Image đại diện là bước đầu tiên của lesson đầu tiên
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