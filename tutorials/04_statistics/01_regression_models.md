# Lesson 10: Statistical Modeling — statsmodels & scikit-learn

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 4: Statistics and Bayesian Modeling](../README.md#part-4-statistics-and-bayesian-modeling) › **Lesson 10 of 26**

[⬅️ Previous: Interactive Plotly](../03_visualization/02_interactive_plotly.md) · [Next: Bayesian inference with PyMC ➡️](../06_bayesian/01_pymc_intro.md)

---
<!-- nav:end -->

## Overview
Python splits statistical modeling into two cultures:

| Culture | Library | Goal | R analogue |
| --- | --- | --- | --- |
| **Inference** | `statsmodels` | Understand coefficients, standard errors, p-values, diagnostics | `lm()`, `glm()`, `summary()` |
| **Prediction** | `scikit-learn` | Build models that generalize to new data | `tidymodels`, `caret` |

Use `statsmodels` when you need to explain a relationship. Use `scikit-learn` when you need to predict, compare models, and tune hyperparameters. They are complementary, not competitors.

> **Fabric note:** train on a driver-side extract for small/medium data, or use Spark ML for distributed data. Fabric notebooks integrate with MLflow for experiment tracking and model registration.

---

## 1. Setup
```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

cars = pd.DataFrame({
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo", "subaru", "nissan", "hyundai", "tesla"],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130, 148, 92, 87, 283],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01, 3.22, 2.76, 2.51, 4.10],
    "qsec": [16.46, 17.02, 15.84, 18.61, 19.44, 17.02, 15.50, 15.41, 16.10, 17.80, 17.20, 14.90],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0, 20.0, 23.0, 24.0, 12.0],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden", "Japan", "Japan", "Korea", "USA"],
})
cars
```

---

## 2. Linear regression with a formula (`lm` equivalent)
`statsmodels.formula.api` is the closest Python experience to R's formula interface.

```python
model = smf.ols(formula="mpg ~ hp + wt", data=cars).fit()
print(model.summary())
```

Key pieces of the summary:

| Field | Meaning | R equivalent |
| --- | --- | --- |
| `coef` | Estimated coefficient | `estimate` |
| `std err` | Standard error | `std.error` |
| `t` / `P>|t|` | t statistic and p-value | `t value`, `Pr(>|t|)` |
| `R-squared` | Variance explained | `Multiple R-squared` |
| `Adj. R-squared` | Penalized for predictors | `Adjusted R-squared` |
| `F-statistic` | Overall model test | `F-statistic` |
| `AIC` / `BIC` | Model comparison | `AIC()`, `BIC()` |

```python
print("Coefficients:")
print(model.params)

print("\nConfidence intervals:")
print(model.conf_int())

print(f"\nR-squared: {model.rsquared:.3f}")
print(f"Adjusted R-squared: {model.rsquared_adj:.3f}")
print(f"AIC: {model.aic:.1f}")
```

### Predictions
```python
new_cars = pd.DataFrame({
    "hp": [100, 200],
    "wt": [2.5, 3.5],
})

pred = model.get_prediction(new_cars).summary_frame(alpha=0.05)
print(pred)
```

`get_prediction()` gives confidence intervals for the **mean** response. Use `get_prediction(...).summary_frame()` and read the columns carefully; for prediction intervals, pass `obs=True` where supported.

### Categorical predictors and interactions
```python
categorical_model = smf.ols(
    formula="mpg ~ hp + wt + C(origin)",
    data=cars,
).fit()
print(categorical_model.params)

interaction_model = smf.ols(
    formula="mpg ~ hp * wt",
    data=cars,
).fit()
print(interaction_model.params)
```

R's `hp * wt` means `hp + wt + hp:wt`. The same is true in `statsmodels`.

### Transformations
```python
log_model = smf.ols(formula="np.log(mpg) ~ hp + wt", data=cars).fit()
print(log_model.params)
```

You can use NumPy functions in formulas, and `I(...)` for inline arithmetic:

```python
inline_model = smf.ols(formula="mpg ~ hp + I(wt ** 2)", data=cars).fit()
print(inline_model.params)
```

### Robust standard errors
```python
robust = smf.ols(formula="mpg ~ hp + wt", data=cars).fit(cov_type="HC3")
print(robust.summary())
```

For clustered data, use `cov_type="cluster"` with `cov_kwds={"groups": ...}`.

---

## 3. Model diagnostics
A model is not finished when it fits. Check the assumptions.

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson

residuals = model.resid
fitted = model.fittedvalues

print(f"Durbin-Watson: {durbin_watson(residuals):.2f}")
print(f"Breusch-Pagan p-value: {het_breuschpagan(residuals, model.model.exog)[1]:.4f}")

# Variance inflation factors
X = sm.add_constant(cars[["hp", "wt"]])
vif = pd.DataFrame({
    "variable": X.columns,
    "VIF": [variance_inflation_factor(X.values, i) for i in range(X.shape[1])],
})
print(vif)

# Residual plots
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].scatter(fitted, residuals, alpha=0.8)
axes[0].axhline(0, color="red", linestyle="--")
axes[0].set_xlabel("Fitted values")
axes[0].set_ylabel("Residuals")
axes[0].set_title("Residuals vs. fitted")

