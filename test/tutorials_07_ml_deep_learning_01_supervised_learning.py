"""Auto-generated from tutorials/07_ml_deep_learning/01_supervised_learning.md. Do not edit by hand."""

# Source: tutorials/07_ml_deep_learning/01_supervised_learning.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 27
    (27, 'import numpy as np\nimport pandas as pd\n\nfrom sklearn.datasets import load_diabetes\nfrom sklearn.model_selection import train_test_split\n\ndiabetes = load_diabetes(as_frame=True)\ndf = diabetes.frame\n\nprint(df.shape)\nprint(df.head())\nprint(df["target"].describe())'),
    # Block at source line 53
    (53, 'X = df.drop(columns="target")\ny = df["target"]\n\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.2, random_state=42\n)\n\nprint(X_train.shape, X_test.shape, y_train.shape, y_test.shape)'),
    # Block at source line 66
    (66, 'from sklearn.pipeline import Pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LinearRegression\n\nbaseline = Pipeline([\n    ("scaler", StandardScaler()),\n    ("model", LinearRegression()),\n])\n\nbaseline.fit(X_train, y_train)\npred = baseline.predict(X_test)'),
    # Block at source line 83
    (83, 'from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score\n\nrmse = mean_squared_error(y_test, pred) ** 0.5\n\nprint(f"RMSE: {rmse:.2f}")\nprint(f"MAE:  {mean_absolute_error(y_test, pred):.2f}")\nprint(f"R2:   {r2_score(y_test, pred):.3f}")'),
    # Block at source line 105
    (105, 'from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor\nfrom sklearn.linear_model import Ridge\n\nmodels = {\n    "linear": LinearRegression(),\n    "ridge": Ridge(alpha=1.0),\n    "random_forest": RandomForestRegressor(n_estimators=300, random_state=42),\n    "hist_gradient_boosting": HistGradientBoostingRegressor(random_state=42),\n}\n\nresults = {}\n\nfor name, estimator in models.items():\n    pipe = Pipeline([\n        ("scaler", StandardScaler()),\n        ("model", estimator),\n    ])\n    pipe.fit(X_train, y_train)\n    model_pred = pipe.predict(X_test)\n\n    results[name] = {\n        "rmse": mean_squared_error(y_test, model_pred) ** 0.5,\n        "mae": mean_absolute_error(y_test, model_pred),\n        "r2": r2_score(y_test, model_pred),\n    }\n\npd.DataFrame(results).T.sort_values("rmse")'),
    # Block at source line 140
    (140, 'try:\n    from xgboost import XGBRegressor\n\n    xgb_pipe = Pipeline([\n        ("model", XGBRegressor(\n            n_estimators=300,\n            learning_rate=0.05,\n            max_depth=3,\n            subsample=0.8,\n            colsample_bytree=0.8,\n            random_state=42,\n        )),\n    ])\n    xgb_pipe.fit(X_train, y_train)\n    xgb_pred = xgb_pipe.predict(X_test)\n    print(f"XGBoost RMSE: {mean_squared_error(y_test, xgb_pred) ** 0.5:.2f}")\nexcept ImportError:\n    print("XGBoost is optional; install it with \'uv add xgboost\'.")'),
    # Block at source line 166
    (166, 'from sklearn.model_selection import KFold, cross_validate\n\ncv = KFold(n_splits=5, shuffle=True, random_state=42)\n\ncv_results = cross_validate(\n    baseline,\n    X,\n    y,\n    cv=cv,\n    scoring=["neg_root_mean_squared_error", "neg_mean_absolute_error", "r2"],\n    return_train_score=True,\n)\n\nsummary = pd.DataFrame({\n    "test_rmse": -cv_results["test_neg_root_mean_squared_error"],\n    "train_rmse": -cv_results["train_neg_root_mean_squared_error"],\n    "test_r2": cv_results["test_r2"],\n})\nprint(summary)\nprint(f"Mean test RMSE: {summary[\'test_rmse\'].mean():.2f}")'),
    # Block at source line 192
    (192, 'from sklearn.model_selection import GridSearchCV\n\nparam_grid = {\n    "model__n_estimators": [100, 300],\n    "model__max_depth": [None, 5, 10],\n    "model__min_samples_leaf": [1, 3],\n}\n\nsearch = GridSearchCV(\n    Pipeline([\n        ("scaler", StandardScaler()),\n        ("model", RandomForestRegressor(random_state=42)),\n    ]),\n    param_grid=param_grid,\n    cv=3,\n    scoring="neg_root_mean_squared_error",\n    n_jobs=-1,\n)\n\nsearch.fit(X_train, y_train)\nprint("Best params:", search.best_params_)\nprint(f"Best CV RMSE: {-search.best_score_:.2f}")'),
    # Block at source line 223
    (223, 'forest = Pipeline([\n    ("model", RandomForestRegressor(n_estimators=300, random_state=42)),\n])\nforest.fit(X_train, y_train)\n\nimportance = pd.Series(\n    forest.named_steps["model"].feature_importances_,\n    index=X.columns,\n).sort_values(ascending=False)\n\nprint(importance)'),
    # Block at source line 238
    (238, 'from sklearn.inspection import permutation_importance\n\nperm = permutation_importance(\n    forest,\n    X_test,\n    y_test,\n    n_repeats=10,\n    random_state=42,\n    scoring="neg_root_mean_squared_error",\n)\n\nperm_series = pd.Series(perm.importances_mean, index=X.columns).sort_values(ascending=False)\nprint(perm_series)'),
    # Block at source line 264
    (264, 'from sklearn.datasets import load_iris\nfrom sklearn.compose import ColumnTransformer\nfrom sklearn.preprocessing import OneHotEncoder\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.metrics import classification_report, confusion_matrix\n\niris = load_iris(as_frame=True).frame\niris["petal_band"] = pd.cut(\n    iris["petal length (cm)"],\n    bins=[0, 2, 5, 10],\n    labels=["small", "medium", "large"],\n)\n\nX_iris = iris.drop(columns="target")\ny_iris = iris["target"]\n\nnumeric_features = [\n    "sepal length (cm)",\n    "sepal width (cm)",\n    "petal length (cm)",\n    "petal width (cm)",\n]\ncategorical_features = ["petal_band"]\n\npreprocess = ColumnTransformer([\n    ("num", StandardScaler(), numeric_features),\n    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),\n])\n\nclassifier = Pipeline([\n    ("preprocess", preprocess),\n    ("model", LogisticRegression(max_iter=1000)),\n])\n\nX_train_c, X_test_c, y_train_c, y_test_c = train_test_split(\n    X_iris, y_iris, test_size=0.2, random_state=42, stratify=y_iris\n)\n\nclassifier.fit(X_train_c, y_train_c)\npred_c = classifier.predict(X_test_c)\n\nprint(confusion_matrix(y_test_c, pred_c))\nprint(classification_report(y_test_c, pred_c))'),
    # Block at source line 311
    (311, 'preprocess.set_output(transform="pandas")\npreprocess.fit(X_train_c, y_train_c)\nprint(preprocess.get_feature_names_out())'),
    # Block at source line 327
    (327, 'from sklearn.metrics import roc_auc_score\n\n# Binary example: is the flower virginica?\nbinary_y = (y_iris == 2).astype(int)\nX_train_b, X_test_b, y_train_b, y_test_b = train_test_split(\n    X_iris, binary_y, test_size=0.2, random_state=42, stratify=binary_y\n)\n\nbinary_clf = Pipeline([\n    ("preprocess", ColumnTransformer([\n        ("num", StandardScaler(), numeric_features),\n        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),\n    ])),\n    ("model", LogisticRegression(max_iter=1000, class_weight="balanced")),\n])\nbinary_clf.fit(X_train_b, y_train_b)\nscores = binary_clf.predict_proba(X_test_b)[:, 1]\nprint(f"ROC AUC: {roc_auc_score(y_test_b, scores):.3f}")'),
    # Block at source line 353
    (353, 'import polars as pl\nimport pyarrow as pa\n\ndf_pl = pl.from_pandas(df)\ndf_arrow = pa.Table.from_pandas(df, preserve_index=False)\n\nX_pl = df_pl.select(["bmi", "bp", "s1"]).to_numpy()\ny_pl = df_pl["target"].to_numpy()          # 1-D\n\nmodel_pl = LinearRegression().fit(X_pl, y_pl)\nprint(model_pl.coef_)\n\n# PyArrow -> pandas for a named-feature pipeline\ndf_from_arrow = df_arrow.to_pandas()\nX_arrow = df_from_arrow.drop(columns="target")\ny_arrow = df_from_arrow["target"]\n\narrow_model = LinearRegression().fit(X_arrow[["bmi", "bp", "s1"]], y_arrow)\nprint(arrow_model.coef_)'),
    # Block at source line 380
    (380, 'import joblib\nfrom pathlib import Path\nimport tempfile\n\ntmp = Path(tempfile.mkdtemp())\nmodel_path = tmp / "diabetes_pipeline.joblib"\n\njoblib.dump(baseline, model_path)\nloaded = joblib.load(model_path)\n\nprint(loaded.predict(X_test.head()))'),
    # Block at source line 436
    (436, '# Guarded MLflow logging pattern for a Fabric notebook\ntry:\n    import mlflow\n\n    with mlflow.start_run(run_name="diabetes-baseline"):\n        mlflow.log_params({"model": "linear", "test_size": 0.2})\n        mlflow.log_metric("rmse", float(rmse))\n        mlflow.sklearn.log_model(baseline, "model")\n    print("Logged to MLflow")\nexcept Exception as exc:\n    print(f"MLflow is optional outside Fabric: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
