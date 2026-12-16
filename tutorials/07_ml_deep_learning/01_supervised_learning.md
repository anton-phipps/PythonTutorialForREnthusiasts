# Lesson 12: Supervised Learning & Pipelines

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 5: Machine Learning and Deep Learning](../README.md#part-5-machine-learning-and-deep-learning) › **Lesson 12 of 26**

[⬅️ Previous: Bayesian inference with PyMC](../06_bayesian/01_pymc_intro.md) · [Next: Unsupervised learning ➡️](02_unsupervised_learning.md)

---
<!-- nav:end -->

## Overview
In R, `tidymodels` gives you a consistent workflow: `recipe` → `workflow` → `fit` → `predict`. In Python, **scikit-learn pipelines** play that role. They bundle preprocessing and modeling so that:

- preprocessing is fitted only on training data (no leakage);
- cross-validation and hyperparameter search work correctly;
- the whole model can be saved and deployed as one object.

This lesson covers regression and classification, but the workflow is the same for both.

> **Fabric note:** scikit-learn runs on a single node. Train on a driver-side extract, log the model with MLflow, and write predictions to a gold Delta table for Power BI.

---

## 1. Setup with a built-in dataset
`scikit-learn` ships several datasets, so this lesson works offline.

```python
import numpy as np
import pandas as pd

from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split

diabetes = load_diabetes(as_frame=True)
df = diabetes.frame

print(df.shape)
print(df.head())
print(df["target"].describe())
```

| Column | Meaning |
| --- | --- |
| `age`, `sex`, `bmi`, `bp` | Demographic and clinical measurements |
| `s1`–`s6` | Blood serum measurements |
| `target` | Disease progression measure (the outcome) |

The features are already scaled in this dataset, but we will still use a scaler to demonstrate the pipeline pattern.

---

## 2. Train/test split and the leakage rule
```python
X = df.drop(columns="target")
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(X_train.shape, X_test.shape, y_train.shape, y_test.shape)
```

**Rule:** split first, then fit every preprocessing step on `X_train` only. A pipeline enforces this automatically.

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression

baseline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LinearRegression()),
])

baseline.fit(X_train, y_train)
pred = baseline.predict(X_test)
```

---

## 3. Regression metrics
```python
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

rmse = mean_squared_error(y_test, pred) ** 0.5

print(f"RMSE: {rmse:.2f}")
print(f"MAE:  {mean_absolute_error(y_test, pred):.2f}")
print(f"R2:   {r2_score(y_test, pred):.3f}")
```

| Metric | Meaning | Lower/Higher is better |
| --- | --- | --- |
| RMSE | Root mean squared error; penalizes large errors | Lower |
| MAE | Mean absolute error; robust to outliers | Lower |
| R² | Proportion of variance explained | Higher (can be negative) |
| MAPE | Mean absolute percentage error | Lower; unstable near zero |

**Scale matters:** RMSE and MAE are in the units of the target. R² is unitless but can mislead for non-linear relationships.

---

## 4. Comparing models
```python
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge

models = {
    "linear": LinearRegression(),
    "ridge": Ridge(alpha=1.0),
    "random_forest": RandomForestRegressor(n_estimators=300, random_state=42),
    "hist_gradient_boosting": HistGradientBoostingRegressor(random_state=42),
}

results = {}

for name, estimator in models.items():
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("model", estimator),
    ])
    pipe.fit(X_train, y_train)
    model_pred = pipe.predict(X_test)

    results[name] = {
        "rmse": mean_squared_error(y_test, model_pred) ** 0.5,
        "mae": mean_absolute_error(y_test, model_pred),
        "r2": r2_score(y_test, model_pred),
    }

pd.DataFrame(results).T.sort_values("rmse")
```

Tree models do not need scaling. Including a scaler is harmless but unnecessary; it is often convenient to keep the same pipeline shape across models.

### Gradient boosting with XGBoost (optional)
XGBoost is often the strongest baseline for tabular data. It is not installed by default in this tutorial's core requirements.

```python
try:
    from xgboost import XGBRegressor

    xgb_pipe = Pipeline([
        ("model", XGBRegressor(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=3,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
        )),
    ])
    xgb_pipe.fit(X_train, y_train)
    xgb_pred = xgb_pipe.predict(X_test)
    print(f"XGBoost RMSE: {mean_squared_error(y_test, xgb_pred) ** 0.5:.2f}")
except ImportError:
    print("XGBoost is optional; install it with 'uv add xgboost'.")
```

---

## 5. Cross-validation
A single holdout split can be lucky or unlucky. Cross-validation gives a more stable estimate.

```python
from sklearn.model_selection import KFold, cross_validate

cv = KFold(n_splits=5, shuffle=True, random_state=42)

cv_results = cross_validate(
    baseline,
    X,
    y,
    cv=cv,
    scoring=["neg_root_mean_squared_error", "neg_mean_absolute_error", "r2"],
    return_train_score=True,
)

