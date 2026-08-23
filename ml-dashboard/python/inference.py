import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(HERE, "model.json")


def load_model(path):
    with open(path, "r") as fh:
        return json.load(fh)


def standardize_sample(sample, mean, std):
    sample = np.asarray(sample, dtype=float)
    return (sample - np.asarray(mean)) / np.asarray(std)


def predict(model, sample):
    mean = model["scaler_mean"]
    std = model["scaler_std"]
    classes = model["classes"]
    X_train = np.asarray(model["training_data"], dtype=float)
    y_train = np.asarray(model["labels"], dtype=int)
    k = int(model["k"])

    q = standardize_sample(sample, mean, std)
    dists = np.sqrt(np.sum((X_train - q) ** 2, axis=1))
    idx = np.argsort(dists)[:k]

    votes = y_train[idx]
    counts = np.bincount(votes, minlength=len(classes))
    pred_idx = int(np.argmax(counts))

    neighbors = []
    for rank, i in enumerate(idx):
        neighbors.append(
            {
                "rank": rank + 1,
                "distance": float(dists[i]),
                "species": classes[y_train[i]],
            }
        )
    return classes[pred_idx], neighbors


def main():
    model = load_model(MODEL_PATH)
    if len(sys.argv) >= 5:
        sample = [float(x) for x in sys.argv[1:5]]
    else:
        sample = [5.8, 2.8, 5.1, 2.4]
        print("No input vector supplied; using demo sample {}.".format(sample))

    species, neighbors = predict(model, sample)
    print("Input vector (sepal_length, sepal_width, petal_length, petal_width):")
    print("  {}".format(sample))
    print("Predicted species: {}".format(species))
    print("k={} nearest neighbors:".format(model["k"]))
    for n in neighbors:
        print("  rank {}  dist={:.4f}  species={}".format(n["rank"], n["distance"], n["species"]))


if __name__ == "__main__":
    main()
