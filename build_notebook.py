"""Build 03_Bagging_RandomForest_ExtraTrees.ipynb from the same code as the .py demo."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}

def md(text): nb.cells.append(nbf.v4.new_markdown_cell(text))
def code(text): nb.cells.append(nbf.v4.new_code_cell(text.strip("\n")))

md("""# Topic 3 — Ensemble Techniques: Bagging (Random Forests & Extra Trees)

**Machine Learning Group Project — M1 Artificial Intelligence, University Djilali Bounaama (Khemis Miliana), 2026–2027**

> *"The wisdom of the crowd" — many weak, unstable trees, trained on different bootstrap samples,
> vote together. Averaging removes their random errors (variance) while keeping the signal.*

### What this notebook shows (the exact Topic 3 brief)
1. **Core concepts** — bootstrap sampling, variance reduction, Out-of-Bag (OOB) error, and how
   Random Forests *decorrelate* trees by sampling a random subset of features at each split.
2. **Practical demo** — a single unstable Decision Tree vs Bagging / Random Forest / Extra Trees
   on noisy data: smoother decision boundaries, measured variance reduction, OOB curves,
   and the same comparison on three real datasets (Wine, Breast Cancer, Digits).
3. **Real-world & research applications** — remote sensing / satellite imagery and bioinformatics.

Runs on **Google Colab** or locally: `python bagging_random_forest_demo.py` (same code, no notebook needed).""")

md("## 0. Setup — everything in one place, seeded for reproducibility")
code("""
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from sklearn.datasets import make_moons, make_classification, load_wine, load_breast_cancer, load_digits
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.ensemble import BaggingClassifier, RandomForestClassifier, ExtraTreesClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.inspection import DecisionBoundaryDisplay

SEED = 42
rng = np.random.default_rng(SEED)
print("sklearn demo ready. Reproducibility: every random choice below uses seed", SEED)
""")

md("""## 1. Core concept — bootstrap sampling: each tree sees a *different* dataset (with repeats)

Bagging (**B**ootstrap **AGG**regat**ING**) draws `n` samples **with replacement** from the `n`
training rows. A famous consequence: each bootstrap sample contains only about
$1-(1-1/n)^n \\to 1-e^{-1} \\approx 63.2\\%$ unique rows — so about **36.8% of rows are left out**
of each tree. Those left-out rows are its **out-of-bag (OOB)** rows: a free validation set the
tree never trained on. We will use them in §5.""")

code("""
n = 1000
data = rng.integers(0, n, size=(5, n))
uniq = [len(np.unique(r)) / n for r in data]
print(f"unique per sample: {[f'{u:.3f}' for u in uniq]}")
print(f"mean unique = {np.mean(uniq):.3f}   mean OOB = {1-np.mean(uniq):.3f}   theory 1-e^-1 = {1-np.exp(-1):.3f}")

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
for ax, row, u in zip(axes, data, uniq):
    ax.bar(np.arange(60), np.bincount(row, minlength=n)[:60], color="#4C78A8")
    ax.set_title(f"bootstrap sample\\n{u:.1%} unique"); ax.set_xlabel("row index (first 60)"); ax.set_ylabel("times drawn")
fig.suptitle("Bootstrap sampling with replacement (n = 1,000)")
fig.tight_layout(rect=[0, 0, 1, 0.90])  # reserve room so the suptitle never overlaps subplot titles
plt.show()
""")

md("""## 2. Why one tree is unstable — and why averaging trees fixes it

A deep decision tree is a **high-variance** model: change a few training rows (or flip a few
noisy labels) and the whole tree structure — hence its jagged decision boundary — can change.
Averaging many such trees trained on *independent* bootstrap samples cancels their *random*
errors while the shared signal survives. That is variance reduction, and it only hurts bias
very slightly.

**Headline demo:** noisy moons (30% overlap + 5% flipped labels). Compare one tree against
Bagging, Random Forest, and Extra Trees, and look at the boundaries.""")
code("""
X, y = make_moons(n_samples=2000, noise=0.30, random_state=SEED)
flip = rng.random(len(y)) < 0.05; y = y.copy(); y[flip] = 1 - y[flip]   # extra label noise
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.30, random_state=SEED, stratify=y)