sm.qqplot(residuals, line="45", ax=axes[1])
axes[1].set_title("Normal Q-Q")

fig.tight_layout()
plt.show()
plt.close(fig)
```

| Assumption | Diagnostic | What to look for |
| --- | --- | --- |
| Linearity | Residuals vs. fitted | No curve or funnel shape |
| Independence | Durbin-Watson / study design | Value near 2; no temporal clustering |
| Homoscedasticity | Residuals vs. fitted, Breusch-Pagan | Constant spread; p-value not tiny |
| Normality of residuals | Q-Q plot | Points near the line |
| Multicollinearity | VIF | VIF > 5–10 is worth investigating |
| Influential points | Cook's distance, leverage | A few points dominating the fit |

```python
# Cook's distance
influence = model.get_influence()
cooks = influence.cooks_distance[0]
print("Top Cook's distances:", np.sort(cooks)[-3:])
```

---

## 4. Logistic regression (`glm` equivalent)
```python
cars["high_mpg"] = (cars["mpg"] >= 20).astype(int)

logit_model = smf.logit(formula="high_mpg ~ hp + wt", data=cars).fit(disp=False)
print(logit_model.summary())

# Odds ratios
odds_ratios = np.exp(logit_model.params)
print(odds_ratios)
```

R equivalent:

```r
glm(high_mpg ~ hp + wt, family = binomial, data = cars)
```

If `statsmodels` reports perfect separation, the coefficients become extreme. That is a data problem, not a syntax problem; consider regularization (`Logit.fit_regularized`) or a different model.

For a GLM with a specific family/link:

```python
glm_model = smf.glm(
    formula="high_mpg ~ hp + wt",
    data=cars,
    family=sm.families.Binomial(),
).fit()
print(glm_model.params)
```

---

## 5. scikit-learn: prediction-first modeling
scikit-learn uses a consistent `fit` / `predict` interface and **no formulas**. You provide a feature matrix `X` and a target vector `y`.

```python
from sklearn.model_selection import train_test_split

