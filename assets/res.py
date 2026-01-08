import cv2
import os

# -----------------------------
# INPUT: single image or folder
# -----------------------------
input_path = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN\assets\image\low_res\photo1.jpg"

# -----------------------------
# OUTPUT: folder for low-res blurred images
# -----------------------------
output_folder = r"C:\Users\Ajay Kamani\Desktop\MAJOR PROJECT\Real-ESRGAN\assets\image\low_blur"
os.makedirs(output_folder, exist_ok=True)

# -----------------------------
# Desired low-res size
# -----------------------------
LOW_RES_SIZE = (179, 179)  # width x height

# -----------------------------
# Function to process a single image
# -----------------------------
def process_image(img_path):
    img = cv2.imread(img_path)
    if img is None:
        print(f"❌ Cannot read {img_path}")
        return

    height, width = img.shape[:2]
    print(f"Processing {img_path} | Original size: {width}x{height}")

    # Resize directly to 179x179
    low_res_img = cv2.resize(img, LOW_RES_SIZE, interpolation=cv2.INTER_AREA)

    # Apply Gaussian blur to simulate low-quality
    blurred_img = cv2.GaussianBlur(low_res_img, (5, 5), sigmaX=1.5)

    # Save to output folder
    output_file = os.path.join(output_folder, os.path.basename(img_path))
    success = cv2.imwrite(output_file, blurred_img)
    if success:
        print(f"✅ Saved: {output_file} | Size: {LOW_RES_SIZE[0]}x{LOW_RES_SIZE[1]}")
    else:
        print(f"❌ Failed to save: {output_file}")

# -----------------------------
# Main logic: check if file or folder
# -----------------------------
if os.path.isfile(input_path):
    process_image(input_path)
elif os.path.isdir(input_path):
    images_found = False
    for f in os.listdir(input_path):
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            images_found = True
            process_image(os.path.join(input_path, f))
    if not images_found:
        print("⚠️ No images found in the folder!")
else:
    print("❌ Input path does not exist!")

print("✅ Done! Check the 'low_blur' folder.")