models = {
 "Decision Tree (single)":      DecisionTreeClassifier(random_state=SEED),
 "Bagging (tree ensemble)":     BaggingClassifier(DecisionTreeClassifier(random_state=SEED), n_estimators=300, random_state=SEED, n_jobs=-1),
 "Random Forest":               RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1),
 "Extra Trees":                 ExtraTreesClassifier(n_estimators=300, random_state=SEED, n_jobs=-1),
 "Random Forest (max_depth=6)": RandomForestClassifier(n_estimators=300, max_depth=6, random_state=SEED, n_jobs=-1),
}
rows, fitted = [], {}
for name, m in models.items():
    m.fit(X_tr, y_tr); fitted[name] = m
    p = m.predict(X_te)
    rows.append({"model": name, "accuracy": accuracy_score(y_te, p),
                 "balanced_acc": balanced_accuracy_score(y_te, p),
                 "f1_macro": f1_score(y_te, p, average="macro")})
pd.DataFrame(rows).set_index("model").round(4)
""")
code("""
cmap = ListedColormap(["#F6C6C6", "#C6D9F6"])
xx, yy = np.meshgrid(np.linspace(X_te[:,0].min()-0.2, X_te[:,0].max()+0.2, 300),
                     np.linspace(X_te[:,1].min()-0.2, X_te[:,1].max()+0.2, 300))
grid = np.c_[xx.ravel(), yy.ravel()]
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
for ax, name in zip(axes, ["Decision Tree (single)", "Random Forest", "Extra Trees"]):
    ax.contourf(xx, yy, fitted[name].predict(grid).reshape(xx.shape), alpha=0.55, cmap=cmap)
    ax.scatter(X_te[:,0], X_te[:,1], c=y_te, cmap=cmap, s=12, edgecolors="k", linewidths=0.3)
    ax.set_title(f"{name}\\ntest acc = {accuracy_score(y_te, fitted[name].predict(X_te)):.3f}")
fig.suptitle("Decision boundaries on noisy data — one tree vs ensembles"); plt.show()
""")
md("""**Read the figure:** the single tree carves the noisy points into hundreds of tiny rectangles
(it *memorises* noise). The ensembles produce one smooth boundary — the average of 300 jagged
boundaries. Accuracy rises only modestly here because the moons overlap; the real win is
*stability*, which the next experiment measures directly. (A depth-limited forest is smoother
still — see the table.)""")

md("""## 3. Variance reduction, measured (not just claimed)

Fix **one** test set. Train on **10 different** training sets. If a model is high-variance,
its prediction for the *same* test point swings wildly between runs. Plot the distribution of
"how much does P(y=1) vary across runs" for a single tree vs a forest.""")
code("""
X_te2, y_te2 = make_moons(n_samples=2000, noise=0.30, random_state=999)
rng2 = np.random.default_rng(7)
probs = {"Decision Tree": [], "Random Forest": []}; accs = {"Decision Tree": [], "Random Forest": []}
for rep in range(10):
    Xb, yb = make_moons(n_samples=500, noise=0.30, random_state=100 + rep)
    fl = rng2.random(len(yb)) < 0.05; yb = yb.copy(); yb[fl] = 1 - yb[fl]
    for name, m in [("Decision Tree", DecisionTreeClassifier(random_state=rep)),
                    ("Random Forest", RandomForestClassifier(n_estimators=200, random_state=rep, n_jobs=-1))]:
        m.fit(Xb, yb); probs[name].append(m.predict_proba(X_te2)[:, 1])
        accs[name].append(accuracy_score(y_te2, m.predict(X_te2)))
for name in probs:
    print(f"{name:16s} acc = {np.mean(accs[name]):.3f} +/- {np.std(accs[name]):.3f} | "
          f"mean prediction variance = {np.mean(np.var(np.vstack(probs[name]), axis=0)):.4f}")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, name, c in zip(axes, probs, ["#E45756", "#54A24B"]):
    ax.hist(np.var(np.vstack(probs[name]), axis=0), bins=40, color=c)
    ax.set_title(name); ax.set_xlabel("variance of P(y=1) across 10 training sets"); ax.set_ylabel("test points")
fig.suptitle("Same test points, different training sets: the forest's vote barely moves"); plt.show()
""")

md("""## 4. The Random Forest trick — decorrelate the trees with random feature subsets

Bagging alone still lets every tree pick the *same* dominant feature at the top split, so the
trees make correlated errors and averaging helps less. Random Forests add one twist (Breiman,
2001): **at each split, only a random subset of features (`max_features`, default `sqrt`) may
be considered.** Trees are forced to be different, their errors decorrelate, and averaging
works much better. Extra Trees go one step further: they also pick *random split thresholds*.

Sweep `max_features` on a 20-feature problem with only 5 informative features:""")
code("""
X, y = make_classification(n_samples=3000, n_features=20, n_informative=5, n_redundant=5,
                           flip_y=0.02, class_sep=1.0, random_state=SEED)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=SEED, stratify=y)
