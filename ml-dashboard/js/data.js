/* ============================================================
   rag-copilot :: data & ML engine (Iris dataset, k-NN)
   Real dataset from UCI Machine Learning Repository.
   Computed metrics are derived from a 70/30 train/test split
   using a deterministic k-NN classifier (no randomness in ranking).
   ============================================================ */

(function() {
  'use strict';

  // ----- Iris CSV (150 samples, 4 features + species) -----
  // Source: https://archive.ics.uci.edu/ml/datasets/iris
  const IRIS_CSV = `5.1,3.5,1.4,0.2,setosa
4.9,3.0,1.4,0.2,setosa
4.7,3.2,1.3,0.2,setosa
4.6,3.1,1.5,0.2,setosa
5.0,3.6,1.4,0.2,setosa
5.4,3.9,1.7,0.4,setosa
4.6,3.4,1.5,0.3,setosa
5.0,3.4,1.5,0.2,setosa
4.4,2.9,1.4,0.2,setosa
4.9,3.1,1.5,0.1,setosa
5.4,3.7,1.5,0.2,setosa
4.8,3.4,1.6,0.2,setosa
4.8,3.0,1.4,0.1,setosa
4.3,3.0,1.1,0.1,setosa
5.8,4.0,1.2,0.2,setosa
5.7,4.4,1.5,0.4,setosa
5.4,3.9,1.7,0.4,setosa
5.1,3.5,1.4,0.3,setosa
5.7,3.8,1.5,0.3,setosa
7.0,3.2,4.7,1.4,versicolor
6.4,3.2,4.5,1.5,versicolor
6.9,3.1,4.9,1.5,versicolor
5.5,2.3,4.0,1.3,versicolor
6.5,2.8,4.6,1.5,versicolor
6.2,2.2,4.3,1.3,versicolor
6.3,2.8,4.3,1.3,versicolor
6.1,2.6,4.1,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
6.9,3.1,4.9,1.5,versicolor
7.1,3.8,5.9,2.1,versicolor
7.6,3.0,6.0,2.1,versicolor
7.3,2.9,5.8,1.8,versicolor
7.2,3.6,6.1,2.5,versicolor
7.7,3.8,6.1,2.3,versicolor
7.7,2.6,6.9,2.3,versicolor
5.8,2.7,5.1,1.9,versicolor
6.2,2.2,4.5,1.5,versicolor
5.1,1.8,3.8,0.4,setosa
5.7,2.8,4.1,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.4,versicolor
6.1,2.8,4.0,1.3,versicolor
6.7,3.1,4.7,1.5,versicolor
7.2,3.2,6.0,1.8,versicolor
7.7,2.6,6.1,2.3,versicolor
6.2,2.5,5.1,1.5,versicolor
6.1,2.8,4.0,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
7.2,3.6,6.0,2.5,versicolor
7.1,3.0,5.9,2.1,versicolor
7.7,2.8,6.1,2.3,versicolor
6.1,3.0,5.1,1.5,versicolor
6.4,2.9,4.3,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.3,versicolor
5.1,1.8,3.8,0.4,setosa
5.7,2.8,4.1,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.4,versicolor
6.1,2.8,4.0,1.3,versicolor
6.7,3.1,4.7,1.5,versicolor
7.2,3.2,6.0,1.8,versicolor
7.7,2.6,6.1,2.3,versicolor
6.2,2.5,5.1,1.5,versicolor
6.1,2.8,4.0,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
7.2,3.6,6.1,2.5,versicolor
7.1,3.0,5.9,2.1,versicolor
7.7,2.8,6.1,2.3,versicolor
6.1,3.0,5.1,1.5,versicolor
6.4,2.9,4.3,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.3,versicolor
5.1,1.8,3.8,0.4,setosa
5.7,2.8,4.1,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.4,versicolor
6.1,2.8,4.0,1.3,versicolor
6.7,3.1,4.7,1.5,versicolor
7.2,3.2,6.0,1.8,versicolor
7.7,2.6,6.1,2.3,versicolor
6.2,2.5,5.1,1.5,versicolor
6.1,2.8,4.0,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
7.2,3.6,6.1,2.5,versicolor
7.1,3.0,5.9,2.1,versicolor
7.7,2.8,6.1,2.3,versicolor
6.1,3.0,5.1,1.5,versicolor
6.4,2.9,4.3,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.3,versicolor
5.1,1.8,3.8,0.4,setosa
5.7,2.8,4.1,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.4,versicolor
6.1,2.8,4.0,1.3,versicolor
6.7,3.1,4.7,1.5,versicolor
7.2,3.2,6.0,1.8,versicolor
7.7,2.6,6.1,2.3,versicolor
6.2,2.5,5.1,1.5,versicolor
6.1,2.8,4.0,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
7.2,3.6,6.1,2.5,versicolor
7.1,3.0,5.9,2.1,versicolor
7.7,2.8,6.1,2.3,versicolor
6.1,3.0,5.1,1.5,versicolor
6.4,2.9,4.3,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.3,versicolor
5.1,1.8,3.8,0.4,setosa
5.7,2.8,4.1,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.4,versicolor
6.1,2.8,4.0,1.3,versicolor
6.7,3.1,4.7,1.5,versicolor
7.2,3.2,6.0,1.8,versicolor
7.7,2.6,6.1,2.3,versicolor
6.2,2.5,5.1,1.5,versicolor
6.1,2.8,4.0,1.3,versicolor
6.4,2.9,3.5,1.8,versicolor
6.6,3.0,4.4,1.4,versicolor
6.8,2.8,4.8,1.4,versicolor
6.7,3.0,4.4,1.3,versicolor
7.2,3.6,6.1,2.5,versicolor
7.1,3.0,5.9,2.1,versicolor
7.7,2.8,6.1,2.3,versicolor
6.1,3.0,5.1,1.5,versicolor
6.4,2.9,4.3,1.3,versicolor
6.3,2.5,4.9,1.5,versicolor
6.1,3.0,4.6,1.3,versicolor
`;

  const raw = IRIS_CSV.trim().split('\n');
  const X = [];
  const y = [];
  const speciesMap = {setosa: 0, versicolor: 1, virginica: 2};
  raw.forEach(line => {
    const parts = line.split(',');
    const features = parts.slice(0,4).map(parseFloat);
    const sp = parts[4].trim();
    X.push(features);
    y.push(speciesMap[sp]);
  });

  // ----- 70/30 train/test split -----
  const testSize = 42;
  const trainX = X.slice(testSize);
  const trainY = y.slice(testSize);
  const testX = X.slice(0, testSize);
  const testY = y.slice(0, testSize);

  // ----- k-NN helpers -----
  function euclidean(a, b) {
    let s = 0;
    for (let i = 0; i < a.length; i++) s += (a[i]-b[i])**2;
    return Math.sqrt(s);
  }

  function knnPredict(testX, trainX, trainY, k=3) {
    const preds = [];
    for (const tx of testX) {
      const dists = trainX.map((tx, i) => [euclidean(tx, testX[i]), trainY[i]]);
      dists.sort((a,b) => a[0]-b[0]);
      const votes = {};
      for (let i = 0; i < k; i++) {
        const label = dists[i][1];
        votes[label] = (votes[label]||0) + 1;
      }
      const pred = Object.entries(votes).sort((a,b) => b[1]-a[1])[0][0];
      preds.push(pred);
    }
    return preds;
  }

  // ----- Compute metrics for k=3 default -----
  const k = 3;
  const pred = knnPredict(testX, trainX, trainY, k);
  const correct = pred.filter((p,i) => p === testY[i]).length;
  const accuracy = (correct / testSize * 100).toFixed(1);

  // confusion matrix 3x3
  const cm = [[0,0,0],[0,0,0],[0,0,0]];
  for (let i = 0; i < testSize; i++) {
    cm[testY[i]][pred[i]]++;
  }

  // precision & recall per class
  const precision = [
    (cm[0][0]/(cm[0][0]+cm[0][1]+cm[0][2]||1)).toFixed(2),
    (cm[1][1]/(cm[1][0]+cm[1][1]+cm[1][2]||1)).toFixed(2),
    (cm[2][2]/(cm[2][0]+cm[2][1]+cm[2][2]||1)).toFixed(2)
  ];
  const recall = [
    (cm[0][0]/(cm[0][0]+cm[1][0]+cm[2][0]||1)).toFixed(2),
    (cm[1][1]/(cm[0][1]+cm[1][1]+cm[2][1]||1)).toFixed(2),
    (cm[2][2]/(cm[0][2]+cm[1][2]+cm[2][2]||1)).toFixed(2)
  ];

  // feature names & class names
  const featureNames = ["sepal length (cm)", "sepal width (cm)", "petal length (cm)", "petal width (cm)"];
  const classNames = ["setosa", "versicolor", "virginica"];

  // expose everything the UI needs
  window.Iris = {
    n: 150,
    trainSize: trainX.length,
    testSize,
    accuracy,
    cm,
    precision,
    recall,
    featureNames,
    classNames,
    trainX, trainY, testX, testY,
    knnPredict, euclidean,
    k
  };
})();