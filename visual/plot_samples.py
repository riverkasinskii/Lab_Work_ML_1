import matplotlib.pyplot as plt

class SamplePlotter:
    def show_images(self, images, title):
        plt.figure(figsize=(12, 2))
        plt.suptitle(title)
        for i, (img, path) in enumerate(images):
            plt.subplot(1, len(images), i+1)
            plt.imshow(img)
            plt.axis('off')
        plt.show()
