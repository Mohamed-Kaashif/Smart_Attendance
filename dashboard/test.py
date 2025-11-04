import face_recognition
import numpy as np
from PIL import Image
import os

print("--- Starting image test ---")
KNOWN_FACES_DIR = r"D:\Programming\EduSense\dashboard\assets\faces"

# Use the exact filename of your "clean" screenshot
# Make sure this file exists!
filename_to_test = "final.png" 
img_path = os.path.join(KNOWN_FACES_DIR, filename_to_test)

if not os.path.exists(img_path):
    print(f"❌ FATAL: Cannot find file at: {img_path}")
else:
    try:
        print(f"Attempting to load {img_path} with PIL...")
        
        # Method 1: The PIL method
        img_pil = Image.open(img_path).convert("RGB")
        rgb_image_array = np.array(img_pil, dtype=np.uint8)
        print("✅ PIL load and convert to array: SUCCESS")
        
        print("Attempting face_recognition.face_encodings...")
        encodings_pil = face_recognition.face_encodings(rgb_image_array)
        print("✅ face_recognition.face_encodings (from PIL): SUCCESS")
        if not encodings_pil:
            print("⚠️ No face found, but library worked.")
        
        # Method 2: The face_recognition loader
        print(f"\nAttempting to load {img_path} with face_recognition loader...")
        img_fr = face_recognition.load_image_file(img_path)
        print("✅ face_recognition.load_image_file: SUCCESS")

        print("Attempting face_recognition.face_encodings...")
        encodings_fr = face_recognition.face_encodings(img_fr)
        print("✅ face_recognition.face_encodings (from FR loader): SUCCESS")
        if not encodings_fr:
            print("⚠️ No face found, but library worked.")

        print("\n🎉 --- TEST PASSED --- 🎉")

    except Exception as e:
        print(f"\n❌ --- TEST FAILED --- ❌")
        print(f"ERROR: {e}")
        print("This confirms the problem is your Python environment, not the image.")