summary = pd.DataFrame({
    "test_rmse": -cv_results["test_neg_root_mean_squared_error"],
    "train_rmse": -cv_results["train_neg_root_mean_squared_error"],
    "test_r2": cv_results["test_r2"],
})
print(summary)
print(f"Mean test RMSE: {summary['test_rmse'].mean():.2f}")
```

If training score is much better than test score, the model is overfitting. If both are poor, it is underfitting.

### Hyperparameter search
```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    "model__n_estimators": [100, 300],
    "model__max_depth": [None, 5, 10],
    "model__min_samples_leaf": [1, 3],
}

search = GridSearchCV(
    Pipeline([
        ("scaler", StandardScaler()),
        ("model", RandomForestRegressor(random_state=42)),
    ]),
    param_grid=param_grid,
    cv=3,
    scoring="neg_root_mean_squared_error",
    n_jobs=-1,
)

search.fit(X_train, y_train)
print("Best params:", search.best_params_)
print(f"Best CV RMSE: {-search.best_score_:.2f}")
```

For larger searches, use `RandomizedSearchCV` or Optuna. Exhaustive grids become expensive quickly.

---

## 6. Feature importance
### Tree-based importance
```python
forest = Pipeline([
    ("model", RandomForestRegressor(n_estimators=300, random_state=42)),
])
forest.fit(X_train, y_train)

importance = pd.Series(
    forest.named_steps["model"].feature_importances_,
    index=X.columns,
).sort_values(ascending=False)

print(importance)
```

### Permutation importance (model-agnostic)
```python
from sklearn.inspection import permutation_importance

perm = permutation_importance(
    forest,
    X_test,
    y_test,
    n_repeats=10,
    random_state=42,
    scoring="neg_root_mean_squared_error",
)

perm_series = pd.Series(perm.importances_mean, index=X.columns).sort_values(ascending=False)
print(perm_series)
```

Permutation importance measures how much the model's error increases when a feature is shuffled. It is usually more trustworthy than raw tree importance when features are correlated.

### Coefficients are not importance
For linear models, a coefficient is the expected change in the target for a one-unit change in the feature, holding the others constant. With correlated predictors, coefficients can be unstable and even change sign. Use them for interpretation, not as a ranking of importance.

---

## 7. Classification
Classification uses the same pipeline pattern, with different metrics.

```python
from sklearn.datasets import load_iris
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

iris = load_iris(as_frame=True).frame
iris["petal_band"] = pd.cut(
    iris["petal length (cm)"],
    bins=[0, 2, 5, 10],
    labels=["small", "medium", "large"],
)

X_iris = iris.drop(columns="target")
y_iris = iris["target"]

numeric_features = [
    "sepal length (cm)",
    "sepal width (cm)",
    "petal length (cm)",
    "petal width (cm)",
]
categorical_features = ["petal_band"]

preprocess = ColumnTransformer([
    ("num", StandardScaler(), numeric_features),
    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
])

classifier = Pipeline([
    ("preprocess", preprocess),
    ("model", LogisticRegression(max_iter=1000)),
])

X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(
    X_iris, y_iris, test_size=0.2, random_state=42, stratify=y_iris
)

classifier.fit(X_train_c, y_train_c)
pred_c = classifier.predict(X_test_c)

print(confusion_matrix(y_test_c, pred_c))
print(classification_report(y_test_c, pred_c))
```

### Inspect the transformed feature names
```python
preprocess.set_output(transform="pandas")
preprocess.fit(X_train_c, y_train_c)
print(preprocess.get_feature_names_out())
```

`set_output(transform="pandas")` makes scikit-learn transformers return pandas DataFrames. It is useful for debugging and for models that care about column names. It is not available for every transformer, and it can add overhead.

### Class imbalance
Accuracy is misleading when one class dominates. Prefer:

- **precision / recall / F1** for the minority class;
- **ROC AUC** for ranking;
- **PR AUC** for rare positives;
- **class weights** (`class_weight="balanced"`) or resampling.

```python
from sklearn.metrics import roc_auc_score

# Binary example: is the flower virginica?
binary_y = (y_iris == 2).astype(int)
X_train_b, X_test_b, y_train_b, y_test_b = train_test_split(
    X_iris, binary_y, test_size=0.2, random_state=42, stratify=binary_y
)

binary_clf = Pipeline([
    ("preprocess", ColumnTransformer([
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
    ])),
    ("model", LogisticRegression(max_iter=1000, class_weight="balanced")),
])
binary_clf.fit(X_train_b, y_train_b)
scores = binary_clf.predict_proba(X_test_b)[:, 1]
print(f"ROC AUC: {roc_auc_score(y_test_b, scores):.3f}")
```

---

## 8. Polars and PyArrow inputs
scikit-learn works with NumPy arrays and pandas DataFrames. For Polars/PyArrow, convert at the model boundary.

```python
import polars as pl
import pyarrow as pa

