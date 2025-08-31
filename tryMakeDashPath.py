import numpy as np
from PIL import Image, ImageDraw
from collections import deque
import math
from typing import List, Tuple, Callable, Optional
import threading
import time
import os


class BitmapSkeletonizer:

    def skeletonize(self, bitmap):
        """
        Skeletonize a bitmap using Zhang-Suen thinning algorithm
        Args:
            bitmap: PIL Image object
        Returns:
            PIL Image object (skeletonized)
        """
        # Convert bitmap to binary array
        binary_array = self.bitmap_to_binary_array(bitmap)
        width = bitmap.width
        height = bitmap.height

        # Apply Zhang-Suen algorithm
        self.zhang_suen_thinning(binary_array, width, height)

        # Convert binary array back to bitmap
        return self.binary_array_to_bitmap(binary_array, width, height)

    def bitmap_to_binary_array(self, bitmap):
        """Convert PIL Image to binary numpy array"""
        width = bitmap.width
        height = bitmap.height
        binary_array = np.zeros((height, width), dtype=int)

        for y in range(height):
            for x in range(width):
                pixel = bitmap.getpixel((x, y))

                # Handle different image modes
                if isinstance(pixel, tuple):
                    # RGB or RGBA
                    if len(pixel) >= 4:  # RGBA
                        gray = pixel[3]  # Alpha channel
                    else:  # RGB
                        gray = sum(pixel[:3]) // 3  # Simple grayscale conversion
                else:
                    # Grayscale
                    gray = pixel

                # Threshold: 1 = foreground, 0 = background
                binary_array[y, x] = 1 if gray > 10 else 0

        return binary_array

    def binary_array_to_bitmap(self, binary_array, width, height):
        """Convert binary numpy array back to PIL Image"""
        bitmap = Image.new('RGBA', (width, height), (0, 0, 0, 0))

        for y in range(height):
            for x in range(width):
                if binary_array[y, x] == 1:
                    bitmap.putpixel((x, y), (0, 0, 0, 255))  # Black
                else:
                    bitmap.putpixel((x, y), (0, 0, 0, 0))  # Transparent

        return bitmap

    def zhang_suen_thinning(self, image, width, height):
        """Apply Zhang-Suen thinning algorithm"""
        has_changed = True

        while has_changed:
            has_changed = False

            # Subiteration 1
            to_remove1 = []
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if image[y, x] == 1 and self.should_remove_pixel1(image, x, y):
                        to_remove1.append((x, y))

            for x, y in to_remove1:
                image[y, x] = 0
                has_changed = True

            # Subiteration 2
            to_remove2 = []
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if image[y, x] == 1 and self.should_remove_pixel2(image, x, y):
                        to_remove2.append((x, y))

            for x, y in to_remove2:
                image[y, x] = 0
                has_changed = True

    def should_remove_pixel1(self, image, x, y):
        """Check if pixel should be removed in subiteration 1"""
        # Get 8 neighbors (clockwise from top)
        p = np.zeros(9, dtype=int)
        p[0] = image[y, x]  # center
        p[1] = image[y - 1, x]  # top
        p[2] = image[y - 1, x + 1]  # top-right
        p[3] = image[y, x + 1]  # right
        p[4] = image[y + 1, x + 1]  # bottom-right
        p[5] = image[y + 1, x]  # bottom
        p[6] = image[y + 1, x - 1]  # bottom-left
        p[7] = image[y, x - 1]  # left
        p[8] = image[y - 1, x - 1]  # top-left

        # Condition 1: 2 <= B(P1) <= 6
        b = self.black_neighbors(p)
        if b < 2 or b > 6:
            return False

        # Condition 2: A(P1) = 1
        a = self.transitions01(p)
        if a != 1:
            return False

        # Condition 3: P2 * P4 * P6 = 0
        if p[1] * p[3] * p[5] != 0:
            return False

        # Condition 4: P4 * P6 * P8 = 0
        if p[3] * p[5] * p[7] != 0:
            return False

        return True

    def should_remove_pixel2(self, image, x, y):
        """Check if pixel should be removed in subiteration 2"""
        # Get 8 neighbors (clockwise from top)
        p = np.zeros(9, dtype=int)
        p[0] = image[y, x]  # center
        p[1] = image[y - 1, x]  # top
        p[2] = image[y - 1, x + 1]  # top-right
        p[3] = image[y, x + 1]  # right
        p[4] = image[y + 1, x + 1]  # bottom-right
        p[5] = image[y + 1, x]  # bottom
        p[6] = image[y + 1, x - 1]  # bottom-left
        p[7] = image[y, x - 1]  # left
        p[8] = image[y - 1, x - 1]  # top-left

        # Condition 1: 2 <= B(P1) <= 6
        b = self.black_neighbors(p)
        if b < 2 or b > 6:
            return False

        # Condition 2: A(P1) = 1
        a = self.transitions01(p)
        if a != 1:
            return False

        # Condition 3: P2 * P4 * P8 = 0
        if p[1] * p[3] * p[7] != 0:
            return False

        # Condition 4: P2 * P6 * P8 = 0
        if p[1] * p[5] * p[7] != 0:
            return False

        return True

    def black_neighbors(self, p):
        """Count the number of neighbors with value 1"""
        return p[1] + p[2] + p[3] + p[4] + p[5] + p[6] + p[7] + p[8]

    def transitions01(self, p):
        """Count transitions from 0 to 1 in 8-connectivity"""
        count = 0
        neighbors = [p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[1]]  # circular

        for i in range(8):
            if neighbors[i] == 0 and neighbors[i + 1] == 1:
                count += 1

        return count


