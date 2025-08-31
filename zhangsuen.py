import cv2
import numpy as np
from PIL import Image


def zhang_suen_thinning_cv(image: Image.Image) -> Image.Image:
    # Convert PIL image to grayscale OpenCV image
    img = np.array(image.convert("L"))

    # Threshold để tạo binary image (nét đen trên nền trắng)
    _, binary = cv2.threshold(img, 60, 255, cv2.THRESH_BINARY)

    # Đảo ngược: nét trắng nền đen để dùng với OpenCV thinning
    binary = cv2.bitwise_not(binary)

    # Áp dụng thuật toán Zhang-Suen từ OpenCV
    skeleton = cv2.ximgproc.thinning(binary, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN)

    # Đảo ngược lại: nét đen nền trắng (tùy bạn muốn)
    skeleton = cv2.bitwise_not(skeleton)

    # Chuyển thành ảnh RGBA để hiển thị đẹp
    rgba = cv2.cvtColor(skeleton, cv2.COLOR_GRAY2RGBA)
    pil_result = Image.fromarray(rgba)

    return pil_result


input_bitmap = Image.open("/Users/haiduc/Downloads/850/co net do/(6)_data_1/step_1_000000.png")
skeleton_bitmap = zhang_suen_thinning_cv(input_bitmap)
skeleton_bitmap.show()
