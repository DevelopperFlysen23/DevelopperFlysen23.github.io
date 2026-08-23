import csv
import json
import os
from collections import Counter

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "iris.csv")
MODEL_PATH = os.path.join(HERE, "model.json")
K = 3


def load_dataset(path):
    """Load the Iris dataset from a CSV file into feature matrix X and labels y."""
    rows = []
    targets = []
    with open(path, "r", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            features = [
                float(row["sepal_length"]),
                float(row["sepal_width"]),
                float(row["petal_length"]),
                float(row["petal_width"]),
            ]
            rows.append(features)
            targets.append(row["species"])
    return np.array(rows, dtype=float), np.array(targets)


def standardize(X, mean=None, std=None):
    """Zero-mean unit-variance scaling, fitted on the training partition only."""
    if mean is None or std is None:
        mean = X.mean(axis=0)
        std = X.std(axis=0)
        std[std == 0] = 1.0
    return (X - mean) / std, mean, std


def euclidean(a, b):
    return np.sqrt(np.sum((a - b) ** 2, axis=-1))


def knn_predict(X_train, y_train, X_query, k):
    """Memory-based kNN: majority vote over the k nearest training points."""
    preds = []
    for q in X_query:
        dists = euclidean(X_train, q)
        idx = np.argsort(dists)[:k]
        neighbor_labels = y_train[idx]
        preds.append(Counter(neighbor_labels).most_common(1)[0][0])
    return np.array(preds), idx if "idx" in dir() else None


def main():
    X, y = load_dataset(CSV_PATH)
    classes = sorted(set(y.tolist()))
    y_idx = np.array([classes.index(c) for c in y])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_idx, test_size=0.30, random_state=42, stratify=y_idx
    )

    X_train_s, mean, std = standardize(X_train)
    X_test_s = standardize(X_test, mean, std)[0]

    y_pred = knn_predict(X_train_s, y_train, X_test_s, K)[0]
    y_pred_labels = np.array([classes[i] for i in y_pred])

    acc = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred, labels=range(len(classes)))
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_test, y_pred, labels=range(len(classes)), zero_division=0
    )

    print("k-Nearest-Neighbors classifier (k={})".format(K))
    print("Training samples: {}".format(len(X_train)))
    print("Test samples: {}".format(len(X_test)))
    print("Overall accuracy: {:.4f}".format(acc))
    print("\nConfusion matrix (rows=true, cols=predicted):")
    print("             " + " ".join("{:>9}".format(c) for c in classes))
    for i, row in enumerate(cm):
        print("{:>12}".format(classes[i]) + " ".join("{:>9}".format(v) for v in row))
    print("\nPer-class metrics:")
    for i, c in enumerate(classes):
        print(
            "  {:<12} precision={:.3f} recall={:.3f} f1={:.3f}".format(
                c, prec[i], rec[i], f1[i]
            )
        )

    model = {
        "k": K,
        "features": ["sepal_length", "sepal_width", "petal_length", "petal_width"],
        "classes": classes,
        "scaler_mean": mean.tolist(),
        "scaler_std": std.tolist(),
        "training_data": X_train_s.tolist(),
        "labels": y_train.tolist(),
    }
    with open(MODEL_PATH, "w") as fh:
        json.dump(model, fh, indent=2)
    print("\nExported model weights to {}".format(MODEL_PATH))


if __name__ == "__main__":
    main()
