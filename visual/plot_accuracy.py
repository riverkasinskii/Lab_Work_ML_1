import matplotlib.pyplot as plt

class AccuracyPlotter:
    def plot_curve(self, sizes, accuracies):
        plt.plot(sizes, accuracies, marker='o')
        plt.xlabel('Training size')
        plt.ylabel('Accuracy')
        plt.title('Accuracy vs Training Size')
        plt.grid(True)
        plt.show()
