"""
Topic 3 - Ensemble Techniques: Bagging (Random Forests & Extra Trees)
Machine Learning Group Project (M1 IA) - University Djilali Bounaama, Khemis Miliana

Runnable companion to the presentation / notebook. Run:
    python bagging_random_forest_demo.py

What it demonstrates (exactly the Topic 3 brief):
  1. A single unstable Decision Tree vs Bagging / Random Forest / Extra Trees
     on noisy data -> smoother decision boundaries, variance reduction.
  2. Bootstrap sampling and the ~63.2% unique / ~36.8% out-of-bag rule.
  3. Why Random Forests decorrelate trees (random feature subset at each split,
     controlled by `max_features`) -> sweep of `max_features`.
  4. Out-of-bag (OOB) error estimation vs held-out test accuracy.
  5. Repeated-training variance experiment (same test set, many training sets).
  6. The same comparison on three real sklearn datasets (Wine, Breast Cancer,
     Digits) with stratified cross-validation.

Outputs: console tables + PNG figures in ./figures/
Dependencies: numpy, pandas, scikit-learn, matplotlib
"""

from __future__ import annotations

import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # headless: no display needed on Colab / laptop
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

from sklearn.datasets import (make_moons, make_classification,
                              load_wine, load_breast_cancer, load_digits)
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.ensemble import (BaggingClassifier, RandomForestClassifier,
                              ExtraTreesClassifier)
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.inspection import DecisionBoundaryDisplay

SEED = 42
FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(FIG_DIR, exist_ok=True)

rng = np.random.default_rng(SEED)


def metrics(y_true, y_pred):
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "balanced_acc": balanced_accuracy_score(y_true, y_pred),
        "f1_macro": f1_score(y_true, y_pred, average="macro"),
    }


def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {path}")
    return path


# ----------------------------------------------------------------------
# Experiment 0 - what bootstrap sampling actually does (~63.2% unique)
# ----------------------------------------------------------------------
def exp_bootstrap():
    print("\n[0] Bootstrap sampling: how much of the data does each tree NOT see?")
    n = 1000
    data = rng.integers(0, n, size=(5, n))          # 5 bootstrap samples
    uniq = [len(np.unique(row)) / n for row in data]
    oob = 1.0 - np.mean(uniq)
    print(f"  unique rows per bootstrap sample: {[f'{u:.3f}' for u in uniq]}")
    print(f"  mean unique = {np.mean(uniq):.3f}   mean out-of-bag (OOB) = {oob:.3f}")
    print(f"  theory: 1 - (1 - 1/n)^n -> 1 - e^-1 = {1 - np.exp(-1):.3f}  (the ~36.8% rule)")

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    x = np.arange(60)
    for ax, row, u in zip(axes, data, uniq):
        counts = np.bincount(row, minlength=n)[:60]
        ax.bar(x, counts, color="#4C78A8")
        ax.set_title(f"bootstrap sample\n{u:.1%} unique")
        ax.set_xlabel("row index (first 60)"); ax.set_ylabel("times drawn")
    fig.suptitle("Bootstrap sampling with replacement (n = 1,000)")
    fig.tight_layout(rect=[0, 0, 1, 0.90])  # reserve room so the suptitle never overlaps subplot titles
    save(fig, "fig_bootstrap.png")


