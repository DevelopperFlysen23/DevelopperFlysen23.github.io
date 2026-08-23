% knn_train.m
% k-Nearest-Neighbors classifier implemented from scratch on the Iris dataset.
% No toolboxes required. Trains on a 70/30 stratified split and reports
% accuracy and a confusion matrix. Mirrors python/train_knn.py.

clear; clc;

% ---- Load data ---------------------------------------------------------
tbl = readtable('python/iris.csv');
X = table2array(tbl(:, {'sepal_length','sepal_width','petal_length','petal_width'}));
species = tbl.species;
classes = unique(species);
nClasses = numel(classes);
y = zeros(height(tbl), 1);
for c = 1:nClasses
    y(strcmp(species, classes{c})) = c;
end

[nSamples, nFeatures] = size(X);
K = 3;

% ---- Deterministic stratified split (70% train / 30% test) -------------
rng(42);
trainMask = false(nSamples, 1);
for c = 1:nClasses
    idx = find(y == c);
    nTrain = round(0.70 * numel(idx));
    perm = idx(randperm(numel(idx)));
    trainMask(perm(1:nTrain)) = true;
end
Xtr = X(trainMask, :);
ytr = y(trainMask, :);
Xte = X(~trainMask, :);
yte = y(~trainMask, :);

% ---- Standardize using training statistics only ------------------------
mu = mean(Xtr, 1);
sg = std(Xtr, 0, 1);
sg(sg == 0) = 1;
Xtr_s = (Xtr - mu) ./ sg;
Xte_s = (Xte - mu) ./ sg;

% ---- kNN prediction ----------------------------------------------------
nTest = size(Xte_s, 1);
yhat = zeros(nTest, 1);
for i = 1:nTest
    d = sqrt(sum((Xtr_s - Xte_s(i, :)).^2, 2));
    [~, ord] = sort(d);
    neighbors = ytr(ord(1:K));
    yhat(i) = mode(neighbors);
end

% ---- Evaluation --------------------------------------------------------
correct = sum(yhat == yte);
acc = correct / nTest;

cm = zeros(nClasses, nClasses);
for i = 1:nTest
    cm(yte(i), yhat(i)) = cm(yte(i), yhat(i)) + 1;
end

fprintf('kNN classifier (k=%d)\n', K);
fprintf('Training samples: %d\n', size(Xtr,1));
fprintf('Test samples:     %d\n', nTest);
fprintf('Accuracy: %.4f\n\n', acc);
fprintf('Confusion matrix (rows=true, cols=predicted):\n');
fprintf('        ');
for c = 1:nClasses, fprintf('%10s', char(classes{c})); end
fprintf('\n');
for c = 1:nClasses
    fprintf('%8s', char(classes{c}));
    for j = 1:nClasses, fprintf('%10d', cm(c,j)); end
    fprintf('\n');
end

% Per-class precision / recall
fprintf('\nPer-class metrics:\n');
for c = 1:nClasses
    tp = cm(c, c);
    fp = sum(cm(:, c)) - tp;
    fn = sum(cm(c, :)) - tp;
    prec = tp / (tp + fp + eps);
    rec = tp / (tp + fn + eps);
    fprintf('  %-10s precision=%.3f recall=%.3f\n', char(classes{c}), prec, rec);
end

% Visualize the confusion matrix
confusion(cm, classes, 'kNN Confusion Matrix (Iris)');
