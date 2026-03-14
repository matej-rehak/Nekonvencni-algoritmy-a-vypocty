import numpy as np
import matplotlib.pyplot as plt
from numpy.ma.core import count
from Perceptron import Perceptron


def generate_points(n, x_range=(-10, 10), y_range=(-15, 25), seed=None):
    rng = np.random.default_rng(seed)
    x = rng.uniform(*x_range, n)
    y = rng.uniform(*y_range, n)
    return x, y


def label_points(x, y):
    diff = y - (3 * x + 2)
    labels = np.sign(diff)          # -1, 0, +1
    return labels.astype(int)



#Treningova faze---------------------------------------------------------------------------------------------------

x_train, y_train_coords = generate_points(n=100, seed=43)
labels_train = label_points(x_train, y_train_coords)

binary_train = np.where(labels_train >= 0, 1, -1)

X_train = np.column_stack([x_train, y_train_coords])

perceptron = Perceptron(learning_rate=0.01, max_epochs=1000)
perceptron.fit(X_train, binary_train)

print(f"Naučené váhy: w0={perceptron.weights[0]:.4f}, "
      f"w1={perceptron.weights[1]:.4f}, bias={perceptron.weights[2]:.4f}")

#Testovaci faze---------------------------------------------------------------------------------------------------

x_test, y_test_coords = generate_points(n=100, seed=37)
labels_test = label_points(x_test, y_test_coords)
binary_test = np.where(labels_test >= 0, 1, -1)

X_test = np.column_stack([x_test, y_test_coords])
predictions = perceptron.predict(X_test)

correct = np.sum(predictions == binary_test)
accuracy = correct / len(binary_test) * 100
print(f"Správne klasifikovaných: {correct} / {len(binary_test)}")
print(f"Úspešnosť (accuracy):    {accuracy:.1f} %")

#Vykresleni---------------------------------------------------------------------------------------------------

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Perceptrón – priamka  y = 3x + 2", fontsize=14, fontweight="bold")

x_line = np.linspace(-10, 10, 300)
y_line = 3 * x_line + 2

color_map = {1: "red", -1: "blue"}          # červená = nad, modrá = pod

for ax, (x_pts, y_pts, true_labels, pred_labels, title) in zip(
    axes,
    [
        (x_train, y_train_coords, labels_train, None,        "Tréningové body (skutočné labely)"),
        (x_test,  y_test_coords,  labels_test,  predictions, f"Testovacie body – accuracy {accuracy:.1f} %"),
    ],
):
    ax.plot(x_line, y_line, "k-", linewidth=2, label="y = 3x + 2")

    if pred_labels is None:
        for label, color, desc in [(1, "red", "nad priamkou"), (-1, "blue", "pod priamkou"), (0, "green", "na priamke")]:
            mask = true_labels == label
            if mask.any():
                ax.scatter(x_pts[mask], y_pts[mask], c=color, s=40, alpha=0.7, label=desc)
    else:
        correct_mask = pred_labels == np.where(true_labels >= 0, 1, -1)
        wrong_mask   = ~correct_mask

        for label, color, desc in [(1, "red", "predikcia: nad"), (-1, "blue", "predikcia: pod")]:
            mask = (pred_labels == label) & correct_mask
            if mask.any():
                ax.scatter(x_pts[mask], y_pts[mask], c=color, s=40, alpha=0.7, label=desc)

        if wrong_mask.any():
            ax.scatter(x_pts[wrong_mask], y_pts[wrong_mask],
                       c=[color_map[p] for p in pred_labels[wrong_mask]],
                       s=80, edgecolors="black", linewidths=1.5,
                       label=f"chybne klasifikované ({wrong_mask.sum()})", zorder=5)

    ax.set_title(title)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("perceptron_result.png", dpi=150, bbox_inches="tight")
plt.show()
print("\nGraf uložený ako 'perceptron_result.png'")