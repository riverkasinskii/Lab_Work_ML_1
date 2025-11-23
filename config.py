import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


DATASET_LARGE = os.path.join(BASE_DIR, "data", "notMNIST_large")
DATASET_SMALL = os.path.join(BASE_DIR, "data", "notMNIST_small")


TRAIN_DIR = os.path.join(BASE_DIR, "data", "train")
VAL_DIR   = os.path.join(BASE_DIR, "data", "val")
TEST_DIR  = os.path.join(BASE_DIR, "data", "test")