import numpy as np
from PIL import Image, ImageDraw
from collections import deque
import threading
import time


class Path:
    """Simple Path class to mimic Android Path"""

    def __init__(self):
        self.points = []
        self.commands = []

    def move_to(self, x, y):
        self.points.append((x, y))
        self.commands.append("move")

    def line_to(self, x, y):
        self.points.append((x, y))
        self.commands.append("line")


class DashLineMaker:
    def __init__(self):
        self.TAG = "DashLineMaker"
        self.display_bitmap = None
        self.output_bitmap = None
        self.output_bitmap2 = None

        self.visited = None
        self.queue_last_red_pixel = deque()
        self.paths = []
        self.current_path = []

        self.pixel_batch_number = 40000
        self.pixel_distance_number = 5

        # Dash pattern settings
        self.stroke_width = 2
        self.dash_length = 1
        self.gap_length = 300
        self.line_color = (0, 0, 0)  # Blue color

    def set_bitmap(self, bitmap: Image.Image, on_bitmap_processed: Optional[Callable] = None):
        """
        Set bitmap and process it to find red pixels and create paths
        """

        def process_bitmap():
            self.paths = []

            # Convert PIL Image to numpy array for easier pixel manipulation
            if bitmap.mode != 'RGBA':
                self.display_bitmap = bitmap.convert('RGBA')
            else:
                self.display_bitmap = bitmap.copy()

            # Create output bitmaps
            self.output_bitmap = Image.new('RGBA', self.display_bitmap.size, (255, 255, 255, 0))
            self.output_bitmap2 = Image.new('RGBA', self.display_bitmap.size, (255, 255, 255, 0))

            # Initialize visited array
            width, height = self.display_bitmap.size
            self.visited = [[False for _ in range(width)] for _ in range(height)]
            self.queue_last_red_pixel = deque()

            # Process the bitmap
            self.find_all_red_pixels_and_flood_fill()

            if on_bitmap_processed:
                on_bitmap_processed()

        # Run in a separate thread to mimic coroutine behavior
        thread = threading.Thread(target=process_bitmap)
        thread.start()
        thread.join()  # Wait for completion

    def return_output_bitmap_with_paths(self) -> Image.Image:
        """
        Return bitmap with dashed paths drawn
        """
        draw = ImageDraw.Draw(self.output_bitmap2)

        for path in self.paths:
            if len(path) > 1:
                self._draw_dashed_line(draw, path)

        return self.output_bitmap2

    def _draw_dashed_line(self, draw: ImageDraw.Draw, path: List[Tuple[int, int]]):
        """
        Draw a dashed line following the path
        """
        if len(path) < 2:
            return
        #
        # print(f" fasdfasdfasdf {len(path)}")
        # if len(path) > 1000:
        #     self.stroke_width = 8
        #     self.dash_length = 50
        #     self.gap_length = 20
        #     self.line_color = (255, 0, 0)  # Red
        #
        # elif len(path) > 700:
        #     self.stroke_width = 7
        #     self.dash_length = 45
        #     self.gap_length = 18
        #     self.line_color = (255, 128, 0)  # Orange
        #
        # elif len(path) > 500:
        #     self.stroke_width = 6
        #     self.dash_length = 40
        #     self.gap_length = 15
        #     self.line_color = (255, 255, 0)  # Yellow
        #
        # elif len(path) > 300:
        #     self.stroke_width = 4
        #     self.dash_length = 25
        #     self.gap_length = 10
        #     self.line_color = (0, 255, 0)  # Green
        #
        # elif len(path) > 150:
        #     self.stroke_width = 3
        #     self.dash_length = 15
        #     self.gap_length = 6
        #     self.line_color = (0, 255, 255)  # Cyan
        #
        # else:
        #     self.stroke_width = 2
        #     self.dash_length = 10
        #     self.gap_length = 4
        #     self.line_color = (0, 0, 255)  # Blue

        total_distance = 0
        dash_on = True
        current_dash_length = 0

        for i in range(1, len(path)):
            x1, y1 = path[i - 1]
            x2, y2 = path[i]

            # Calculate distance between points
            dx = x2 - x1
            dy = y2 - y1
            distance = (dx * dx + dy * dy) ** 0.5

            if distance == 0:
                continue

            # Draw line segment with dash pattern
            steps = max(1, int(distance))
            for step in range(steps):
                t = step / steps if steps > 1 else 0
                x = x1 + t * dx
                y = y1 + t * dy

                # Check if we should draw or skip (dash pattern)
                if dash_on:
                    # Draw a small circle to simulate thick line
                    draw.ellipse([x - self.stroke_width, y - self.stroke_width,
                                  x + self.stroke_width, y + self.stroke_width],
                                 fill=self.line_color,    outline=(0, 0, 0)
)

                current_dash_length += 1

                # Toggle dash pattern
                if dash_on and current_dash_length >= self.dash_length:
                    dash_on = False
                    current_dash_length = 0
                elif not dash_on and current_dash_length >= self.gap_length:
                    dash_on = True
                    current_dash_length = 0

    def find_all_red_pixels_and_flood_fill(self):
        """
        Find all red pixels and perform flood fill
        """
        width, height = self.display_bitmap.size

        for y in range(height):
            for x in range(width):
                pixel = self.display_bitmap.getpixel((x, y))
                if self.is_red(pixel) and not self.visited[y][x]:
                    self.flood_fill_from_pixel(x, y)

        self.process_flood_fill_queue()

    def flood_fill_from_pixel(self, start_x: int, start_y: int):
        """
        Perform flood fill from a specific red pixel
        """
        width, height = self.display_bitmap.size
        queue_bfs = deque()
        start_coordinate = (start_x, start_y)
        queue_bfs.append(start_coordinate)
        self.visited[start_y][start_x] = True
        last_red_pixel_queued = start_coordinate

        # Perform flood fill with BFS
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1),
                      (1, 1), (1, -1), (-1, 1), (-1, -1)]

        while queue_bfs:
            x, y = queue_bfs.popleft()
            last_red_pixel_queued = (x, y)

            for dx, dy in directions:
                new_x = x + dx
                new_y = y + dy

                if not (0 <= new_x < width and 0 <= new_y < height):
                    continue
                if self.visited[new_y][new_x]:
                    continue

                pixel = self.display_bitmap.getpixel((new_x, new_y))
                if self.is_red(pixel):
                    queue_bfs.append((new_x, new_y))
                    self.visited[new_y][new_x] = True

        self.queue_last_red_pixel.append(last_red_pixel_queued)

    def process_flood_fill_queue(self):
        """
        Process the flood fill queue
        """

        def process_next_flood_fill():
            if self.queue_last_red_pixel:
                x, y = self.queue_last_red_pixel.popleft()
                self.flood_fill_animated_bfs(x, y, process_next_flood_fill)

        process_next_flood_fill()

    def is_red(self, color: Tuple[int, int, int, int]) -> bool:
        """
        Check if color is red
        """
        if len(color) == 3:
            r, g, b = color
            a = 255
        else:
            r, g, b, a = color
        return r > 50 and g < 100 and b < 100 and a > 5

    def flood_fill_animated_bfs(self, start_x: int, start_y: int, on_complete: Callable):
        """
        Animated flood fill using BFS
        """
        width, height = self.display_bitmap.size
        visited_in_custom_bfs = [[False for _ in range(width)] for _ in range(height)]
        queue = deque()
        queue.append((start_x, start_y))
        missed_stack = deque()
        prev_x = start_x
        prev_y = start_y

        def process_next_batch():
            nonlocal prev_x, prev_y

            self.current_path = []
            self.current_path.append((prev_x, prev_y))  # Start path from previous point
            count = 0

            while queue and count < self.pixel_batch_number:
                x, y = queue.popleft()

                if not (0 <= x < width and 0 <= y < height):
                    continue
                if visited_in_custom_bfs[y][x]:
                    continue

                pixel = self.display_bitmap.getpixel((x, y))
                if not self.is_red(pixel):
                    continue

                if abs(x - prev_x) + abs(y - prev_y) > self.pixel_distance_number:
                    missed_stack.append((x, y))
                    missed_stack.append((x, y))
                    continue

                # Process the pixel
                if len(pixel) == 4:
                    r, g, b, a = pixel
                else:
                    r, g, b = pixel
                    a = 255

                alpha = max(50, min(255, r))
                black_shade = (0, 0, 0, alpha)

                # Convert PIL image to numpy array for pixel manipulation
                img_array = np.array(self.display_bitmap)
                img_array[y, x] = black_shade
                self.display_bitmap = Image.fromarray(img_array)

                output_array = np.array(self.output_bitmap)
                output_array[y, x] = black_shade
                self.output_bitmap = Image.fromarray(output_array)

                self.current_path.append((x, y))
                visited_in_custom_bfs[y][x] = True

                # Add neighbors to queue
                queue.append((x + 1, y))
                queue.append((x - 1, y))
                queue.append((x, y + 1))
                queue.append((x, y - 1))
                queue.append((x + 1, y + 1))
                queue.append((x - 1, y - 1))
                queue.append((x + 1, y - 1))
                queue.append((x - 1, y + 1))

                count += 1
                prev_x = x
                prev_y = y

            self.paths.append(self.current_path)
            self.current_path = []

            if queue:
                process_next_batch()
            else:
                if missed_stack:
                    miss_x, miss_y = missed_stack.pop()
                    prev_x = miss_x
                    prev_y = miss_y
                    queue.append((miss_x, miss_y))
                    process_next_batch()
                else:
                    on_complete()

        # Initial call to start processing
        process_next_batch()


