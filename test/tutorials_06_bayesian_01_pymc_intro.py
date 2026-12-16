"""Auto-generated from tutorials/06_bayesian/01_pymc_intro.md. Do not edit by hand."""

# Source: tutorials/06_bayesian/01_pymc_intro.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 16
    (16, 'import numpy as np\nimport pandas as pd\nimport pymc as pm\nimport arviz as az\n\nRANDOM_SEED = 42\nnp.random.seed(RANDOM_SEED)\n\ncars = pd.DataFrame({\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0],\n})\n\nhp_data = cars["hp"].to_numpy()\nwt_data = cars["wt"].to_numpy()\ny_data = cars["mpg"].to_numpy()\n\nprint(cars)\nprint(az.__version__)'),
    # Block at source line 58
    (58, 'with pm.Model() as model:\n    # 1. Priors\n    alpha = pm.Normal("alpha", mu=20, sigma=10)\n    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)\n    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)\n    sigma = pm.HalfNormal("sigma", sigma=5)\n\n    # 2. Linear predictor (the "formula")\n    mu = alpha + beta_hp * hp_data + beta_wt * wt_data\n\n    # 3. Likelihood\n    y_obs = pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y_data)\n\n    # 4. Sample the posterior\n    trace = pm.sample(\n        draws=500,\n        tune=500,\n        chains=2,\n        target_accept=0.9,\n        random_seed=RANDOM_SEED,\n        progressbar=False,\n    )'),
    # Block at source line 90
    (90, 'with pm.Model() as prior_check:\n    alpha = pm.Normal("alpha", mu=20, sigma=10)\n    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)\n    sigma = pm.HalfNormal("sigma", sigma=5)\n    prior_samples = pm.sample_prior_predictive(draws=500, random_seed=RANDOM_SEED)\n\naz.plot_dist(prior_samples, group="prior", var_names=["alpha", "beta_hp", "sigma"])'),
    # Block at source line 105
    (105, 'summary = az.summary(\n    trace,\n    var_names=["alpha", "beta_hp", "beta_wt", "sigma"],\n    ci_prob=0.95,\n)\nprint(summary)\n\nprint("R-hat:", az.rhat(trace).dataset)\nprint("ESS:", az.ess(trace).dataset)'),
    # Block at source line 125
    (125, 'az.plot_trace(trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma"])\naz.plot_forest(trace, var_names=["beta_hp", "beta_wt"])'),
    # Block at source line 133
    (133, 'posterior = trace.posterior\n\n# Probability that the horsepower effect is negative\nprob_negative = (posterior["beta_hp"] < 0).mean().item()\nprint(f"P(beta_hp < 0 | data) = {prob_negative:.3f}")\n\n# Probability that the weight effect is negative\nprob_wt_negative = (posterior["beta_wt"] < 0).mean().item()\nprint(f"P(beta_wt < 0 | data) = {prob_wt_negative:.3f}")'),
    # Block at source line 150
    (150, 'with model:\n    pm.sample_posterior_predictive(\n        trace,\n        extend_inferencedata=True,\n        random_seed=RANDOM_SEED,\n        progressbar=False,\n    )\n\naz.plot_ppc_dist(trace, num_samples=100)'),
    # Block at source line 165
    (165, 'new_hp = 150\nnew_wt = 3.0\n\nwith model:\n    try:\n        pm.set_data({"hp_data": np.array([new_hp]), "wt_data": np.array([new_wt])})\n    except KeyError as exc:\n        print(f"set_data needs pm.Data(): {exc}")'),
    # Block at source line 178
    (178, 'with pm.Model() as predict_model:\n    hp = pm.Data("hp", hp_data)\n    wt = pm.Data("wt", wt_data)\n    y = pm.Data("y", y_data)\n\n    alpha = pm.Normal("alpha", mu=20, sigma=10)\n    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)\n    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)\n    sigma = pm.HalfNormal("sigma", sigma=5)\n\n    mu = alpha + beta_hp * hp + beta_wt * wt\n    pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y)\n\n    predict_trace = pm.sample(\n        draws=300, tune=300, chains=2, random_seed=RANDOM_SEED, progressbar=False\n    )\n\n    # Supply new predictors, and swap the observed outcome for a placeholder\n    # of the same length. The posterior predictive draw for y_obs does not use\n    # the placeholder value, only its shape.\n    pm.set_data(\n        {"hp": np.array([new_hp]), "wt": np.array([new_wt]), "y": np.array([0.0])}\n    )\n    predictions = pm.sample_posterior_predictive(\n        predict_trace, random_seed=RANDOM_SEED, progressbar=False\n    )\n\nprint(predictions.posterior_predictive["y_obs"].mean().item())'),
    # Block at source line 216
    (216, 'group_names = ["A", "B", "C"]\ngroup_idx = np.array([0, 1, 2, 0, 1, 2, 0, 1])\nx = np.array([1.0, 2.0, 1.5, 2.5, 3.0, 2.2, 1.8, 2.8])\ny = np.array([2.1, 4.0, 3.1, 5.2, 5.8, 4.5, 3.8, 5.5])\n\nwith pm.Model(coords={"group": group_names}) as hierarchical_model:\n    # Hyper-priors\n    mu_a = pm.Normal("mu_a", mu=0, sigma=10)\n    sigma_a = pm.HalfNormal("sigma_a", sigma=2)\n\n    # Group-level intercepts (random effects)\n    a = pm.Normal("a", mu=mu_a, sigma=sigma_a, dims="group")\n\n    beta = pm.Normal("beta", mu=0, sigma=2)\n    sigma = pm.HalfNormal("sigma", sigma=2)\n\n    mu = a[group_idx] + beta * x\n    y_obs = pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y)\n\n    hierarchical_trace = pm.sample(\n        draws=400, tune=400, chains=2, random_seed=RANDOM_SEED, progressbar=False\n    )\n\nprint(az.summary(hierarchical_trace, var_names=["mu_a", "sigma_a", "a", "beta", "sigma"]))\naz.plot_forest(hierarchical_trace, var_names=["a"], combined=True)'),
    # Block at source line 260
    (260, '# Compare the simple model with an intercept-only model\nwith pm.Model() as intercept_only:\n    alpha = pm.Normal("alpha", mu=20, sigma=10)\n    sigma = pm.HalfNormal("sigma", sigma=5)\n    pm.Normal("y_obs", mu=alpha, sigma=sigma, observed=y_data)\n    intercept_trace = pm.sample(\n        draws=300, tune=300, chains=2, random_seed=RANDOM_SEED, progressbar=False\n    )\n\n# LOO needs the pointwise log likelihood for each model.\npm.compute_log_likelihood(trace, model=model, progressbar=False)\npm.compute_log_likelihood(intercept_trace, model=intercept_only, progressbar=False)\n\ncomparison = az.compare({"full": trace, "intercept_only": intercept_trace})\nprint(comparison)'),
    # Block at source line 292
    (292, 'with pm.Model() as robust_model:\n    alpha = pm.Normal("alpha", mu=20, sigma=10)\n    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)\n    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)\n    sigma = pm.HalfNormal("sigma", sigma=5)\n    nu = pm.Exponential("nu", lam=1 / 10)\n\n    mu = alpha + beta_hp * hp_data + beta_wt * wt_data\n    pm.StudentT("y_obs", nu=nu, mu=mu, sigma=sigma, observed=y_data)\n\n    robust_trace = pm.sample(\n        draws=400, tune=400, chains=2,\n        target_accept=0.9,\n        random_seed=RANDOM_SEED,\n        progressbar=False,\n    )\n\nprint(az.summary(robust_trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma", "nu"]))'),
    # Block at source line 344
    (344, '# Persist a compact posterior summary for downstream reporting\nsummary = az.summary(trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma"], ci_prob=0.95)\nsummary.reset_index().rename(columns={"index": "parameter"})'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
