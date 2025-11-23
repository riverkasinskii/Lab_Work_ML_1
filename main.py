import config
from loaders.image_loader import ImageLoader
from preprocess.class_balance import ClassBalanceChecker
from visual.plot_samples import SamplePlotter
from preprocess.splitter import DatasetSplitter
from preprocess.duplicates import DuplicateChecker
from preprocess.duplicates import DuplicateCleaner
from preprocess.corrupt_cleaner import CorruptImageCleaner
from preprocess.utils import DatasetUtils
from preprocess.fill_splits import DatasetFiller
from models.logistic_regression_model import LogisticRegressionExperiment

def main():   

    loader = ImageLoader(max_images=5)

    big_imgs = loader.load_from_folder(config.DATASET_LARGE)
    small_imgs = loader.load_from_folder(config.DATASET_SMALL)

    SamplePlotter().show_images(big_imgs, "Big dataset samples")
    SamplePlotter().show_images(small_imgs, "Small dataset samples")

    checker = ClassBalanceChecker()        
    df_large, sum_large = checker.analyze_balance(
        dataset_dir=config.DATASET_LARGE,
        dataset_name="notMNIST_large"
    )

    df_small, sum_small = checker.analyze_balance(
        dataset_dir=config.DATASET_SMALL,
        dataset_name="notMNIST_small"
    )

    splitter = DatasetSplitter()

    splitter.split_and_copy_images(
        source_dir=config.DATASET_LARGE,
        target_dir=config.BASE_DIR + "/data/split_large",
        images_per_class={
            "train": 200,
            "val": 10,
            "test": 20
        }
    )

    duplicateChecker = DuplicateChecker()

    duplicateChecker.analyze_splits(
        train_dir=config.TRAIN_DIR,
        val_dir=config.VAL_DIR,
        test_dir=config.TEST_DIR
    )

    cleaner = DuplicateCleaner()
    cleaner.clean_all_splits()

    cleaner = CorruptImageCleaner()
       
    cleaner.clean_dataset(config.DATASET_LARGE)
    cleaner.clean_dataset(config.DATASET_SMALL)
       
    cleaner.clean_dataset(config.TRAIN_DIR)
    cleaner.clean_dataset(config.VAL_DIR)
    cleaner.clean_dataset(config.TEST_DIR)

    utils = DatasetUtils()

    print(utils.count_images(config.DATASET_LARGE))
    print(utils.count_per_class("train"))
    print(utils.collect_hashes(config.TRAIN_DIR))

    filler = DatasetFiller()

    filler.fill_splits(
        source_dir=config.DATASET_LARGE,
        target_base=os.path.join(config.BASE_DIR, "data"),
        target_total={"train": 200000, "val": 10000, "test": 19000},
        target_per_class={"train": 300, "val": 15, "test": 25}
    )

    exp = LogisticRegressionExperiment()
    exp.run()

if __name__ == "__main__":
    main()