def tint_bitmap(bitmap: Image.Image, color: Tuple[int, int, int] = (255, 0, 0)) -> Image.Image:
    """
    Tint a bitmap with a specified color (equivalent to Android's PorterDuff.Mode.SRC_IN)

    Args:
        bitmap: Input PIL Image
        color: RGB tuple for tint color, default is red (255, 0, 0)

    Returns:
        Tinted PIL Image
    """
    # Convert to RGBA if not already
    if bitmap.mode != 'RGBA':
        bitmap = bitmap.convert('RGBA')

    # Convert to numpy array for easier manipulation
    bitmap_array = np.array(bitmap)
    result_array = np.zeros_like(bitmap_array)

    # Apply SRC_IN mode: keep alpha from source, replace RGB with tint color
    # Only apply tint where source pixel has alpha > 0
    mask = bitmap_array[:, :, 3] > 0  # Alpha channel mask

    # Set RGB channels to tint color where mask is True
    result_array[:, :, 0][mask] = color[0]  # Red channel
    result_array[:, :, 1][mask] = color[1]  # Green channel
    result_array[:, :, 2][mask] = color[2]  # Blue channel
    result_array[:, :, 3][mask] = bitmap_array[:, :, 3][mask]  # Alpha channel (keep original)

    return Image.fromarray(result_array, 'RGBA')


