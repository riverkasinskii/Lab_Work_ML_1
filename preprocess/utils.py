import os
import hashlib
from typing import Dict
from collections import defaultdict
import config

IMAGE_EXTS = {".png", ".jpg", ".jpeg"}

class DatasetUtils:
   
    def compute_md5(self, path: str, block_size: int = 65536) -> str:
        md5 = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(block_size), b""):
                md5.update(chunk)
        return md5.hexdigest()
        
    def collect_hashes(self, folder: str) -> Dict[str, str]:
        
        hashes = {}

        for root, _, files in os.walk(folder):
            for filename in files:
                if not filename.lower().endswith(tuple(IMAGE_EXTS)):
                    continue

                path = os.path.join(root, filename)
                file_hash = self.compute_md5(path)
                hashes[file_hash] = path

        return hashes
        
    def count_images(self, folder: str) -> int:
        return sum(
            1
            for _, _, files in os.walk(folder)
            for f in files
            if f.lower().endswith(tuple(IMAGE_EXTS))
        )
        
    def count_per_class(self, split: str) -> Dict[str, int]:
        
        base = os.path.join(config.BASE_DIR, "data", split)

        counts = defaultdict(int)

        for root, _, files in os.walk(base):
            cls_name = os.path.basename(root)

            num = sum(
                1
                for f in files
                if f.lower().endswith(tuple(IMAGE_EXTS))
            )

            if num > 0:
                counts[cls_name] += num

        return counts
