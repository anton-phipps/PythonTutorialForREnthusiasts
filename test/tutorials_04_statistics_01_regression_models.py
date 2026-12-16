"""Auto-generated from tutorials/04_statistics/01_regression_models.md. Do not edit by hand."""

# Source: tutorials/04_statistics/01_regression_models.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 18
    (18, 'import numpy as np\nimport pandas as pd\nimport statsmodels.api as sm\nimport statsmodels.formula.api as smf\n\ncars = pd.DataFrame({\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo", "subaru", "nissan", "hyundai", "tesla"],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130, 148, 92, 87, 283],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01, 3.22, 2.76, 2.51, 4.10],\n    "qsec": [16.46, 17.02, 15.84, 18.61, 19.44, 17.02, 15.50, 15.41, 16.10, 17.80, 17.20, 14.90],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0, 20.0, 23.0, 24.0, 12.0],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden", "Japan", "Japan", "Korea", "USA"],\n})\ncars'),
    # Block at source line 40
    (40, 'model = smf.ols(formula="mpg ~ hp + wt", data=cars).fit()\nprint(model.summary())'),
    # Block at source line 57
    (57, 'print("Coefficients:")\nprint(model.params)\n\nprint("\\nConfidence intervals:")\nprint(model.conf_int())\n\nprint(f"\\nR-squared: {model.rsquared:.3f}")\nprint(f"Adjusted R-squared: {model.rsquared_adj:.3f}")\nprint(f"AIC: {model.aic:.1f}")'),
    # Block at source line 70
    (70, 'new_cars = pd.DataFrame({\n    "hp": [100, 200],\n    "wt": [2.5, 3.5],\n})\n\npred = model.get_prediction(new_cars).summary_frame(alpha=0.05)\nprint(pred)'),
    # Block at source line 83
    (83, 'categorical_model = smf.ols(\n    formula="mpg ~ hp + wt + C(origin)",\n    data=cars,\n).fit()\nprint(categorical_model.params)\n\ninteraction_model = smf.ols(\n    formula="mpg ~ hp * wt",\n    data=cars,\n).fit()\nprint(interaction_model.params)'),
    # Block at source line 100
    (100, 'log_model = smf.ols(formula="np.log(mpg) ~ hp + wt", data=cars).fit()\nprint(log_model.params)'),
    # Block at source line 107
    (107, 'inline_model = smf.ols(formula="mpg ~ hp + I(wt ** 2)", data=cars).fit()\nprint(inline_model.params)'),
    # Block at source line 113
    (113, 'robust = smf.ols(formula="mpg ~ hp + wt", data=cars).fit(cov_type="HC3")\nprint(robust.summary())'),
    # Block at source line 125
    (125, 'import matplotlib\nmatplotlib.use("Agg")\nimport matplotlib.pyplot as plt\nfrom statsmodels.stats.diagnostic import het_breuschpagan\nfrom statsmodels.stats.outliers_influence import variance_inflation_factor\nfrom statsmodels.stats.stattools import durbin_watson\n\nresiduals = model.resid\nfitted = model.fittedvalues\n\nprint(f"Durbin-Watson: {durbin_watson(residuals):.2f}")\nprint(f"Breusch-Pagan p-value: {het_breuschpagan(residuals, model.model.exog)[1]:.4f}")\n\n# Variance inflation factors\nX = sm.add_constant(cars[["hp", "wt"]])\nvif = pd.DataFrame({\n    "variable": X.columns,\n    "VIF": [variance_inflation_factor(X.values, i) for i in range(X.shape[1])],\n})\nprint(vif)\n\n# Residual plots\nfig, axes = plt.subplots(1, 2, figsize=(10, 4))\naxes[0].scatter(fitted, residuals, alpha=0.8)\naxes[0].axhline(0, color="red", linestyle="--")\naxes[0].set_xlabel("Fitted values")\naxes[0].set_ylabel("Residuals")\naxes[0].set_title("Residuals vs. fitted")\n\nsm.qqplot(residuals, line="45", ax=axes[1])\naxes[1].set_title("Normal Q-Q")\n\nfig.tight_layout()\nplt.show()\nplt.close(fig)'),
    # Block at source line 172
    (172, '# Cook\'s distance\ninfluence = model.get_influence()\ncooks = influence.cooks_distance[0]\nprint("Top Cook\'s distances:", np.sort(cooks)[-3:])'),
    # Block at source line 182
    (182, 'cars["high_mpg"] = (cars["mpg"] >= 20).astype(int)\n\nlogit_model = smf.logit(formula="high_mpg ~ hp + wt", data=cars).fit(disp=False)\nprint(logit_model.summary())\n\n# Odds ratios\nodds_ratios = np.exp(logit_model.params)\nprint(odds_ratios)'),
    # Block at source line 203
    (203, 'glm_model = smf.glm(\n    formula="high_mpg ~ hp + wt",\n    data=cars,\n    family=sm.families.Binomial(),\n).fit()\nprint(glm_model.params)'),
    # Block at source line 217
    (217, 'from sklearn.model_selection import train_test_split\n\nX = cars[["hp", "wt", "qsec"]]\ny = cars["mpg"]\n\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.25, random_state=42\n)\n\nprint(X_train.shape, X_test.shape)'),
    # Block at source line 233
    (233, 'from sklearn.pipeline import Pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LinearRegression\n\npipeline = Pipeline([\n    ("scaler", StandardScaler()),\n    ("model", LinearRegression()),\n])\n\npipeline.fit(X_train, y_train)\ny_pred = pipeline.predict(X_test)'),
    # Block at source line 248
    (248, 'from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score\n\nrmse = mean_squared_error(y_test, y_pred) ** 0.5\n\nprint(f"RMSE: {rmse:.2f}")\nprint(f"MAE:  {mean_absolute_error(y_test, y_pred):.2f}")\nprint(f"R2:   {r2_score(y_test, y_pred):.3f}")'),
    # Block at source line 260
    (260, 'from sklearn.metrics import accuracy_score, classification_report, confusion_matrix\n\n# Example: predict high_mpg with a classifier\nfrom sklearn.linear_model import LogisticRegression\n\nclf = LogisticRegression(max_iter=1000)\nclf.fit(X_train, (y_train >= 20).astype(int))\npred_class = clf.predict(X_test)\n\nprint(confusion_matrix((y_test >= 20).astype(int), pred_class))\nprint(classification_report((y_test >= 20).astype(int), pred_class, zero_division=0))'),
    # Block at source line 277
    (277, 'from sklearn.model_selection import KFold, cross_val_score\n\ncv = KFold(n_splits=3, shuffle=True, random_state=42)\nscores = cross_val_score(pipeline, X, y, cv=cv, scoring="neg_root_mean_squared_error")\nprint("Fold RMSEs:", (-scores).round(2))\nprint(f"Mean RMSE: {(-scores).mean():.2f}")'),
    # Block at source line 293
    (293, 'from sklearn.linear_model import Lasso, Ridge\n\nfor name, estimator in [\n    ("Ridge", Ridge(alpha=1.0)),\n    ("Lasso", Lasso(alpha=0.1, max_iter=100_000)),\n]:\n    pipe = Pipeline([("scaler", StandardScaler()), ("model", estimator)])\n    pipe.fit(X_train, y_train)\n    pred = pipe.predict(X_test)\n    print(f"{name}: RMSE={mean_squared_error(y_test, pred) ** 0.5:.2f}")'),
    # Block at source line 307
    (307, 'from sklearn.model_selection import GridSearchCV\n\nparam_grid = {"model__alpha": [0.01, 0.1, 1.0, 10.0]}\nsearch = GridSearchCV(\n    Pipeline([("scaler", StandardScaler()), ("model", Ridge())]),\n    param_grid=param_grid,\n    cv=3,\n    scoring="neg_root_mean_squared_error",\n)\nsearch.fit(X_train, y_train)\nprint("Best alpha:", search.best_params_)\nprint("Best CV RMSE:", -search.best_score_)'),
    # Block at source line 323
    (323, 'from sklearn.inspection import permutation_importance\n\nresult = permutation_importance(pipeline, X_test, y_test, n_repeats=10, random_state=42)\nimportance = pd.Series(result.importances_mean, index=X.columns).sort_values(ascending=False)\nprint(importance)'),
    # Block at source line 338
    (338, 'import polars as pl\nimport pyarrow as pa\n\ncars_pl = pl.from_pandas(cars)\ncars_arrow = pa.Table.from_pandas(cars, preserve_index=False)\n\n# Polars -> NumPy\nX_pl = cars_pl.select(["hp", "wt", "qsec"]).to_numpy()\ny_pl = cars_pl["mpg"].to_numpy()\n\nmodel_pl = LinearRegression().fit(X_pl, y_pl)\nprint(model_pl.coef_)\n\n# PyArrow -> pandas (for statsmodels, which expects pandas)\nformula_df = cars_arrow.to_pandas()\nmodel_arrow = smf.ols("mpg ~ hp + wt", data=formula_df).fit()\nprint(model_arrow.rsquared)'),
    # Block at source line 360
    (360, 'y_1d = cars_pl["mpg"].to_numpy()          # shape (n,)\ny_2d = cars_pl.select("mpg").to_numpy()  # shape (n, 1)\nprint(y_1d.shape, y_2d.shape)'),
    # Block at source line 394
    (394, '# Guarded MLflow example; Fabric notebooks configure the tracking URI automatically.\ntry:\n    import mlflow\n\n    with mlflow.start_run():\n        mlflow.log_param("model", "ridge")\n        mlflow.log_metric("rmse", float(rmse))\n        mlflow.sklearn.log_model(pipeline, "model")\n    print("Logged to MLflow")\nexcept Exception as exc:\n    print(f"MLflow is optional outside Fabric: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