#
# folder_path = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2/Cartoon/(8)MargeSimpson"
# webp_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".webp")]
# webp_files.sort()  # sắp xếp để đảm bảo file cuối là file đúng cuối
#
# print(f"🔍 Tổng số file .webp tìm thấy: {len(webp_files)}")
#
# if len(webp_files) <= 1:
#     print("⚠️ Không đủ file để xử lý (>=2)")
# else:
#     for filename in webp_files[:-1]:  # BỎ FILE CUỐI CÙNG
#         file_path = os.path.join(folder_path, filename)
#         print(f"\n📂 Đang xử lý file: {file_path}")
#
#         try:
#             input_bitmap = Image.open(file_path).convert("RGBA")
#             print(f"🖼️ Kích thước ảnh: {input_bitmap.size}, Mode: {input_bitmap.mode}")
#
#             skeletonizer = BitmapSkeletonizer()
#             skeleton_bitmap = skeletonizer.skeletonize(input_bitmap)
#             print(f"💀 Skeleton thành công")
#
#             red_tinted = tint_bitmap(skeleton_bitmap, (255, 0, 0))
#             print(f"❤️ Tint màu đỏ xong")
#
#             dash = DashLineMaker()
#             dash.set_bitmap(red_tinted)
#             print(f"🌀 DashLineMaker set xong, đang tạo output...")
#
#             result_img = dash.return_output_bitmap_with_paths()
#             if result_img is None:
#                 print("⚠️ return_output_bitmap_with_paths trả về None")
#                 continue
#
#             if result_img.size[0] == 0 or result_img.size[1] == 0:
#                 print("⚠️ Ảnh kết quả rỗng, không có gì để lưu")
#                 continue
#
#             save_path = os.path.join(folder_path, filename.replace(".webp", "_dash.png"))
#             result_img.save(save_path)
#             print(f"✅ Đã lưu kết quả vào: {save_path}")
#
#         except Exception as e:
#             print(f"❌ Lỗi khi xử lý {filename}: {e}")
#
# print("\n🎉 KẾT THÚC XỬ LÝ (bỏ file cuối)")
#