rows = []
for mf in [20, 10, 5, "sqrt", "log2", 2]:
    cands = [("Bagging (all features)", BaggingClassifier(DecisionTreeClassifier(random_state=SEED),
                 n_estimators=300, random_state=SEED, n_jobs=-1))] if mf == 20 else []
    cands += [("Random Forest", RandomForestClassifier(n_estimators=300, max_features=mf, random_state=SEED, n_jobs=-1)),
              ("Extra Trees", ExtraTreesClassifier(n_estimators=300, max_features=mf, random_state=SEED, n_jobs=-1))]
    for name, m in cands:
        m.fit(X_tr, y_tr); p = m.predict(X_te)
        rows.append({"ensemble": name, "max_features": str(mf), "accuracy": accuracy_score(y_te, p),
                     "f1_macro": f1_score(y_te, p, average="macro")})
pd.DataFrame(rows).round(4)
""")
md("""**Takeaway (honest reading of the numbers):** accuracy is *flat* across `max_features` —
decorrelation costs almost nothing here (0.889 at `sqrt` vs 0.890 with all 20 features), and
only extreme restriction (`max_features=2`) starts to hurt. That flatness is the point: you get
diverse, decorrelated trees almost for free, which is robustness insurance — on data with one
dominant feature (where plain Bagging trees all split on it first and err together) the gain
from decorrelation is much larger. This is the single most important idea in Random Forests.""")

md("""## 5. Out-of-Bag (OOB) error — validation for free

Each tree votes only on its own OOB rows (~36.8% of the data it never saw). Averaging those
votes gives an **OOB score**: an unbiased estimate of test error *without holding out any data*
and without a separate train/validation split. Watch it track the true test accuracy as
`n_estimators` grows — and converge (more trees never hurt a forest; they only stabilise it).""")
code("""
X, y = make_moons(n_samples=2000, noise=0.30, random_state=SEED)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=SEED, stratify=y)
rows = []
for n_est in [5, 10, 25, 50, 100, 200, 400]:
    rf = RandomForestClassifier(n_estimators=n_est, oob_score=True, random_state=SEED, n_jobs=-1).fit(X_tr, y_tr)
    # ExtraTrees defaults to bootstrap=False, so OOB requires bootstrap=True:
    et = ExtraTreesClassifier(n_estimators=n_est, oob_score=True, bootstrap=True, random_state=SEED, n_jobs=-1).fit(X_tr, y_tr)
    rows.append({"n_estimators": n_est, "RF OOB": round(rf.oob_score_, 4),
                 "RF test acc": round(accuracy_score(y_te, rf.predict(X_te)), 4),
                 "ET OOB": round(et.oob_score_, 4),
                 "ET test acc": round(accuracy_score(y_te, et.predict(X_te)), 4)})
