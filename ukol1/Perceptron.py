import numpy as np

class Perceptron:

    def __init__(self, learning_rate=0.01, max_epochs=1000):
        self.lr = learning_rate
        self.max_epochs = max_epochs
        self.weights = None

    def _add_bias(self, X):
        return np.column_stack([X, np.ones(len(X))])

    def fit(self, X, y):
        X_b = self._add_bias(X)
        self.weights = np.zeros(X_b.shape[1]) #[0.0, 0.0, 0.0]

        for epoch in range(self.max_epochs):
            errors = 0
            for xi, yi in zip(X_b, y):
                prediction = np.sign(xi @ self.weights)
                if prediction == 0:
                    prediction = 1                     # hraničný prípad
                if prediction != yi:
                    self.weights += self.lr * yi * xi
                    errors += 1

            w0, w1, b = self.weights
            print(f"Epocha {epoch + 1:3d} | w0={w0:+.4f}  w1={w1:+.4f}  bias={b:+.4f} | chyby={errors}")

            if errors == 0:
                print(f"\nKonvergencia po {epoch + 1} epochách.")
                break
        else:
            print(f"Nedosiahla sa plná konvergencia po {self.max_epochs} epochách.")

        return self

    def predict(self, X):
        X_b = self._add_bias(X)
        raw = np.sign(X_b @ self.weights)
        raw[raw == 0] = 1
        return raw.astype(int)