#
# input_root = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2/Cartoon"
# output_root = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV4DashLine/Cartoon"
#
# for dir_name in os.listdir(input_root):
#     input_dir = os.path.join(input_root, dir_name)
#     output_dir = os.path.join(output_root, dir_name)
#
#     if not os.path.isdir(input_dir):
#         continue
#
#     os.makedirs(output_dir, exist_ok=True)
#
#     webp_files = [f for f in os.listdir(input_dir) if f.lower().endswith(".webp")]
#     webp_files.sort()
#
#     print(f"\n📁 Folder: {dir_name} | 🔍 Tổng số file .webp: {len(webp_files)}")
#
#     if len(webp_files) <= 1:
#         print("⚠️ Không đủ file để xử lý (>=2)")
#         continue
#
#     for filename in webp_files[:-1]:  # BỎ FILE CUỐI CÙNG
#         file_path = os.path.join(input_dir, filename)
#         print(f"\n📂 Đang xử lý file: {file_path}")
#
#         try:
#             input_bitmap = Image.open(file_path).convert("RGBA")
#             print(f"🖼️ Kích thước ảnh: {input_bitmap.size}, Mode: {input_bitmap.mode}")
#
#             skeletonizer = BitmapSkeletonizer()
#             skeleton_bitmap = skeletonizer.skeletonize(input_bitmap)
#             print(f"💀 Skeleton thành công")
#
#             red_tinted = tint_bitmap(skeleton_bitmap, (255, 0, 0))
#             print(f"❤️ Tint màu đỏ xong")
#
#             dash = DashLineMaker()
#             dash.set_bitmap(red_tinted)
#             print(f"🌀 DashLineMaker set xong, đang tạo output...")
#
#             result_img = dash.return_output_bitmap_with_paths()
#             if result_img is None:
#                 print("⚠️ return_output_bitmap_with_paths trả về None")
#                 continue
#
#             if result_img.size[0] == 0 or result_img.size[1] == 0:
#                 print("⚠️ Ảnh kết quả rỗng, không có gì để lưu")
#                 continue
#
#             save_path = os.path.join(output_dir, filename.replace(".webp", "_dash.png"))
#             result_img.save(save_path)
#             print(f"✅ Đã lưu kết quả vào: {save_path}")
#
#         except Exception as e:
#             print(f"❌ Lỗi khi xử lý {filename}: {e}")
#
# print("\n🎉🎉🎉 XONG RỒI ÔNG CHỦ ƠI! TOÀN BỘ FOLDER ĐÃ ĐƯỢC XỬ LÝ!")
#