oob = pd.DataFrame(rows); print(oob.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(oob.n_estimators, oob["RF OOB"], "o-", label="RF - OOB score")
ax.plot(oob.n_estimators, oob["RF test acc"], "s--", label="RF - test accuracy")
ax.plot(oob.n_estimators, oob["ET OOB"], "o-", label="ExtraTrees - OOB score")
ax.plot(oob.n_estimators, oob["ET test acc"], "s--", label="ExtraTrees - test accuracy")
ax.set_xscale("log"); ax.set_xlabel("n_estimators (log scale)"); ax.set_ylabel("accuracy"); ax.set_ylim(0.6, 1.0)
ax.set_title("OOB error tracks test accuracy — and converges as trees are added")
ax.legend(); ax.grid(alpha=0.3); plt.show()
""")

md("""## 6. Same story on real datasets (stratified 5-fold cross-validation)""")
code("""
datasets = {}
w = load_wine(); datasets["Wine (178 x 13)"] = (w.data, w.target)
b = load_breast_cancer(); datasets["Breast cancer (569 x 30)"] = (b.data, b.target)
d = load_digits(); datasets["Digits (1797 x 64)"] = (d.data, d.target)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
rows = []
for ds, (X, y) in datasets.items():
    for name, m in {
        "Decision Tree": DecisionTreeClassifier(random_state=SEED),
        "Bagging": BaggingClassifier(DecisionTreeClassifier(random_state=SEED), n_estimators=300, random_state=SEED, n_jobs=-1),
        "Random Forest": RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1),
        "Extra Trees": ExtraTreesClassifier(n_estimators=300, random_state=SEED, n_jobs=-1),
    }.items():
        r = cross_validate(m, X, y, cv=cv, scoring="accuracy", n_jobs=-1)
        rows.append({"dataset": ds, "model": name, "CV accuracy mean": round(r['test_score'].mean(), 4),
                     "CV accuracy std": round(r['test_score'].std(), 4)})
res = pd.DataFrame(rows); print(res.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 4.5))
res.pivot(index="dataset", columns="model", values="CV accuracy mean").plot(
    kind="bar", yerr=res.pivot(index="dataset", columns="model", values="CV accuracy std"),
    ax=ax, capsize=4, error_kw={"elinewidth": 1})
ax.set_ylabel("5-fold CV accuracy"); ax.set_ylim(0.85, 1.02)
ax.set_title("Single tree vs bagged ensembles on real data"); ax.legend(ncol=4, fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=9); plt.show()
""")

md("""## 7. Bonus — feature importances (why practitioners reach for Random Forests first)

A forest reports *which features matter* (mean decrease in impurity across all trees), for free.
On Wine it ranks the chemical measurements that separate the cultivars:""")
code("""
w = load_wine(); X, y, names = w.data, w.target, w.feature_names
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=SEED, stratify=y)
rf = RandomForestClassifier(n_estimators=500, random_state=SEED, n_jobs=-1).fit(X_tr, y_tr)
print(f"Wine test accuracy: {accuracy_score(y_te, rf.predict(X_te)):.4f}")
print("One shallow tree for contrast (note how much simpler - and weaker - it is):")
print(export_text(DecisionTreeClassifier(max_depth=3, random_state=SEED).fit(X_tr, y_tr), feature_names=list(names)))
imp = pd.Series(rf.feature_importances_, index=names).sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(9, 5)); ax.barh(imp.index, imp.values, color="#4C78A8")
ax.set_xlabel("mean decrease in impurity (importance)"); ax.set_title("Which chemical properties drive the Wine classifier?"); plt.show()
""")

md("""## 8. Real-world & research applications — where bagging is actually used today

### Remote sensing / satellite imagery (the brief's example)
Random Forests are among the most-used classifiers for land-cover mapping from satellite
imagery because they handle high-dimensional, noisy spectral bands, need no scaling, and give
feature importances and OOB estimates. Cornerstone references:
- **Belgiu & Drăguţ (2016), "Random forest in remote sensing: A review of applications and
  future directions", *ISPRS Journal of Photogrammetry and Remote Sensing* 114:24–31** — the
  standard review: RF matches or beats SVM/neural nets on land-cover classification while
  needing almost no tuning.
- Operational pipelines (e.g. Google Earth Engine) expose RF/ExtraTrees as one-click
  classifiers for deforestation alerts, crop mapping, and flood extent — bagging's robustness
  to label noise is exactly what imperfect satellite labels need.

### Bioinformatics (the brief's second example)
- RF / ExtraTrees remain a default for **gene-expression classification** (cancer subtypes),
  **protein–protein interaction**, and **biomarker selection**: they cope with *p ≫ n*
  (thousands of genes, hundreds of patients), tolerate irrelevant features via
  `max_features`, and rank genes by importance.
- **ExtraTrees specifically** (Geurts, Ernst & Wehenkel, 2006) is popular in genomics
  because randomised splits scale well and reduce the bias toward high-cardinality features.

### Why it survives in modern pipelines
Recent tabular benchmarks (e.g. Grinsztajn et al., NeurIPS 2022, *"Why do tree-based models
still outperform deep learning on tabular data?"*) confirm tree ensembles still dominate
tabular tasks. Bagging's edge over boosting: embarrassingly parallel, no learning-rate tuning,
resistant to overfitting as trees are added, and a built-in OOB validation estimate.

### Bagging vs Random Forest vs Extra Trees — one-line summary
| | Bootstrap rows? | Random features per split? | Random thresholds? |
|---|---|---|---|
| Bagging | ✔ | ✘ | ✘ |
| Random Forest | ✔ | ✔ (`max_features`) | ✘ (best split) |
| Extra Trees | optional (`bootstrap=False` default) | ✔ | ✔ |

## 9. Conclusion
A single deep tree = low bias, huge variance. Bagging averages independent trees to kill the
variance; Random Forests decorrelate the trees so the averaging actually works; OOB gives
validation for free. **One unstable learner + bootstrap + averaging = a stable, strong,
tuning-free model** — which is why this 2001 idea still runs satellite mapping and genomics
pipelines today.

---
*References: Breiman (2001) Machine Learning 45:5–32 · Geurts et al. (2006) ML 63:3–42 ·
Belgiu & Drăguţ (2016) ISPRS J. 114:24–31 · Grinsztajn et al. (2022) NeurIPS Datasets & Benchmarks.
Full citations in README.md.*""")

out = r"G:\Programs\Project\machine learning\03_Bagging_RandomForest_ExtraTrees.ipynb"
with open(out, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("wrote", out, "cells:", len(nb.cells))