df_pl = pl.from_pandas(df)
df_arrow = pa.Table.from_pandas(df, preserve_index=False)

X_pl = df_pl.select(["bmi", "bp", "s1"]).to_numpy()
y_pl = df_pl["target"].to_numpy()          # 1-D

model_pl = LinearRegression().fit(X_pl, y_pl)
print(model_pl.coef_)

# PyArrow -> pandas for a named-feature pipeline
df_from_arrow = df_arrow.to_pandas()
X_arrow = df_from_arrow.drop(columns="target")
y_arrow = df_from_arrow["target"]

arrow_model = LinearRegression().fit(X_arrow[["bmi", "bp", "s1"]], y_arrow)
print(arrow_model.coef_)
```

**Shape warning:** `pl.select("target").to_numpy()` returns shape `(n, 1)`. Use `df_pl["target"].to_numpy()` or `.ravel()` to get a 1-D target. scikit-learn will warn or behave unexpectedly with a column-vector target.

---

## 9. Save and load a model
```python
import joblib
from pathlib import Path
import tempfile

tmp = Path(tempfile.mkdtemp())
model_path = tmp / "diabetes_pipeline.joblib"

joblib.dump(baseline, model_path)
loaded = joblib.load(model_path)

print(loaded.predict(X_test.head()))
```

The pipeline stores the scaler and the model together. This is why you should not save only the fitted estimator if preprocessing is part of the model.

### Version pinning
A pickled model is tied to the library versions that created it. Record:

- Python version;
- scikit-learn version;
- pandas/Polars/PyArrow versions;
- feature schema and training data snapshot.

In Fabric, use MLflow to log the model and its environment.

---

## 10. R (tidymodels) → scikit-learn map
| Task | tidymodels | scikit-learn |
| --- | --- | --- |
| Define preprocessing | `recipe(y ~ ., data)` | `Pipeline`, `ColumnTransformer` |
| Scale numeric | `step_normalize()` | `StandardScaler()` |
| Encode categorical | `step_dummy()` | `OneHotEncoder()` |
| Impute | `step_impute_median()` | `SimpleImputer(strategy="median")` |
| Model | `linear_reg()` / `rand_forest()` | `LinearRegression()` / `RandomForestRegressor()` |
| Workflow | `workflow()` | `Pipeline()` |
| Fit | `fit(workflow, data)` | `pipeline.fit(X_train, y_train)` |
| Predict | `predict(fit, new_data)` | `pipeline.predict(X_new)` |
| Resample | `vfold_cv()` | `KFold()`, `cross_validate()` |
| Tune | `tune_grid()` | `GridSearchCV()`, `RandomizedSearchCV()` |
| Metrics | `yardstick::metrics()` | `sklearn.metrics` |

---

## 11. Supervised learning in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Train on a medium extract | Pull to pandas/Polars, use scikit-learn |
| Train on a large table | Use Spark ML or aggregate features in Spark first |
| Track experiments | MLflow in a Fabric notebook |
| Register the model | Fabric MLflow model registry |
| Batch score | Notebook/pipeline reads gold Delta, scores, writes predictions |
| Serve predictions to Power BI | Store predictions in a Delta table; Power BI reads the table |
| Monitor drift | Compare input distributions and error over time; schedule a notebook |

```python
# Guarded MLflow logging pattern for a Fabric notebook
try:
    import mlflow

    with mlflow.start_run(run_name="diabetes-baseline"):
        mlflow.log_params({"model": "linear", "test_size": 0.2})
        mlflow.log_metric("rmse", float(rmse))
        mlflow.sklearn.log_model(baseline, "model")
    print("Logged to MLflow")
except Exception as exc:
    print(f"MLflow is optional outside Fabric: {exc}")
```

---

## 🏆 Challenge Exercise: The House Price Predictor
Using a regression dataset (the `diamonds` dataset from Seaborn works well if it is cached):
1. Predict `price` using `carat`, `depth`, `table`, `x`, `y`, and `z`.
2. **Step 1:** Fit a simple linear regression using only `carat`.
3. **Step 2:** Fit a multiple regression using all numeric features.
4. **Step 3:** Train a `RandomForestRegressor` and compare test RMSE and R².
5. **Step 4:** Add a categorical feature (for example, `cut`) with `OneHotEncoder` inside a `ColumnTransformer`.
6. **Step 5:** Use 5-fold cross-validation to compare the models.
7. **Step 6:** Save the best pipeline with `joblib`.
8. **Fabric bonus:** log the best model and metrics to MLflow, then write predictions to a Delta table.

---

<!-- footer-nav:start -->
[⬅️ Previous: Bayesian inference with PyMC](../06_bayesian/01_pymc_intro.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Unsupervised learning ➡️](02_unsupervised_learning.md)
<!-- footer-nav:end -->