import shutil

input_root = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV2/Comic"
output_root = "/Users/haiduc/AndroidStudioProjects/Trace_Art_Data/DataV4/Comic"

for dir_name in os.listdir(input_root):
    input_dir = os.path.join(input_root, dir_name)
    output_dir = os.path.join(output_root, dir_name)

    if not os.path.isdir(input_dir):
        continue

    os.makedirs(output_dir, exist_ok=True)

    webp_files = [f for f in os.listdir(input_dir) if f.lower().endswith(".webp")]
    webp_files.sort()

    print(f"\n📁 Folder: {dir_name} | 🔍 Tổng số file .webp: {len(webp_files)}")

    if len(webp_files) == 0:
        print("⚠️ Không có file để xử lý!")
        continue

    # Xử lý tất cả trừ file cuối
    for filename in webp_files[:-1]:
        file_path = os.path.join(input_dir, filename)
        print(f"\n📂 Đang xử lý file: {file_path}")

        try:
            input_bitmap = Image.open(file_path).convert("RGBA")
            print(f"🖼️ Kích thước ảnh: {input_bitmap.size}, Mode: {input_bitmap.mode}")

            skeletonizer = BitmapSkeletonizer()
            skeleton_bitmap = skeletonizer.skeletonize(input_bitmap)
            print(f"💀 Skeleton thành công")

            red_tinted = tint_bitmap(skeleton_bitmap, (255, 0, 0))
            print(f"❤️ Tint màu đỏ xong")

            dash = DashLineMaker()
            dash.set_bitmap(red_tinted)
            print(f"🌀 DashLineMaker set xong, đang tạo output...")

            result_img = dash.return_output_bitmap_with_paths()
            if result_img is None:
                print("⚠️ return_output_bitmap_with_paths trả về None")
                continue

            if result_img.size[0] == 0 or result_img.size[1] == 0:
                print("⚠️ Ảnh kết quả rỗng, không có gì để lưu")
                continue

            save_path = os.path.join(output_dir, filename.replace(".webp", ".webp"))
            result_img2 = tint_bitmap(result_img)
            result_img2.save(save_path)
            print(f"✅ Đã lưu kết quả vào: {save_path}")

        except Exception as e:
            print(f"❌ Lỗi khi xử lý {filename}: {e}")

    # Copy file cuối cùng y chang qua folder mới
    last_file = webp_files[-1]
    src_last = os.path.join(input_dir, last_file)
    dst_last = os.path.join(output_dir, last_file)
    try:
        shutil.copy2(src_last, dst_last)
        print(f"\n📦 File cuối cùng '{last_file}' đã được copy sang {dst_last} ✅ (không xử lý)")
    except Exception as e:
        print(f"❌ Lỗi khi copy file cuối: {e}")

print("\n🎉🎉🎉 DONE! Toàn bộ folder đã xử lý + copy file cuối cùng chuẩn chỉnh!")
