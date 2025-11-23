import os
from typing import List
from PIL import Image, UnidentifiedImageError

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


class CorruptImageCleaner:
    
    def find_corrupt_images(self, root: str) -> List[str]:
        
        bad_files = []

        for folder, _, files in os.walk(root):
            for filename in files:
                if not filename.lower().endswith(tuple(IMAGE_EXTENSIONS)):
                    continue

                path = os.path.join(folder, filename)

                try:
                    with Image.open(path) as img:
                        img.verify()
                except (UnidentifiedImageError, OSError):
                    bad_files.append(path)

        return bad_files
       
    def remove_files(self, file_list: List[str]) -> None:
        
        for path in file_list:
            try:
                os.remove(path)
                print(f"Удалено: {path}")
            except OSError as e:
                print(f"Не удалось удалить {path}: {e}")

   
    def clean_dataset(self, folder: str) -> int:
                
        print(f"Каталог: {folder}\n")

        bad_files = self.find_corrupt_images(folder)
        print(f"Найдено повреждённых файлов: {len(bad_files)}")

        if bad_files:
            self.remove_files(bad_files)
            print("\nОчистка завершена")        
                    
        return len(bad_files)

