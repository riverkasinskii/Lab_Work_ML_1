import os
import hashlib
import shutil
import config
from typing import Dict, Set

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}

class DuplicateChecker:
    
    def compute_file_md5(self, path: str, block_size: int = 65536) -> str:
        md5 = hashlib.md5()

        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(block_size), b""):
                md5.update(chunk)

        return md5.hexdigest()

    
    def collect_hashes(self, folder: str) -> Dict[str, str]:
        hashes = {}

        for root, _, files in os.walk(folder):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in IMAGE_EXTENSIONS:
                    full_path = os.path.join(root, f)
                    file_hash = self.compute_file_md5(full_path)
                    hashes[file_hash] = full_path

        return hashes

    
    def intersect_hash_sets(
        self,
        map1: Dict[str, str],
        map2: Dict[str, str]
    ) -> Set[str]:
        
        return set(map1.keys()) & set(map2.keys())

    
    def analyze_splits(
        self,
        train_dir: str,
        val_dir: str,
        test_dir: str
    ):                
        hashes_train = self.collect_hashes(train_dir)
        hashes_val   = self.collect_hashes(val_dir)
        hashes_test  = self.collect_hashes(test_dir)
        
        inter_train_val = self.intersect_hash_sets(hashes_train, hashes_val)
        inter_train_test = self.intersect_hash_sets(hashes_train, hashes_test)
        inter_val_test = self.intersect_hash_sets(hashes_val, hashes_test)
                
        print(f"Всего изображений в train: {len(hashes_train)}")
        print(f"Всего изображений в val:   {len(hashes_val)}")
        print(f"Всего изображений in test:  {len(hashes_test)}\n")

        print(f"Пересечений Train–Val:  {len(inter_train_val)}")
        print(f"Пересечений Train–Test: {len(inter_train_test)}")
        print(f"Пересечений Val–Test:   {len(inter_val_test)}\n")
                
        if inter_train_val:
            print("Дубликаты между Train и Val:")
            for h in inter_train_val:
                print("   →", hashes_train[h])

        if inter_train_test:
            print("\nДубликаты между Train и Test:")
            for h in inter_train_test:
                print("   →", hashes_train[h])

        if inter_val_test:
            print("\nДубликаты между Val и Test:")
            for h in inter_val_test:
                print("   →", hashes_val[h])

        if not (inter_train_val or inter_train_test or inter_val_test):
            print("Дубликаты не обнаружены")
                   
        return {
            "train_val": inter_train_val,
            "train_test": inter_train_test,
            "val_test": inter_val_test
        }

class DuplicateCleaner:
    
    def compute_md5(self, path: str, block_size: int = 65536) -> str:
        md5 = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(block_size), b""):
                md5.update(chunk)
        return md5.hexdigest()
        
    def collect_hashes(self, folder: str) -> Dict[str, str]:
        hashes = {}

        for root, _, files in os.walk(folder):
            for name in files:
                ext = os.path.splitext(name)[1].lower()
                if ext not in IMAGE_EXTENSIONS:
                    continue

                path = os.path.join(root, name)
                h = self.compute_md5(path)
                                
                if h in hashes:
                    print(f"Дубликат внутри набора {folder}:\n"
                          f"   {hashes[h]}\n"
                          f"   {path}\n")

                hashes[h] = path

        return hashes
        
    def move_duplicates(
        self,
        source: Dict[str, str],
        reference: Dict[str, str],
        split_name: str,
        dup_dir: str
    ) -> int:

        os.makedirs(dup_dir, exist_ok=True)

        moved = 0

        for h, src_path in list(source.items()):
            if h in reference:
                dst_path = os.path.join(dup_dir, os.path.basename(src_path))
                print(f"Перенос дубликата ({split_name}): {src_path} → {dst_path}")
                shutil.move(src_path, dst_path)
                del source[h]
                moved += 1

        print(f"Перемещено дубликатов из {split_name}: {moved}\n")
        return moved

   
    def clean_all_splits(self):
        
        DUP_DIR = os.path.join(config.BASE_DIR, "duplicates")
        os.makedirs(DUP_DIR, exist_ok=True)
                
        train_hashes = self.collect_hashes(config.TRAIN_DIR)
        val_hashes   = self.collect_hashes(config.VAL_DIR)
        test_hashes  = self.collect_hashes(config.TEST_DIR)

        print(f"Train: {len(train_hashes)} файлов")
        print(f"Val:   {len(val_hashes)} файлов")
        print(f"Test:  {len(test_hashes)} файлов\n")
                
        moved_val = self.move_duplicates(val_hashes, train_hashes, "val", DUP_DIR)

        combined_ref = {**train_hashes, **val_hashes}
        moved_test = self.move_duplicates(test_hashes, combined_ref, "test", DUP_DIR)
                
        return moved_val + moved_test