X = cars[["hp", "wt", "qsec"]]
y = cars["mpg"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

print(X_train.shape, X_test.shape)
```

### A leakage-safe pipeline
Always put preprocessing **inside** the pipeline. If you scale before splitting, information from the test set leaks into training.

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression

pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LinearRegression()),
])

pipeline.fit(X_train, y_train)
y_pred = pipeline.predict(X_test)
```

### Metrics
```python
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

rmse = mean_squared_error(y_test, y_pred) ** 0.5

print(f"RMSE: {rmse:.2f}")
print(f"MAE:  {mean_absolute_error(y_test, y_pred):.2f}")
print(f"R2:   {r2_score(y_test, y_pred):.3f}")
```

For classification:

```python
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Example: predict high_mpg with a classifier
from sklearn.linear_model import LogisticRegression

clf = LogisticRegression(max_iter=1000)
clf.fit(X_train, (y_train >= 20).astype(int))
pred_class = clf.predict(X_test)

print(confusion_matrix((y_test >= 20).astype(int), pred_class))
print(classification_report((y_test >= 20).astype(int), pred_class, zero_division=0))
```

### Cross-validation
A single train/test split can be lucky or unlucky. Use cross-validation for a more stable estimate.

```python
from sklearn.model_selection import KFold, cross_val_score

cv = KFold(n_splits=3, shuffle=True, random_state=42)
scores = cross_val_score(pipeline, X, y, cv=cv, scoring="neg_root_mean_squared_error")
print("Fold RMSEs:", (-scores).round(2))
print(f"Mean RMSE: {(-scores).mean():.2f}")
```

With only 12 rows, 3 folds are already a stretch. The point is the workflow, not the precision.

---

## 6. Regularization: Ridge, Lasso, and Elastic Net
Regularization shrinks coefficients to reduce overfitting. It is especially useful with many correlated predictors.

```python
from sklearn.linear_model import Lasso, Ridge

for name, estimator in [
    ("Ridge", Ridge(alpha=1.0)),
    ("Lasso", Lasso(alpha=0.1, max_iter=100_000)),
]:
    pipe = Pipeline([("scaler", StandardScaler()), ("model", estimator)])
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    print(f"{name}: RMSE={mean_squared_error(y_test, pred) ** 0.5:.2f}")
```

### Hyperparameter search
```python
from sklearn.model_selection import GridSearchCV

param_grid = {"model__alpha": [0.01, 0.1, 1.0, 10.0]}
search = GridSearchCV(
    Pipeline([("scaler", StandardScaler()), ("model", Ridge())]),
    param_grid=param_grid,
    cv=3,
    scoring="neg_root_mean_squared_error",
)
search.fit(X_train, y_train)
print("Best alpha:", search.best_params_)
print("Best CV RMSE:", -search.best_score_)
```

### Feature importance
```python
from sklearn.inspection import permutation_importance

result = permutation_importance(pipeline, X_test, y_test, n_repeats=10, random_state=42)
importance = pd.Series(result.importances_mean, index=X.columns).sort_values(ascending=False)
print(importance)
```

Permutation importance works for any model and is usually more trustworthy than raw coefficients when predictors are correlated.

---

## 7. Polars and PyArrow inputs
Convert at the model boundary. Keep the data in Polars/PyArrow until you are ready to fit.

```python
import polars as pl
import pyarrow as pa

cars_pl = pl.from_pandas(cars)
cars_arrow = pa.Table.from_pandas(cars, preserve_index=False)

# Polars -> NumPy
X_pl = cars_pl.select(["hp", "wt", "qsec"]).to_numpy()
y_pl = cars_pl["mpg"].to_numpy()

model_pl = LinearRegression().fit(X_pl, y_pl)
print(model_pl.coef_)

# PyArrow -> pandas (for statsmodels, which expects pandas)
formula_df = cars_arrow.to_pandas()
model_arrow = smf.ols("mpg ~ hp + wt", data=formula_df).fit()
print(model_arrow.rsquared)
```

**Shape gotcha:** `y` must be one-dimensional for scikit-learn regression metrics. A Polars single-column `to_numpy()` returns shape `(n, 1)`. Use `.to_numpy().ravel()` or select the Series directly:

```python
y_1d = cars_pl["mpg"].to_numpy()          # shape (n,)
y_2d = cars_pl.select("mpg").to_numpy()  # shape (n, 1)
print(y_1d.shape, y_2d.shape)
```

`statsmodels` requires pandas; convert with `to_pandas()` and keep the conversion at the boundary.

---

## 8. R → Python modeling map
| Task | R | statsmodels | scikit-learn |
| --- | --- | --- | --- |
| Linear model | `lm(y ~ x, data)` | `smf.ols("y ~ x", data).fit()` | `LinearRegression().fit(X, y)` |
| Logistic | `glm(y ~ x, family = binomial)` | `smf.logit("y ~ x", data).fit()` | `LogisticRegression().fit(X, y)` |
| ANOVA | `aov()` | `smf.ols(...).fit()` + `anova_lm` | — |
| Robust SE | `lm_robust()` / `sandwich` | `fit(cov_type="HC3")` | — |
| Ridge/Lasso | `glmnet` | — | `Ridge()`, `Lasso()` |
| Cross-validation | `rsample` / `tidymodels` | — | `cross_val_score`, `GridSearchCV` |
| Predictions | `predict(model, newdata)` | `model.predict(new_data)` | `model.predict(X_new)` |
| Model summary | `summary(model)` | `model.summary()` | metrics / inspection |

---

## 9. Modeling in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Small/medium feature table | Pull a Polars/pandas extract, fit with statsmodels/sklearn |
| Large feature table | Aggregate/join in Spark; collect a training extract |
| Experiment tracking | Use MLflow in a Fabric notebook (`mlflow.log_metric`, `mlflow.log_model`) |
| Model registry | Register the model in the Fabric workspace, then score in a notebook or pipeline |
| Scheduled scoring | Fabric Data Pipeline → notebook → write predictions to Delta |
| Power BI | Read predictions from the gold Delta table; do not run Python models in the semantic model |

```python
# Guarded MLflow example; Fabric notebooks configure the tracking URI automatically.
try:
    import mlflow

    with mlflow.start_run():
        mlflow.log_param("model", "ridge")
        mlflow.log_metric("rmse", float(rmse))
        mlflow.sklearn.log_model(pipeline, "model")
    print("Logged to MLflow")
except Exception as exc:
    print(f"MLflow is optional outside Fabric: {exc}")
```

---

## 🏆 Challenge Exercise: The Model Showdown
Using a dataset with a numeric outcome and several predictors (the `diamonds` dataset from Seaborn is a good option if you have it cached):
1. Fit a **statsmodels** OLS model where `price` is explained by `carat`, `depth`, and `table`.
2. Identify which coefficients are significant at the 0.05 level.
3. Check VIF and the residual plots. Are the assumptions plausible?
4. Fit the same model with **scikit-learn** and report RMSE and R² on a 20% test set.
5. Fit a **Ridge** and a **Lasso** model inside a pipeline with scaling.
6. Use cross-validation to compare the models.
7. **Bonus:** Add an interaction term (`carat * depth`) to the statsmodels formula and compare adjusted R².
8. **Fabric bonus:** log the best model and its RMSE to MLflow in a Fabric notebook.

---

<!-- footer-nav:start -->
[⬅️ Previous: Interactive Plotly](../03_visualization/02_interactive_plotly.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Bayesian inference with PyMC ➡️](../06_bayesian/01_pymc_intro.md)
<!-- footer-nav:end -->
