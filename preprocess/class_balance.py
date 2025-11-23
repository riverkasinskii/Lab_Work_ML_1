import os
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt

IMG_EXTS = {".png", ".jpg", ".jpeg"}

class ClassBalanceChecker:
       
    def count_per_class(self, dataset_dir: str, exts=IMG_EXTS) -> Counter:
        counts = Counter()

        classes = sorted(
            d for d in os.listdir(dataset_dir)
            if os.path.isdir(os.path.join(dataset_dir, d))
        )

        for cls in classes:
            cls_dir = os.path.join(dataset_dir, cls)
            n = 0

            for root, _, files in os.walk(cls_dir):
                for f in files:
                    if os.path.splitext(f)[1].lower() in exts:
                        n += 1

            counts[cls] = n

        return counts
        
    def analyze_balance(
        self,
        dataset_dir: str,
        dataset_name: str = "dataset",
        tolerance: float = 0.10,
        show_plot: bool = True
    ):        
        counts = self.count_per_class(dataset_dir)
        if not counts:
            raise ValueError(f"В {dataset_dir} не найдено классов с изображениями.")

        df = (
            pd.DataFrame(
                {
                    "class": list(counts.keys()),
                    "count": list(counts.values())
                }
            )
            .sort_values("class")
            .reset_index(drop=True)
        )
                
        total = int(df["count"].sum())
        mean = df["count"].mean()
        std = df["count"].std(ddof=0)
        min_c = df["count"].min()
        max_c = df["count"].max()
               
        min_allowed = (1 - tolerance) * mean
        max_allowed = (1 + tolerance) * mean
                
        summary = {
            "dataset": dataset_name,
            "classes": len(df),
            "total_images": total,
            "mean_per_class": round(mean, 2),
            "std": round(std, 2),
            "min": int(min_c),
            "max": int(max_c),
            "imbalance_ratio(max/min)": round(max_c / max(1, min_c), 3),
            f"balanced_within_{int(tolerance * 100)}%":
                bool(df["count"].between(min_allowed, max_allowed).all())
        }
                
        print(summary)
               
        if show_plot:
            plt.figure(figsize=(12, 5))
            plt.bar(df["class"], df["count"], color="#4489EE", label="count")
                        
            plt.axhline(mean, color="gray", linestyle="--", label="mean")
                        
            plt.axhline(min_allowed, color="red", linestyle=":", label="tolerance bounds")
            plt.axhline(max_allowed, color="red", linestyle=":")

            plt.xlabel("Класс")
            plt.ylabel("Количество изображений")
            plt.title(f"{dataset_name}: распределение по классам")
            plt.legend(loc="upper right")
            plt.tight_layout()
            plt.show()

        return df, summary
