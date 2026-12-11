# Topic 3 — Ensemble Techniques: Bagging (Random Forests & Extra Trees)

**Machine Learning Group Project — M1 Artificial Intelligence**
University Djilali Bounaama, Khemis Miliana · Academic year 2026–2027

## Group members

1. Abdelaziz Mouaici
2. Zekhref Aimene
3. Hadj Djilani Abderahman
4. Mohammed Hacene Youcef

## Summary

A single deep decision tree has low bias but very high variance: it fits the noise in the
training data, so changing a few rows gives a completely different tree. Bagging fixes this
by training many trees on different random samples drawn with replacement (bootstrap
samples) and averaging their predictions. The errors that are specific to each sample cancel
out, and the signal that is common to all of them stays.

Random Forests (Breiman, 2001) add one more thing: at every split, the tree may only choose
from a random subset of the features (`max_features`, `sqrt` by default). This makes the
trees less similar to each other, so the averaging works better. Extra Trees (Geurts et al.,
2006) also choose the split thresholds at random. Since each bootstrap sample leaves about
36.8% of the rows unused, we can also estimate the error on those out-of-bag (OOB) rows
instead of holding out a separate validation set.

## Files

```
.
├── README.md                                        ← this file
├── 03_Bagging_RandomForest_ExtraTrees.ipynb         ← notebook with all the experiments (already run, outputs included)
├── bagging_random_forest_demo.py                    ← the same experiments as a Python script
├── slides/
│   └── T3_Bagging_RandomForests_ExtraTrees.pptx     ← presentation slides (template theme)
└── figures/                                         ← plots and result tables made by the script
    ├── fig_bootstrap.png · fig_decision_boundaries.png · fig_variance.png
    ├── fig_oob.png · fig_cv_comparison.png · fig_feature_importance.png
    └── results_*.csv
```

## How to run

**Notebook:** open `03_Bagging_RandomForest_ExtraTrees.ipynb` in Jupyter, VS Code or
[Google Colab](https://colab.research.google.com/) and run all cells.

**Script:**
```bash
pip install scikit-learn pandas matplotlib numpy
python bagging_random_forest_demo.py
```
It prints all the result tables and saves the figures and CSV files in `./figures/`.
Everything uses a fixed seed (`SEED = 42`), so the numbers are the same every time.
It takes about 1–2 minutes to run.

## Results

| Experiment | Single Decision Tree | Bagging | Random Forest | Extra Trees |
|---|---|---|---|---|
| Noisy moons test accuracy (30% overlap + 5% flipped labels) | 0.800 | 0.857 | **0.870** | 0.855 |
| Prediction variance across 10 training sets (same test set) | 0.086 | — | **0.015** (5.6× lower) | — |
| Wine CV accuracy (5-fold stratified) | 0.893 | 0.961 | 0.983 | **0.989** |
| Breast cancer CV accuracy | 0.910 | 0.956 | 0.953 | **0.965** |
| Digits CV accuracy | 0.855 | 0.954 | 0.979 | **0.981** |

The OOB score ends up very close to the test accuracy (0.904 vs 0.910 when all 400 trees are
used), so it can be used as a validation score without losing training data. We also tested
`max_features`: using only a random subset of features per split loses almost no accuracy
(0.889 for `sqrt` vs 0.890 with all features), but it makes the trees more different from
each other, which is what makes the averaging effective.

Two things to know:

- Extra Trees only reports an OOB score when `bootstrap=True` is set (the default is `False`).
- On simple problems where no single feature dominates, the `max_features` trick changes
  very little. The gain shows up when the trees would otherwise all split on the same feature.

## Applications

- **Remote sensing / satellite imagery:** Random Forests are used a lot for land-cover
  classification (deforestation alerts, crop and flood mapping, including in Google Earth
  Engine). They do not need the data to be scaled, they handle noisy labels well, and they
  are comparable to or better than SVMs and neural networks on this kind of data
  (Belgiu & Drăguţ, 2016).
- **Bioinformatics:** gene-expression classification (for example cancer subtypes, where
  there are thousands of genes but only hundreds of patients) and biomarker selection using
  the feature importances. Extra Trees is also common in genomics because the random splits
  are fast and less biased towards high-cardinality features.
- Tree ensembles are still among the best methods on tabular data (Grinsztajn et al., 2022).
  Bagging is easy to parallelise, has no learning rate to tune, and does not overfit when
  more trees are added.

## References

1. Breiman, L. (2001). *Random Forests.* Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324
2. Geurts, P., Ernst, D., & Wehenkel, L. (2006). *Extremely Randomized Trees.* Machine Learning, 63(1), 3–42. https://doi.org/10.1007/s10994-006-6226-1
3. Belgiu, M., & Drăguţ, L. (2016). *Random forest in remote sensing: A review of applications and future directions.* ISPRS Journal of Photogrammetry and Remote Sensing, 114, 24–31. https://doi.org/10.1016/j.isprsjprs.2016.01.011
4. Grinsztajn, L., Oyallon, E., & Varoquaux, G. (2022). *Why do tree-based models still outperform deep learning on tabular data?* NeurIPS 2022 Datasets and Benchmarks. https://arxiv.org/abs/2207.08815
5. scikit-learn documentation — `RandomForestClassifier`, `ExtraTreesClassifier`, `BaggingClassifier`: https://scikit-learn.org/stable/modules/ensemble.html

## Deliverables

- Presentation: `slides/T3_Bagging_RandomForests_ExtraTrees.pptx`
- Code: `03_Bagging_RandomForest_ExtraTrees.ipynb` and `bagging_random_forest_demo.py` (both run without errors on a laptop or in Colab)
- This README: topic title, group members, summary, how to run the code, and references
