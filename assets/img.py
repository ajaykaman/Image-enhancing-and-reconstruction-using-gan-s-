import cv2
import os

# Correct: image_path should be a string
image_path = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN\assets\image\low_blur\numberplate.jpg"

# Check if file exists
if not os.path.exists(image_path):
    print("File does not exist:", image_path)
else:
    img = cv2.imread(image_path)
    if img is None:
        print("Failed to read the image. Check file format or path.")
    else:
        print("Width:", img.shape[1])
        print("Height:", img.shape[0])
