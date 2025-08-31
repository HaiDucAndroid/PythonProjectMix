import numpy as np
from PIL import Image, ImageDraw
from collections import deque
import math
import cv2
from PIL import Image


class BitmapSkeletonizer:

    def skeletonize(self, bitmap):
        """
        Skeletonize bitmap using Zhang-Suen thinning algorithm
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
        """
        Convert bitmap to binary array
        """
        width = bitmap.width
        height = bitmap.height
        binary_array = np.zeros((height, width), dtype=int)

        # Convert to grayscale if needed
        if bitmap.mode != 'L':
            bitmap = bitmap.convert('L')

        pixels = np.array(bitmap)

        for y in range(height):
            for x in range(width):
                # Get pixel value (grayscale)
                gray = pixels[y, x]
                # Threshold: 1 = foreground, 0 = background
                binary_array[y, x] = 1 if gray > 60 else 0

        return binary_array

    def binary_array_to_bitmap(self, binary_array, width, height):
        """
        Convert binary array back to bitmap
        """
        bitmap_array = np.zeros((height, width, 4), dtype=np.uint8)  # RGBA

        for y in range(height):
            for x in range(width):
                if binary_array[y, x] == 1:
                    # Black pixel
                    bitmap_array[y, x] = [0, 0, 0, 255]  # Black, fully opaque
                else:
                    # Transparent pixel
                    bitmap_array[y, x] = [0, 0, 0, 0]  # Transparent

        return Image.fromarray(bitmap_array, 'RGBA')

    def zhang_suen_thinning(self, image, width, height):
        """
        Zhang-Suen thinning algorithm
        """
        has_changed = True

        while has_changed:
            has_changed = False

            # Subiteration 1
            to_remove_1 = []
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if image[y, x] == 1 and self.should_remove_pixel_1(image, x, y):
                        to_remove_1.append((x, y))

            for x, y in to_remove_1:
                image[y, x] = 0
                has_changed = True

            # Subiteration 2
            to_remove_2 = []
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if image[y, x] == 1 and self.should_remove_pixel_2(image, x, y):
                        to_remove_2.append((x, y))

            for x, y in to_remove_2:
                image[y, x] = 0
                has_changed = True

    def should_remove_pixel_1(self, image, x, y):
        """
        Check conditions for subiteration 1
        """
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
        a = self.transitions_01(p)
        if a != 1:
            return False

        # Condition 3: P2 * P4 * P6 = 0
        if p[1] * p[3] * p[5] != 0:
            return False

        # Condition 4: P4 * P6 * P8 = 0
        if p[3] * p[5] * p[7] != 0:
            return False

        return True

    def should_remove_pixel_2(self, image, x, y):
        """
        Check conditions for subiteration 2
        """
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
        a = self.transitions_01(p)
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
        """
        Count number of neighbors with value 1
        """
        return int(p[1] + p[2] + p[3] + p[4] + p[5] + p[6] + p[7] + p[8])

    def transitions_01(self, p):
        """
        Count transitions from 0 to 1 in 8-connectivity
        """
        count = 0
        neighbors = [p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[1]]  # circular

        for i in range(8):
            if neighbors[i] == 0 and neighbors[i + 1] == 1:
                count += 1

        return count


class DashLineMaker:
    def __init__(self):
        self.pixel_batch_number = 400
        self.pixel_distance_number = 5
        self.paths = []
        self.current_path = []

        self.display_bitmap = None
        self.output_bitmap = None
        self.output_bitmap2 = None

        self.visited = None
        self.queue_last_red_pixel = deque()

    def set_bitmap(self, bitmap: Image.Image):
        self.display_bitmap = bitmap.convert("RGBA").copy()
        self.output_bitmap = Image.new("RGBA", self.display_bitmap.size)
        self.output_bitmap2 = Image.new("RGBA", self.display_bitmap.size)
        self.visited = np.zeros((bitmap.height, bitmap.width), dtype=bool)
        self.queue_last_red_pixel.clear()
        self.paths.clear()

        self.find_all_red_pixels_and_flood_fill(self.display_bitmap)

    def return_output_bitmap_with_paths(self) -> Image.Image:
        draw = ImageDraw.Draw(self.output_bitmap2)
        for path in self.paths:
            if len(path) > 1:
                draw.line(path, fill=(0, 0, 255, 255), width=4)
        return self.output_bitmap2

    def is_red(self, rgba):
        r, g, b, a = rgba
        return r > 50 and g < 100 and b < 100 and a > 5

    def find_all_red_pixels_and_flood_fill(self, bitmap: Image.Image):
        w, h = bitmap.size
        pixels = bitmap.load()
        for y in range(h):
            for x in range(w):
                if self.is_red(pixels[x, y]) and not self.visited[y, x]:
                    self.flood_fill_from_pixel(x, y, bitmap)
        self.process_flood_fill_queue()

    def flood_fill_from_pixel(self, start_x, start_y, bitmap: Image.Image):
        w, h = bitmap.size
        queue_bfs = deque()
        queue_bfs.append((start_x, start_y))
        self.visited[start_y, start_x] = True
        last_red_pixel = (start_x, start_y)
        pixels = bitmap.load()

        while queue_bfs:
            x, y = queue_bfs.popleft()
            last_red_pixel = (x, y)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1),
                           (-1, -1), (1, 1), (-1, 1), (1, -1)]:
                new_x = x + dx
                new_y = y + dy
                if 0 <= new_x < w and 0 <= new_y < h:
                    if not self.visited[new_y, new_x] and self.is_red(pixels[new_x, new_y]):
                        self.visited[new_y, new_x] = True
                        queue_bfs.append((new_x, new_y))
        self.queue_last_red_pixel.append(last_red_pixel)

    def process_flood_fill_queue(self):
        while self.queue_last_red_pixel:
            x, y = self.queue_last_red_pixel.popleft()
            self.flood_fill_animated_bfs(x, y)

    def flood_fill_animated_bfs(self, start_x, start_y):
        w, h = self.display_bitmap.size
        pixels = self.display_bitmap.load()
        visited_bfs = np.zeros((h, w), dtype=bool)
        queue = deque()
        queue.append((start_x, start_y))
        missed_stack = deque()
        prev_x, prev_y = start_x, start_y
        draw_display = self.display_bitmap.load()
        draw_output = self.output_bitmap.load()

        path = [(prev_x, prev_y)]

        while queue:
            count = 0
            while queue and count < self.pixel_batch_number:
                x, y = queue.popleft()
                if not (0 <= x < w and 0 <= y < h):
                    continue
                if visited_bfs[y, x]:
                    continue
                if not self.is_red(pixels[x, y]):
                    continue
                if abs(x - prev_x) + abs(y - prev_y) > self.pixel_distance_number:
                    missed_stack.append((x, y))
                    missed_stack.append((x, y))
                    continue

                alpha = max(50, min(255, pixels[x, y][0]))
                black_shade = (0, 0, 0, alpha)
                draw_display[x, y] = black_shade
                draw_output[x, y] = black_shade
                path.append((x, y))
                visited_bfs[y, x] = True
                prev_x, prev_y = x, y

                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1),
                               (-1, -1), (1, 1), (-1, 1), (1, -1)]:
                    queue.append((x + dx, y + dy))
                count += 1

            if len(path) > 1:
                self.paths.append(path)
            path = [(prev_x, prev_y)]

            if not queue and missed_stack:
                mx, my = missed_stack.pop()
                prev_x, prev_y = mx, my
                queue.append((mx, my))


def zhang_suen_thinning_cv(image: Image.Image) -> Image.Image:
    # Chuyển ảnh RGBA -> numpy array
    rgba = np.array(image)

    # Lọc các pixel có màu đỏ đậm (ví dụ R > 200, G < 80, B < 80, A > 0)
    red_mask = (
        (rgba[:, :, 0] > 150) &  # R
        (rgba[:, :, 1] < 100) &  # G
        (rgba[:, :, 2] < 100) &  # B
        (rgba[:, :, 3] > 0)      # Alpha > 0
    )

    # Tạo ảnh nhị phân trắng đen để skeletonize
    binary = np.zeros_like(rgba[:, :, 0], dtype=np.uint8)
    binary[red_mask] = 255  # foreground là nét đỏ

    # Invert để foreground là trắng như yêu cầu thuật toán
    binary = cv2.bitwise_not(binary)

    # Skeletonize
    skeleton = cv2.ximgproc.thinning(binary, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN)

    # Invert lại để nét là đen
    skeleton = cv2.bitwise_not(skeleton)

    # Convert thành ảnh RGBA: nét đen trên nền trong suốt
    h, w = skeleton.shape
    result = np.zeros((h, w, 4), dtype=np.uint8)
    result[skeleton == 0] = [0, 0, 0, 0]       # Transparent
    result[skeleton != 0] = [255, 0, 0, 255]   # Màu đỏ đậm

    return Image.fromarray(result)



# # 1. Skeleton hóa bitmap trước
# skeletonizer = BitmapSkeletonizer()
# skeleton_bitmap = skeletonizer.skeletonize(input_bitmap)
# skeleton_bitmap.show(title="Skeletonized")  # Test bước 1
# #
# # 2. Truyền ảnh skeleton vào DashLineMaker
# dash = DashLineMaker()
# dash.set_bitmap(skeleton_bitmap)
#
# # 3. Vẽ dashed line từ vùng màu đỏ sau skeleton
# result_img = dash.return_output_bitmap_with_paths()
# result_img.show(title="DashLine Output")  # Kết quả cuối cùng
