import os
import json

# Thư mục gốc cần scan
base_dir = "/Users/haiduc/AndroidStudioProjects/Glow_Art_Data/DataLearn"
output_json = "/Users/haiduc/Downloads/output_data_final_new_sorted_with_image_with_1_line_data_2223123123.json"

data = []

# Các category cần quét
category_order = ["Animal", "Mandara", "Comic", "Cartoon", "Misc", "Anime", "Food", "Vehicle"]  # Danh sách các thư mục chính

# Duyệt từng thư mục cấp 1 (category như "Animal", "Mandara"...)
for category_name in category_order:
    category_path = os.path.join(base_dir, category_name)
    if not os.path.isdir(category_path):
        continue

    lessons = []

    # Duyệt từng bài học (subfolder như "Data_1", "Data_4" ...)
    for lesson_name in os.listdir(category_path):
        lesson_path = os.path.join(category_path, lesson_name)
        if not os.path.isdir(lesson_path):
            continue

        # Lấy tất cả các file ảnh trong bài học (image_1.png, image_2.png...)
        image_files = sorted(
            [f for f in os.listdir(lesson_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) and "image" in f]
        )

        # Format đường dẫn kiểu relative path
        s = "DataLearn"
        steps = [
            f"{s}/{category_name}/{lesson_name}/{filename}"
            for filename in image_files
        ]

        # Lấy file preview.png trong mỗi bài học
        preview_file = None
        for ext in ['preview.png', 'preview.webp']:
            if ext in os.listdir(lesson_path):
                preview_file = ext
                break
        preview = ""
        if preview_file:
            preview = f"DataLearn/{category_name}/{lesson_name}/{preview_file}"

        if steps:
            lessons.append({
                "name": lesson_name,
                "steps": steps,
                "preview": preview
            })

    # Sắp xếp các bài học theo tên (Data_1, Data_2, Data_3...)
    lessons.sort(
        key=lambda x: int(''.join(filter(str.isdigit, x['name'])))  # Lấy số trong tên (Data_1 -> Data_2 -> Data_3 -> Data_4)
    )

    # Lấy ảnh preview từ bài học đầu tiên
    if lessons:
        # Đảm bảo ảnh preview của bài học đầu tiên sẽ được sử dụng cho trường "image"
        first_lesson_preview = lessons[0]["preview"]

        data.append({
            "name": category_name,
            "image": first_lesson_preview,  # Lấy preview của bài học đầu tiên làm ảnh đại diện
            "lesson": lessons
        })

# Ghi ra file JSON
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"✅ Đã tạo JSON thành công: {output_json}")
