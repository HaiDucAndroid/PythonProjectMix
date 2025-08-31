import os
import json
import re

# Thư mục gốc cần scan
base_dir = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2"
output_json = "/Users/haiduc/Downloads/output_data_neon_trending_5.json"

data = []

# Thứ tự sắp xếp các thư mục category theo yêu cầu
category_order = ["Trending", "Neon", "BodyPart", "Animal", "Anime", "Cartoon", "Comic", "Food", "Misc", "People", "Vehicle"]

# Duyệt từng thư mục cấp 1 (chủ đề như "Animal", "Anime"...), sắp xếp theo thứ tự mong muốn
for category_name in category_order:
    category_path = os.path.join(base_dir, category_name)
    if not os.path.isdir(category_path):
        continue

    lessons = []
    last_image = ""

    # Duyệt từng bài học (subfolder)
    for lesson_name in os.listdir(category_path):
        lesson_path = os.path.join(category_path, lesson_name)
        if not os.path.isdir(lesson_path):
            continue

        # Lấy tất cả các file ảnh trong bài học
        image_files = sorted(
            [f for f in os.listdir(lesson_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
        )

        # Format đường dẫn kiểu relative path
        s = "DataV2"
        steps = [
            f"{s}/{category_name}/{lesson_name}/{filename}"
            for filename in image_files
        ]

        # Tạo đường dẫn preview (dựa trên tên bài học, không có số hay dấu ngoặc)
        # Kiểm tra nếu lesson_name có dấu ngoặc ')'
        if ')' in lesson_name:
            preview_name = lesson_name.split(')')[1].strip()
        else:
            preview_name = lesson_name.strip()

        preview = f"Gif/{category_name}/{preview_name}/{preview_name}.gif"

        if steps:
            lessons.append({
                "name": lesson_name,
                "steps": steps,
                "preview": preview
            })
            last_image = steps[-1]  # dùng ảnh cuối làm đại diện

    # Sắp xếp các bài học theo tên có chứa số trong dấu ngoặc
    lessons.sort(
        key=lambda x: int(re.search(r'\((\d+)\)', x['name']).group(1)) if re.search(r'\((\d+)\)', x['name']) else float(
            'inf'))

    if lessons:
        if not data:  # Nếu là category đầu tiên
            last_image = lessons[0]["steps"][-1]
        else:
            last_image = lessons[0]["steps"][-1]  # Lấy ảnh cuối của bài học đầu tiên cho các category sau

        data.append({
            "name": category_name,
            "image": last_image,
            "lesson": lessons
        })

# Ghi ra file JSON
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"✅ Đã tạo JSON thành công: {output_json}")