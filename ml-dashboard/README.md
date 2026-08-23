# ml-dashboard

Industrial ML dashboard demonstrator built around a k-Nearest-Neighbors (kNN)
classifier trained on the Iris dataset (150 samples, 4 morphological features,
3 species). The front end visualizes the model and results; the backend assets
in this repository provide a fully reproducible training and inference pipeline
across Python, MATLAB, and C++.

This project is intended as a compact, language-diverse reference implementation
for predictive-maintenance-style classification work: a memory-based model is
trained on labelled measurements and then exported so that it can be served to
low-latency consumers (for example, an edge controller running the C++ inference
module).

## Repository layout

```
ml-dashboard/
  index.html              # Front-end dashboard (unchanged)
  css/  js/  screens/     # Front-end assets (unchanged)
  python/
    iris.csv              # Full 150-row Iris dataset
    train_knn.py          # Trains kNN (k=3) and exports model.json
    inference.py          # Loads model.json and classifies a sample
    requirements.txt      # numpy, scikit-learn
    model.json            # Generated artifact (created by train_knn.py)
  notebooks/
    iris_knn.ipynb        # Jupyter walkthrough: load -> train -> evaluate -> export
  matlab/
    knn_train.m           # From-scratch kNN on Iris (no toolboxes required)
    confusion.m           # Confusion matrix print/plot helper
  cpp/
    infer.cpp             # Standard-library kNN inference reading model.json
  README.md
  LICENSE
```

## Python

Install dependencies and train the model:

```bash
cd python
pip install -r requirements.txt
python train_knn.py
```

`train_knn.py` performs a 70/30 stratified split, standardizes features using
training statistics only, trains a kNN classifier with k=3, prints accuracy,
the confusion matrix, and per-class precision/recall, then writes
`python/model.json`.

Classify a new sample (four feature values in the CSV order):

```bash
python inference.py 5.8 2.8 5.1 2.4
```

`inference.py` standardizes the input, finds the k nearest stored training
points, performs a majority vote, and prints the predicted species together with
the distance of each neighbor.

The same workflow is available as a notebook in `notebooks/iris_knn.ipynb`.

## MATLAB

`matlab/knn_train.m` re-implements kNN from scratch (no Statistics Toolbox
required). From MATLAB:

```matlab
cd matlab
knn_train
```

It loads `python/iris.csv`, runs the same 70/30 split and standardization,
reports accuracy and per-class metrics, and renders the confusion matrix via
`confusion.m`.

## C++

`cpp/infer.cpp` is a standard-library-only inference program that reads the
exported `model.json` and classifies a command-line sample. To build and run:

```bash
cd cpp
g++ -std=c++17 -O2 infer.cpp -o infer
./infer 5.8 2.8 5.1 2.4
```

The program includes a minimal JSON reader sufficient for the exported model
schema, so no third-party libraries are needed.

## Notes

- The Iris dataset is bundled (`python/iris.csv`) so the pipeline runs offline.
- Exported `model.json` contains the standardized training set, labels, the
  scaler statistics, and the value of k. It is a generated artifact and can be
  regenerated at any time by re-running `train_knn.py`.
- All code is licensed under the MIT License.