# ----------------------------------------------------------------------
# Experiment 1 - the headline demo: noisy data, one tree vs the ensembles
# ----------------------------------------------------------------------
def exp_noisy_moons():
    print("\n[1] Noisy moons: single Decision Tree vs Bagging / Random Forest / Extra Trees")
    X, y = make_moons(n_samples=2000, noise=0.30, random_state=SEED)
    # flip 5% of labels = extra label noise -> an unconstrained tree memorises it
    flip = rng.random(len(y)) < 0.05
    y = y.copy(); y[flip] = 1 - y[flip]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.30,
                                               random_state=SEED, stratify=y)

    models = {
        "Decision Tree (single)": DecisionTreeClassifier(random_state=SEED),
        "Bagging (tree ensemble)": BaggingClassifier(
            DecisionTreeClassifier(random_state=SEED),
            n_estimators=300, random_state=SEED, n_jobs=-1),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, random_state=SEED, n_jobs=-1),
        "Extra Trees": ExtraTreesClassifier(
            n_estimators=300, random_state=SEED, n_jobs=-1),
        "Random Forest (max_depth=6)": RandomForestClassifier(
            n_estimators=300, max_depth=6, random_state=SEED, n_jobs=-1),
    }
    rows, fitted = [], {}
    for name, model in models.items():
        model.fit(X_tr, y_tr)
        fitted[name] = model
        rows.append({"model": name, **metrics(y_te, model.predict(X_te))})
    table = pd.DataFrame(rows).set_index("model")
    print(table.round(4).to_string())

    # Decision-boundary figure: jagged single tree vs smooth forest
    # (manual meshgrid plot - robust across scikit-learn versions)
    cmap = ListedColormap(["#F6C6C6", "#C6D9F6"])
    xx, yy = np.meshgrid(
        np.linspace(X_te[:, 0].min() - 0.2, X_te[:, 0].max() + 0.2, 300),
        np.linspace(X_te[:, 1].min() - 0.2, X_te[:, 1].max() + 0.2, 300))
    grid = np.c_[xx.ravel(), yy.ravel()]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for ax, name in zip(axes, ["Decision Tree (single)", "Random Forest", "Extra Trees"]):
        pred_grid = fitted[name].predict(grid).reshape(xx.shape)
        ax.contourf(xx, yy, pred_grid, alpha=0.55, cmap=cmap)
        ax.scatter(X_te[:, 0], X_te[:, 1], c=y_te, cmap=cmap, s=12,
                   edgecolors="k", linewidths=0.3)
        acc = accuracy_score(y_te, fitted[name].predict(X_te))
        ax.set_title(f"{name}\ntest acc = {acc:.3f}")
    fig.suptitle("Decision boundaries on noisy data - one tree vs ensembles")
    fig.tight_layout()
    save(fig, "fig_decision_boundaries.png")
    return table, fitted, (X_tr, y_tr, X_te, y_te)


# ----------------------------------------------------------------------
# Experiment 2 - variance reduction, measured directly (not just claimed)
# ----------------------------------------------------------------------
def exp_variance():
    print("\n[2] Variance experiment: 10 different training sets, ONE fixed test set")
    _, y_te_fixed = make_moons(n_samples=2000, noise=0.30, random_state=999)
    X_te, _ = make_moons(n_samples=2000, noise=0.30, random_state=999)
    rng2 = np.random.default_rng(7)
    probs = {"Decision Tree": [], "Random Forest": []}
    accs = {"Decision Tree": [], "Random Forest": []}
    for rep in range(10):
        X, y = make_moons(n_samples=500, noise=0.30, random_state=100 + rep)
        fl = rng2.random(len(y)) < 0.05
        y = y.copy(); y[fl] = 1 - y[fl]
        for name, model in [
            ("Decision Tree", DecisionTreeClassifier(random_state=rep)),
            ("Random Forest", RandomForestClassifier(
                n_estimators=200, random_state=rep, n_jobs=-1)),
        ]:
            model.fit(X, y)
            probs[name].append(model.predict_proba(X_te)[:, 1])
            accs[name].append(accuracy_score(y_te_fixed, model.predict(X_te)))

    rows = []
    for name in probs:
        P = np.vstack(probs[name])
        rows.append({
            "model": name,
            "accuracy mean": np.mean(accs[name]),
            "accuracy std (x100)": 100 * np.std(accs[name]),
            "mean P(y=1) variance": np.mean(np.var(P, axis=0)),
        })
        print(f"  {name:16s} acc = {np.mean(accs[name]):.3f} +/- {np.std(accs[name]):.3f} | "
              f"mean prediction variance = {np.mean(np.var(P, axis=0)):.4f}")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, name, color in zip(axes, probs, ["#E45756", "#54A24B"]):
        ax.hist(np.var(np.vstack(probs[name]), axis=0), bins=40, color=color)
        ax.set_title(name); ax.set_xlabel("variance of P(y=1) across 10 training sets")
        ax.set_ylabel("test points")
    fig.suptitle("Same test points, different training sets: the forest's vote barely moves")
    save(fig, "fig_variance.png")
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# Experiment 3 - decorrelation: sweep max_features (the Random Forest trick)
# ----------------------------------------------------------------------
def exp_max_features():
    print("\n[3] Decorrelation sweep: random feature subsets at each split")
    X, y = make_classification(n_samples=3000, n_features=20, n_informative=5,
                               n_redundant=5, flip_y=0.02, class_sep=1.0,
                               random_state=SEED)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3,
                                               random_state=SEED, stratify=y)
    rows = []
    for mf in [20, 10, 5, "sqrt", "log2", 2]:
        for name, model in [
            ("Bagging (all features)", BaggingClassifier(
                DecisionTreeClassifier(random_state=SEED),
                n_estimators=300, random_state=SEED, n_jobs=-1)),
            ("Random Forest", RandomForestClassifier(
                n_estimators=300, max_features=mf, random_state=SEED, n_jobs=-1)),
            ("Extra Trees", ExtraTreesClassifier(
                n_estimators=300, max_features=mf, random_state=SEED, n_jobs=-1)),
        ]:
            if name.startswith("Bagging") and mf != 20:
                continue  # bagging baseline is one row, not a sweep
            model.fit(X_tr, y_tr)
            rows.append({"ensemble": name, "max_features": str(mf),
                         **metrics(y_te, model.predict(X_te))})
    table = pd.DataFrame(rows)
    print(table.round(4).to_string(index=False))
    return table


