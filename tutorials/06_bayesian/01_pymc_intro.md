# Lesson 11: Bayesian Inference with PyMC

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 4: Statistics and Bayesian Modeling](../README.md#part-4-statistics-and-bayesian-modeling) › **Lesson 11 of 26**

[⬅️ Previous: Statistical modeling](../04_statistics/01_regression_models.md) · [Next: Supervised learning & pipelines ➡️](../07_ml_deep_learning/01_supervised_learning.md)

---
<!-- nav:end -->

## Overview
For R users coming from `brms` or `rstan`, **PyMC** is the primary Bayesian modeling library in Python. The mental model is different from `brms`:

- `brms` takes a formula (`y ~ x`) and generates Stan code.
- PyMC asks you to write the **generative process** directly: priors, a linear predictor, and a likelihood.

That is more explicit, but it also gives you full control over non-standard models.

> **Fabric note:** PyMC runs on the CPU of a single node. Use Spark/pandas/Polars for data preparation, then sample on a manageable extract. Pin the PyMC and PyTensor versions in a Fabric Environment for reproducibility.

---

## 1. Setup and data
```python
import numpy as np
import pandas as pd
import pymc as pm
import arviz as az

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

cars = pd.DataFrame({
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0],
})

hp_data = cars["hp"].to_numpy()
wt_data = cars["wt"].to_numpy()
y_data = cars["mpg"].to_numpy()

print(cars)
print(az.__version__)
```

### The Bayesian workflow
1. **Specify** priors and a likelihood.
2. **Condition** on data (sample the posterior).
3. **Check** diagnostics (R-hat, ESS, divergences, trace plots).
4. **Critique** the model with posterior predictive checks.
5. **Iterate** or compare models.

Skipping steps 3–4 is the most common mistake.

---

## 2. A simple linear regression
**R (brms):**
```r
library(brms)
model <- brm(mpg ~ hp + wt, data = cars, family = gaussian())
```

**Python (PyMC):**
```python
with pm.Model() as model:
    # 1. Priors
    alpha = pm.Normal("alpha", mu=20, sigma=10)
    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)
    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)
    sigma = pm.HalfNormal("sigma", sigma=5)

    # 2. Linear predictor (the "formula")
    mu = alpha + beta_hp * hp_data + beta_wt * wt_data

    # 3. Likelihood
    y_obs = pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y_data)

    # 4. Sample the posterior
    trace = pm.sample(
        draws=500,
        tune=500,
        chains=2,
        target_accept=0.9,
        random_seed=RANDOM_SEED,
        progressbar=False,
    )
```

### Why these priors?
- `alpha` is the expected MPG at `hp = 0` and `wt = 0`. That is an extrapolation, so the prior is wide.
- `beta_hp` is the change in MPG per horsepower. A normal prior centered at 0 with SD 0.05 is weakly informative.
- `sigma` must be positive, so a half-normal is appropriate.

Priors are **not** arbitrary. Plot them before sampling:

```python
with pm.Model() as prior_check:
    alpha = pm.Normal("alpha", mu=20, sigma=10)
    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)
    sigma = pm.HalfNormal("sigma", sigma=5)
    prior_samples = pm.sample_prior_predictive(draws=500, random_seed=RANDOM_SEED)

az.plot_dist(prior_samples, group="prior", var_names=["alpha", "beta_hp", "sigma"])
```

If the prior puts most of its mass on impossible values, fix it before you look at the data.

---

## 3. Diagnostics with ArviZ
```python
summary = az.summary(
    trace,
    var_names=["alpha", "beta_hp", "beta_wt", "sigma"],
    ci_prob=0.95,
)
print(summary)

print("R-hat:", az.rhat(trace).dataset)
print("ESS:", az.ess(trace).dataset)
```

| Diagnostic | Good sign | What it means |
| --- | --- | --- |
| R-hat | < 1.01 | Chains agree |
| Bulk/Tail ESS | > 400 | Enough effective samples |
| Divergences | 0 | Geometry was explored successfully |
| Trace plot | "Fuzzy caterpillar" | Chains mix and stationarity looks plausible |
| Energy plot | Overlapping histograms | No strong sampler pathology |

```python
az.plot_trace(trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma"])
az.plot_forest(trace, var_names=["beta_hp", "beta_wt"])
```

### Posterior probabilities
A Bayesian model gives you a distribution, not just a point estimate.

```python
posterior = trace.posterior

# Probability that the horsepower effect is negative
prob_negative = (posterior["beta_hp"] < 0).mean().item()
print(f"P(beta_hp < 0 | data) = {prob_negative:.3f}")

# Probability that the weight effect is negative
prob_wt_negative = (posterior["beta_wt"] < 0).mean().item()
print(f"P(beta_wt < 0 | data) = {prob_wt_negative:.3f}")
```

---

## 4. Posterior predictive checks
A posterior predictive check asks: **could the fitted model have generated data like the data we observed?**

```python
with model:
    pm.sample_posterior_predictive(
        trace,
        extend_inferencedata=True,
        random_seed=RANDOM_SEED,
        progressbar=False,
    )

az.plot_ppc_dist(trace, num_samples=100)
```

Look for systematic mismatches: skew, outliers, or a different spread than the observed data. A model can have great R-hat and still fit poorly.

### Predicting a new observation
```python
new_hp = 150
new_wt = 3.0

with model:
    try:
        pm.set_data({"hp_data": np.array([new_hp]), "wt_data": np.array([new_wt])})
    except KeyError as exc:
        print(f"set_data needs pm.Data(): {exc}")
```

A cleaner approach is to use `pm.Data` for the predictors when you build the model:

```python
with pm.Model() as predict_model:
    hp = pm.Data("hp", hp_data)
    wt = pm.Data("wt", wt_data)
    y = pm.Data("y", y_data)

    alpha = pm.Normal("alpha", mu=20, sigma=10)
    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)
    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)
    sigma = pm.HalfNormal("sigma", sigma=5)

    mu = alpha + beta_hp * hp + beta_wt * wt
    pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y)

    predict_trace = pm.sample(
        draws=300, tune=300, chains=2, random_seed=RANDOM_SEED, progressbar=False
    )

    # Supply new predictors, and swap the observed outcome for a placeholder
    # of the same length. The posterior predictive draw for y_obs does not use
    # the placeholder value, only its shape.
    pm.set_data(
        {"hp": np.array([new_hp]), "wt": np.array([new_wt]), "y": np.array([0.0])}
    )
    predictions = pm.sample_posterior_predictive(
        predict_trace, random_seed=RANDOM_SEED, progressbar=False
    )

print(predictions.posterior_predictive["y_obs"].mean().item())
```

`pm.Data` is the recommended way to make a model reusable for new data.

---

## 5. Hierarchical models
Hierarchical (multilevel) models are one of the main reasons to use Bayesian methods. In `brms`, a random intercept is written `(1 | group)`. In PyMC, use **coords** and **dims**.

```python
group_names = ["A", "B", "C"]
group_idx = np.array([0, 1, 2, 0, 1, 2, 0, 1])
x = np.array([1.0, 2.0, 1.5, 2.5, 3.0, 2.2, 1.8, 2.8])
y = np.array([2.1, 4.0, 3.1, 5.2, 5.8, 4.5, 3.8, 5.5])

with pm.Model(coords={"group": group_names}) as hierarchical_model:
    # Hyper-priors
    mu_a = pm.Normal("mu_a", mu=0, sigma=10)
    sigma_a = pm.HalfNormal("sigma_a", sigma=2)

    # Group-level intercepts (random effects)
    a = pm.Normal("a", mu=mu_a, sigma=sigma_a, dims="group")

    beta = pm.Normal("beta", mu=0, sigma=2)
    sigma = pm.HalfNormal("sigma", sigma=2)

    mu = a[group_idx] + beta * x
    y_obs = pm.Normal("y_obs", mu=mu, sigma=sigma, observed=y)

    hierarchical_trace = pm.sample(
        draws=400, tune=400, chains=2, random_seed=RANDOM_SEED, progressbar=False
    )

print(az.summary(hierarchical_trace, var_names=["mu_a", "sigma_a", "a", "beta", "sigma"]))
az.plot_forest(hierarchical_trace, var_names=["a"], combined=True)
```

### Partial pooling
The hyper-prior on `a` pulls group estimates toward the overall mean. This is **partial pooling**:

| Approach | Model | Behavior |
| --- | --- | --- |
| No pooling | Separate intercept per group, no shared prior | Groups are independent; small groups are noisy |
| Complete pooling | One intercept for all groups | Ignores group differences |
| Partial pooling | Group intercepts share a hyper-prior | Small groups borrow strength |

This is exactly what `(1 | group)` does in `brms`, but PyMC makes the mechanism visible.

---

## 6. Model comparison
Use **LOO** (leave-one-out cross-validation) to compare models, not just R². Compute the pointwise log likelihood first so that ArviZ can calculate LOO.

```python
# Compare the simple model with an intercept-only model
with pm.Model() as intercept_only:
    alpha = pm.Normal("alpha", mu=20, sigma=10)
    sigma = pm.HalfNormal("sigma", sigma=5)
    pm.Normal("y_obs", mu=alpha, sigma=sigma, observed=y_data)
    intercept_trace = pm.sample(
        draws=300, tune=300, chains=2, random_seed=RANDOM_SEED, progressbar=False
    )

# LOO needs the pointwise log likelihood for each model.
pm.compute_log_likelihood(trace, model=model, progressbar=False)
pm.compute_log_likelihood(intercept_trace, model=intercept_only, progressbar=False)

comparison = az.compare({"full": trace, "intercept_only": intercept_trace})
print(comparison)
```

`az.compare()` reports the ELPD difference and its standard error. A difference smaller than the SE is not meaningful.

---

## 7. Priors for common models
| Model | R (brms) | PyMC likelihood |
| --- | --- | --- |
| Gaussian regression | `family = gaussian()` | `pm.Normal("y", mu=mu, sigma=sigma, observed=y)` |
| Logistic regression | `family = bernoulli()` | `pm.Bernoulli("y", p=pm.math.sigmoid(mu), observed=y)` |
| Poisson counts | `family = poisson()` | `pm.Poisson("y", mu=pm.math.exp(mu), observed=y)` |
| Robust regression | `family = student()` | `pm.StudentT("y", nu=nu, mu=mu, sigma=sigma, observed=y)` |
| Negative binomial | `family = negbinomial()` | `pm.NegativeBinomial("y", mu=..., alpha=..., observed=y)` |

### Robust regression
```python
with pm.Model() as robust_model:
    alpha = pm.Normal("alpha", mu=20, sigma=10)
    beta_hp = pm.Normal("beta_hp", mu=0, sigma=0.05)
    beta_wt = pm.Normal("beta_wt", mu=0, sigma=5)
    sigma = pm.HalfNormal("sigma", sigma=5)
    nu = pm.Exponential("nu", lam=1 / 10)

    mu = alpha + beta_hp * hp_data + beta_wt * wt_data
    pm.StudentT("y_obs", nu=nu, mu=mu, sigma=sigma, observed=y_data)

    robust_trace = pm.sample(
        draws=400, tune=400, chains=2,
        target_accept=0.9,
        random_seed=RANDOM_SEED,
        progressbar=False,
    )

print(az.summary(robust_trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma", "nu"]))
```

Student-T likelihoods are less sensitive to outliers than a Gaussian likelihood.

---

## 8. R (brms/Stan) → PyMC map
| Concept | R (brms/Stan) | PyMC/ArviZ |
| --- | --- | --- |
| Formula | `y ~ x` | Explicit `mu = alpha + beta * x` |
| Family | `family = gaussian()` | `pm.Normal(...)` |
| Chains | `chains = 4` | `chains=4` |
| Iterations | `iter = 2000` | `draws=2000` |
| Warmup | `warmup = 1000` | `tune=1000` |
| Posterior object | `brmsfit` | `InferenceData` |
| Summary | `summary(model)` | `az.summary(trace)` |
| Trace plot | `plot(model)` | `az.plot_trace(trace)` |
| Posterior predictive | `pp_check(model)` | `az.plot_ppc_dist(trace)` |
| LOO | `loo(model)` | `az.loo(trace)`, `az.compare(...)` |
| Random intercept | `(1 | group)` | `pm.Normal(..., dims="group")` |

---

## 9. Bayesian modeling in Microsoft Fabric
| Concern | Recommendation |
| --- | --- |
| Data size | Sample from a manageable extract; MCMC does not scale to billions of rows |
| Compute | CPU-bound; choose a node size with enough cores for parallel chains |
| Package versions | Pin `pymc`, `pytensor`, and `arviz` in a Fabric Environment |
| Reproducibility | Set `random_seed`; record the model code and data snapshot |
| Storage | Write posterior summaries and predictions to Delta; keep the trace in the notebook/MLflow artifacts |
| Power BI | Expose posterior means/HDIs or predictions in a gold table; do not run MCMC in a semantic model |

```python
# Persist a compact posterior summary for downstream reporting
summary = az.summary(trace, var_names=["alpha", "beta_hp", "beta_wt", "sigma"], ci_prob=0.95)
summary.reset_index().rename(columns={"index": "parameter"})
```

---

## 🏆 Challenge Exercise: The Robust Model
1. Build the simple linear regression from Section 2.
2. Change the likelihood from `pm.Normal` to `pm.StudentT`.
3. Put a prior on the degrees of freedom `nu` (for example, `pm.Exponential("nu", 1/10)`).
4. Compare the Gaussian and Student-T models with `az.compare`.
5. Run a posterior predictive check with `az.plot_ppc_dist`.
6. **Discussion:** Why would an analyst choose a Student-T over a Normal distribution? (Hint: outliers and heavy tails.)
7. **Fabric bonus:** write the posterior summary to a Delta table in the Lakehouse and build a small Power BI report from it.

---

<!-- footer-nav:start -->
[⬅️ Previous: Statistical modeling](../04_statistics/01_regression_models.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Supervised learning & pipelines ➡️](../07_ml_deep_learning/01_supervised_learning.md)
<!-- footer-nav:end -->
