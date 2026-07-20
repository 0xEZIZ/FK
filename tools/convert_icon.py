from PIL import Image
import os

def convert_to_ico():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo köki
    img_path = os.path.join(root, "logo main.png")
    ico_path = os.path.join(root, "app_icon.ico")
    
    if not os.path.exists(img_path):
        print(f"Error: {img_path} not found.")
        return

    img = Image.open(img_path)
    
    # Icons usually need multiple sizes
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    
    # Ensure it's RGBA
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
        
    img.save(ico_path, format='ICO', sizes=icon_sizes)
    print(f"Successfully converted {img_path} to {ico_path}")

if __name__ == "__main__":
    convert_to_ico()