# ----------------------------------------------------------------------
# Experiment 4 - OOB error: a free validation set hidden inside training
# ----------------------------------------------------------------------
def exp_oob():
    print("\n[4] OOB error vs held-out test accuracy as n_estimators grows")
    X, y = make_moons(n_samples=2000, noise=0.30, random_state=SEED)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3,
                                               random_state=SEED, stratify=y)
    rows = []
    for n_est in [5, 10, 25, 50, 100, 200, 400]:
        rf = RandomForestClassifier(n_estimators=n_est, oob_score=True,
                                    random_state=SEED, n_jobs=-1)
        rf.fit(X_tr, y_tr)
        # NOTE: ExtraTrees defaults to bootstrap=False (uses ALL samples per tree),
        # so OOB scores require bootstrap=True explicitly.
        et = ExtraTreesClassifier(n_estimators=n_est, oob_score=True, bootstrap=True,
                                  random_state=SEED, n_jobs=-1)
        et.fit(X_tr, y_tr)
        rows.append({"n_estimators": n_est,
                     "RF OOB score": rf.oob_score_,
                     "RF test acc": accuracy_score(y_te, rf.predict(X_te)),
                     "ET OOB score": et.oob_score_,
                     "ET test acc": accuracy_score(y_te, et.predict(X_te))})
    table = pd.DataFrame(rows)
    print(table.round(4).to_string(index=False))

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(table.n_estimators, table["RF OOB score"], "o-", label="RF - OOB score")
    ax.plot(table.n_estimators, table["RF test acc"], "s--", label="RF - test accuracy")
    ax.plot(table.n_estimators, table["ET OOB score"], "o-", label="ExtraTrees - OOB score")
    ax.plot(table.n_estimators, table["ET test acc"], "s--", label="ExtraTrees - test accuracy")
    ax.set_xscale("log"); ax.set_xlabel("n_estimators (log scale)")
    ax.set_ylabel("accuracy"); ax.set_ylim(0.6, 1.0)
    ax.set_title("OOB error tracks test accuracy - and converges as trees are added")
    ax.legend(); ax.grid(alpha=0.3)
    save(fig, "fig_oob.png")
    return table


