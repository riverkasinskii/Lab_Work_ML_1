import os
import random
import shutil
from collections import defaultdict
from typing import Dict
import config

class DatasetFiller:
   
    def fill_splits(
        self,
        source_dir: str,
        target_base: str,
        target_total: Dict[str, int],
        target_per_class: Dict[str, int]
    ):
               
        train_hashes = self.utils.collect_hashes(config.TRAIN_DIR)
        val_hashes   = self.utils.collect_hashes(config.VAL_DIR)
        test_hashes  = self.utils.collect_hashes(config.TEST_DIR)

        dup_dir = os.path.join(config.BASE_DIR, "duplicates")
        dup_hashes = self.utils.collect_hashes(dup_dir) if os.path.exists(dup_dir) else {}

        existing_hashes = (
            set(train_hashes.keys()) |
            set(val_hashes.keys()) |
            set(test_hashes.keys()) |
            set(dup_hashes.keys())
        )
               
        pool = defaultdict(list)

        for cls in os.listdir(source_dir):
            class_dir = os.path.join(source_dir, cls)
            if not os.path.isdir(class_dir):
                continue

            for filename in os.listdir(class_dir):
                if not filename.lower().endswith(tuple(self.utils.IMAGE_EXTS)):
                    continue

                path = os.path.join(class_dir, filename)
                h = self.utils.compute_md5(path)

                if h not in existing_hashes:
                    pool[cls].append(path)
                            
        for cls in pool:
            random.shuffle(pool[cls])
                   
        need = {}
        for split in ["train", "val", "test"]:
            current = self.utils.count_images(os.path.join(target_base, split))
            required = target_total[split]
            need[split] = required - current
                   
                
        for split in ["train", "val", "test"]:

            need_count = need[split]
            if need_count <= 0:
                continue
                        
            split_dir = os.path.join(target_base, split)

            for cls, files in pool.items():
                if need_count <= 0:
                    break

               
                taken = min(len(files), min(need_count, target_per_class[split]))

                selected = files[:taken]
                pool[cls] = files[taken:]

                cls_target_dir = os.path.join(split_dir, cls)
                os.makedirs(cls_target_dir, exist_ok=True)

                for img_path in selected:
                    shutil.copy(img_path, os.path.join(cls_target_dir, os.path.basename(img_path)))

                need_count -= taken                   