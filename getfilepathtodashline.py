import os

root_dir = "/Users/haiduc/Downloads/Cartoon"

# Tạo list chứa đường dẫn các file .png
png_files = []

for root, dirs, files in os.walk(root_dir):
    for file in files:
        if file.endswith(".png"):
            full_path = os.path.join(root, file)
            png_files.append(full_path)

# In ra toàn bộ danh sách
for path in png_files:
    print(f'"{path}"')