# ----------------------------------------------------------------------
# Experiment 5 - same comparison on real datasets (stratified 5-fold CV)
# ----------------------------------------------------------------------
def exp_real_datasets():
    print("\n[5] Real datasets: single tree vs ensembles (stratified 5-fold CV)")
    datasets = {}
    w = load_wine();            datasets["Wine (178 x 13)"] = (w.data, w.target)
    b = load_breast_cancer();   datasets["Breast cancer (569 x 30)"] = (b.data, b.target)
    d = load_digits();          datasets["Digits (1797 x 64)"] = (d.data, d.target)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    rows = []
    for ds_name, (X, y) in datasets.items():
        models = {
            "Decision Tree": DecisionTreeClassifier(random_state=SEED),
            "Bagging": BaggingClassifier(DecisionTreeClassifier(random_state=SEED),
                                         n_estimators=300, random_state=SEED, n_jobs=-1),
            "Random Forest": RandomForestClassifier(
                n_estimators=300, random_state=SEED, n_jobs=-1),
            "Extra Trees": ExtraTreesClassifier(
                n_estimators=300, random_state=SEED, n_jobs=-1),
        }
        for name, model in models.items():
            r = cross_validate(model, X, y, cv=cv, scoring="accuracy", n_jobs=-1)
            rows.append({"dataset": ds_name, "model": name,
                         "CV accuracy mean": r["test_score"].mean(),
                         "CV accuracy std": r["test_score"].std()})
            print(f"  {ds_name:28s} {name:16s} {r['test_score'].mean():.4f} "
                  f"+/- {r['test_score'].std():.4f}")
    table = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    pivot = table.pivot(index="dataset", columns="model", values="CV accuracy mean")
    pivot.plot(kind="bar", yerr=table.pivot(index="dataset", columns="model",
                                            values="CV accuracy std"),
               ax=ax, capsize=4, error_kw={"elinewidth": 1})
    ax.set_ylabel("5-fold CV accuracy"); ax.set_ylim(0.85, 1.02)
    ax.set_title("Single tree vs bagged ensembles on real data")
    ax.legend(ncol=4, fontsize=9); ax.grid(axis="y", alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=9)
    save(fig, "fig_cv_comparison.png")
    return table


# ----------------------------------------------------------------------
# Experiment 6 - feature importance (why practitioners love Random Forests)
# ----------------------------------------------------------------------
def exp_feature_importance():
    print("\n[6] Random Forest feature importances on Wine")
    w = load_wine(); X, y, names = w.data, w.target, w.feature_names
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3,
                                               random_state=SEED, stratify=y)
    rf = RandomForestClassifier(n_estimators=500, random_state=SEED, n_jobs=-1)
    rf.fit(X_tr, y_tr)
    print(f"  Wine test accuracy: {accuracy_score(y_te, rf.predict(X_te)):.4f}")
    print(export_text(DecisionTreeClassifier(max_depth=3, random_state=SEED)
                      .fit(X_tr, y_tr), feature_names=list(names))[:600], "...")
    imp = pd.Series(rf.feature_importances_, index=names).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(imp.index, imp.values, color="#4C78A8")
    ax.set_xlabel("mean decrease in impurity (importance)")
    ax.set_title("Which chemical properties drive the Wine classifier?")
    save(fig, "fig_feature_importance.png")
    return imp


def main():
    print("=" * 72)
    print("TOPIC 3 - Bagging: Random Forests & Extra Trees")
    print("=" * 72)
    exp_bootstrap()
    moons_table, _, _ = exp_noisy_moons()
    var_table = exp_variance()
    exp_max_features()
    exp_oob()
    real_table = exp_real_datasets()
    exp_feature_importance()

    moons_table.to_csv(os.path.join(FIG_DIR, "results_noisy_moons.csv"))
    var_table.to_csv(os.path.join(FIG_DIR, "results_variance.csv"), index=False)
    real_table.to_csv(os.path.join(FIG_DIR, "results_real_datasets.csv"), index=False)
    print("\nDone. Figures and CSV results are in ./figures/")


if __name__ == "__main__":
    main()
