/* ============================================================
   ml-dashboard :: application controller
   MATLAB‑style dashboard for the Iris dataset.
   Uses the engine defined in data.js (window.Iris).
   Controls: k‑selector (3‑10) updates accuracy, confusion matrix,
   precision/recall and the MATLAB code snippet.
   ============================================================ */

const $ = (id) => document.getElementById(id);
const iris = window.Iris;

// ---------- DOM elements ----------
const kInput = $("k-input");
const runBtn = $("run-btn");
const accuracyEl = $("accuracy");
const confusionEl = $("confusion");
const precisionEl = $("precision");
const recallEl = $("recall");
const codeEl = $("matlab-code");
const kValue = $("k-value");

// ---------- render confusion matrix ----------
function renderCM() {
  const cm = iris.cm;
  let table = '<table style="border-collapse:collapse; font-size:12px;">';
  // header
  table += '<tr><th></th><th>pred setosa</th><th>pred versicolor</th><th>pred virginica</th></tr>';
  for (let i = 0; i < 3; i++) {
    table += '<tr>';
    table += '<th>act ' + iris.classNames[i] + '</th>';
    for (let j = 0; j < 3; j++) {
      table += '<td style="border:1px solid #334155; padding:3px; ' + (i===j ? 'background:#0f172a;' : '') + '">' + cm[i][j] + '</td>';
    }
    table += '</tr>';
  }
  table += '</table>';
  confusionEl.innerHTML = table;
}

// ---------- render precision & recall ----------
function renderPR() {
  const p = iris.precision.map((v,i) => `<li>${iris.classNames[i]}: ${v}</li>`).join('');
  const r = iris.recall.map((v,i) => `<li>${iris.classNames[i]}: ${v}</li>`).join('');
  precisionEl.innerHTML = `<p><strong>Precision</strong></p><ul>${p}</ul>`;
  recallEl.innerHTML = `<p><strong>Recall</strong></p><ul>${r}</ul>`;
}

// ---------- render MATLAB code snippet ----------
function renderCode() {
  // a minimal MATLAB script that reproduces the k‑NN on Iris
  const code = [
    "% Load CSV",
    "data = readtable('iris.csv');",
    "% Prepare X and y",
    "X = [data.sepal_length, data.sepal_width, data.petal_length, data.petal_width];",
    "species = categorical(data.species);",
    "% k‑NN classify (built‑in)",
    "labels = knnclassify(X, X, species, 'k', 3);",
    "% Display accuracy",
    "acc = sum(strcmp(labels, species))/numel(species)*100;",
    "fprintf('Accuracy: %%%%%.1f%%\\n', acc)"
  ].join('\n');
  codeEl.value = code;
}

// ---------- update display for a given k ----------
function updateDisplay(k) {
  // recompute predictions
  const pred = iris.knnPredict(iris.testX, iris.trainX, iris.trainY, k);
  const correct = pred.filter((p,i) => p === iris.testY[i]).length;
  const acc = (correct / iris.testSize * 100).toFixed(1);

  // update DOM
  $("k-value").textContent = k;
  accuracyEl.textContent = acc + "%";
  renderCM();
  renderPR();
  renderCode();
}

// ---------- event handlers ----------
$("k-input").addEventListener("input", (e) => {
  const k = Math.max(3, Math.min(10, Number(e.target.value)));
  $("k-input").value = k;
  kValue.textContent = k;
  updateDisplay(k);
});

runBtn.addEventListener("click", () => {
  const k = Math.max(3, Math.min(10, Number($("k-input").value)));
  $("k-input").value = k;
  kValue.textContent = k;
  updateDisplay(k);
});

// ---------- initial render (k=3) ----------
kValue.textContent = 3;
updateDisplay(3);

// ---------- misc ----------
$("run-btn").textContent = "Re‑run";