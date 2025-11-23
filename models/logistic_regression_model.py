import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import torch
from torchvision import datasets, transforms

import config


class LogisticRegressionExperiment:
    
    def __init__(self):
        self.IMG_SIZE = 28
        self.SIZES = [50, 100, 1000, 50000]

        self.transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=1),
            transforms.Resize((self.IMG_SIZE, self.IMG_SIZE)),
            transforms.ToTensor()
        ])
           
    def load_data(self):
        
        train_ds = datasets.ImageFolder(config.TRAIN_DIR, transform=self.transform)
        test_ds  = datasets.ImageFolder(config.TEST_DIR, transform=self.transform)

        X_train = np.array([x.numpy().flatten() for x, _ in train_ds])
        y_train = np.array([y for _, y in train_ds])

        X_test = np.array([x.numpy().flatten() for x, _ in test_ds])
        y_test = np.array([y for _, y in test_ds])
               
        return X_train, y_train, X_test, y_test
       
    def run(self):
        X_train, y_train, X_test, y_test = self.load_data()

        accuracies = []
                
        for size in tqdm(self.SIZES, desc="Training on different subsets"):
                        
            size = min(size, len(X_train))
            idx = np.random.choice(len(X_train), size, replace=False)

            X_sub = X_train[idx]
            y_sub = y_train[idx]

            clf = LogisticRegression(
                max_iter=1000,
                solver="lbfgs",
                multi_class="multinomial",
                n_jobs=-1
            )

            clf.fit(X_sub, y_sub)

            y_pred = clf.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            accuracies.append(acc)

            print(f"  size={size:6d} → accuracy={acc:.4f}")

        self.plot_results(accuracies)
            
    def plot_results(self, accuracies):
        plt.figure(figsize=(8, 5))
        plt.plot(self.SIZES, accuracies, marker="o", linewidth=2, markersize=8)
        plt.xscale("log")
        plt.xlabel("Размер выборки (log scale)")
        plt.ylabel("Точность")
        plt.grid(True)
        plt.title("График зависимости точности от размера выборки")
        plt.tight_layout()
        plt.show()
