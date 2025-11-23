import os
import shutil
import random
from typing import Iterable, Dict, List

IMG_EXTENSIONS = {".png", ".jpg", ".jpeg"}


class DatasetSplitter:   
   
    def ensure_dirs(self, base_dir: str, splits: Iterable[str]) -> None:
        for split in splits:
            os.makedirs(os.path.join(base_dir, split), exist_ok=True)
                
    def get_image_files(self, folder: str, extensions: Iterable[str] = IMG_EXTENSIONS) -> List[str]:
        return [
            os.path.join(folder, f)
            for f in os.listdir(folder)
            if os.path.splitext(f)[1].lower() in extensions
        ]
        
    def split_and_copy_images(
        self,
        source_dir: str,
        target_dir: str,
        images_per_class: Dict[str, int],
    ) -> None:
        
        self.ensure_dirs(target_dir, images_per_class.keys())
                
        class_names = [
            d for d in os.listdir(source_dir)
            if os.path.isdir(os.path.join(source_dir, d))
        ]
                
        for class_name in class_names:

            class_dir = os.path.join(source_dir, class_name)
            all_images = self.get_image_files(class_dir, IMG_EXTENSIONS)

            total_required = sum(images_per_class.values())
            available = len(all_images)

            if available < total_required:
                raise ValueError(
                    f"Класс '{class_name}' содержит только {available} изображений, "
                    f"а требуется минимум {total_required}"
                )

            random.shuffle(all_images)
                       
            idx_train = images_per_class["train"]
            idx_val = idx_train + images_per_class["val"]
                        
            split_paths = {
                "train": all_images[:idx_train],
                "val":   all_images[idx_train:idx_val],
                "test":  all_images[idx_val:idx_val + images_per_class["test"]],
            }
                        
            for split, imgs in split_paths.items():
                split_dir = os.path.join(target_dir, split, class_name)
                os.makedirs(split_dir, exist_ok=True)

                for img in imgs:
                    shutil.copy(img, os.path.join(split_dir, os.path.basename(img)))

            print(f"Класс {class_name}: "
                  f"{images_per_class['train']} train, "
                  f"{images_per_class['val']} val, "
                  f"{images_per_class['test']} test")
                   
