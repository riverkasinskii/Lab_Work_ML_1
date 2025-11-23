import os
from PIL import Image

class ImageLoader:
    def __init__(self, max_images=None):
        self.max_images = max_images

    def load_from_folder(self, folder):
        images = []
        for root, dirs, files in os.walk(folder):
            for f in files:
                if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                    path = os.path.join(root, f)
                    try:
                        img = Image.open(path)
                        images.append((img, path))
                    except Exception:
                        continue
                    if self.max_images and len(images) >= self.max_images:
                        return images
        return images
