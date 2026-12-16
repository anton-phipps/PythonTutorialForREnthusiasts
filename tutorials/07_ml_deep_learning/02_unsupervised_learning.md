# Lesson 13: Unsupervised Learning — Clustering & PCA

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 5: Machine Learning and Deep Learning](../README.md#part-5-machine-learning-and-deep-learning) › **Lesson 13 of 26**

[⬅️ Previous: Supervised learning & pipelines](01_supervised_learning.md) · [Next: Deep learning with PyTorch ➡️](03_pytorch_neural_networks.md)

---
<!-- nav:end -->

## Overview
Unsupervised learning finds structure without a target variable. R users typically reach for:

- `kmeans()`, `hclust()`, `dbscan::dbscan()` for clustering;
- `prcomp()` for PCA;
- `Rtsne::Rtsne()` or `umap::umap()` for embedding.

Python's **scikit-learn** provides consistent implementations of all of these. The workflow is always:

1. Select numeric features.
2. Scale them.
3. Fit the algorithm.
4. Evaluate and visualize.
5. Interpret cautiously.

> **Fabric note:** scikit-learn is single-node. For large datasets, reduce dimensions/aggregate in Spark or Polars first, then cluster a sample or a feature table.

---

## 1. Setup with the Iris dataset
```python
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler

iris = load_iris(as_frame=True).frame
feature_cols = [
    "sepal length (cm)",
    "sepal width (cm)",
    "petal length (cm)",
    "petal width (cm)",
]

X = iris[feature_cols]
y_true = iris["target"]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print(X.head())
print(X_scaled[:3])
```

### Why scaling is mandatory
K-Means and PCA use distances/variance. A feature measured in millimeters will dominate one measured in centimeters. In R, many functions have `scale = TRUE`; in Python you must scale explicitly.

```python
comparison = pd.DataFrame({
    "feature": feature_cols,
    "raw_std": X.std().values,
    "scaled_std": X_scaled.std(axis=0),
})
print(comparison)
```

---

## 2. K-Means
K-Means partitions observations into `k` clusters by minimizing within-cluster variance.

```python
from sklearn.cluster import KMeans

kmeans = KMeans(n_clusters=3, random_state=42, n_init="auto")
clusters = kmeans.fit_predict(X_scaled)

iris_clusters = iris.assign(cluster=clusters)
print(iris_clusters.groupby("cluster")[feature_cols].mean())
```

### Compare clusters with the known species
```python
print(pd.crosstab(iris_clusters["cluster"], iris["target"]))
```

The target labels are `0`, `1`, `2`; they are not guaranteed to align with cluster numbers. Compare the **partition**, not the label IDs.

### Choosing `k`
```python
inertias = []
silhouettes = []

from sklearn.metrics import silhouette_score

for k in range(2, 7):
    km = KMeans(n_clusters=k, random_state=42, n_init="auto")
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    silhouettes.append(silhouette_score(X_scaled, labels))

elbow = pd.DataFrame({"k": range(2, 7), "inertia": inertias, "silhouette": silhouettes})
print(elbow)
```

| Method | What to look for |
| --- | --- |
| Elbow (inertia) | A bend where additional clusters stop reducing variance much |
| Silhouette | Higher is better; near 1 is well separated, near 0 is overlapping |
| Domain knowledge | The most important criterion; a statistically neat cluster may be meaningless |

```python
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(elbow["k"], elbow["inertia"], marker="o")
ax.set_xlabel("Number of clusters")
ax.set_ylabel("Inertia")
ax.set_title("Elbow method")
fig.tight_layout()
plt.show()
plt.close(fig)
```

### Cluster centers in the original units
```python
centers_scaled = kmeans.cluster_centers_
centers_original = scaler.inverse_transform(centers_scaled)

print(pd.DataFrame(centers_original, columns=feature_cols))
```

---

## 3. DBSCAN
DBSCAN finds dense regions and labels low-density points as noise (`-1`). It does not require `k`, but it does require a distance scale (`eps`) and a minimum neighborhood size.

```python
from sklearn.cluster import DBSCAN

dbscan = DBSCAN(eps=0.8, min_samples=5)
db_labels = dbscan.fit_predict(X_scaled)

print(pd.Series(db_labels).value_counts().sort_index())
print(f"Number of clusters (excluding noise): {len(set(db_labels)) - (1 if -1 in db_labels else 0)}")
print(f"Noise points: {(db_labels == -1).sum()}")
```

### Tuning `eps`
There is no universal value. Inspect the distribution of nearest-neighbor distances and try a range.

```python
from sklearn.neighbors import NearestNeighbors

neighbors = NearestNeighbors(n_neighbors=5).fit(X_scaled)
distances, _ = neighbors.kneighbors(X_scaled)
k_distances = np.sort(distances[:, -1])

for eps in [0.5, 0.8, 1.0, 1.2]:
    labels = DBSCAN(eps=eps, min_samples=5).fit_predict(X_scaled)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    print(f"eps={eps:.1f}: clusters={n_clusters}, noise={(labels == -1).sum()}")
```

| Algorithm | Strengths | Weaknesses |
| --- | --- | --- |
| K-Means | Fast, simple, scalable | Assumes spherical clusters; needs `k` |
| DBSCAN | Finds arbitrary shapes; detects noise | Sensitive to `eps`; struggles with varying density |
| Hierarchical | Dendrogram; no `k` required | Expensive on large data |

---

## 4. Hierarchical clustering
```python
from sklearn.cluster import AgglomerativeClustering
from scipy.cluster.hierarchy import dendrogram, linkage

hier = AgglomerativeClustering(n_clusters=3, linkage="ward")
hier_labels = hier.fit_predict(X_scaled)

print(pd.Series(hier_labels).value_counts())

# Dendrogram (use a sample for readability)
linked = linkage(X_scaled, method="ward")
fig, ax = plt.subplots(figsize=(10, 4))
dendrogram(linked, ax=ax, truncate_mode="lastp", p=20)
ax.set_title("Hierarchical clustering dendrogram")
ax.set_xlabel("Cluster size / observation")
fig.tight_layout()
plt.show()
plt.close(fig)
```

The dendrogram shows the merge order. Cutting it at a chosen height produces the clusters.

---

## 5. PCA
Principal Component Analysis finds orthogonal directions that maximize variance. It is used for:

- visualization in 2D/3D;
- noise reduction;
- feature compression before another model;
- detecting structure and outliers.

```python
from sklearn.decomposition import PCA

pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X_scaled)

print("Explained variance ratio:", pca.explained_variance_ratio_)
print("Cumulative:", pca.explained_variance_ratio_.cumsum())
```

### Scree plot
```python
pca_full = PCA(random_state=42).fit(X_scaled)

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(range(1, len(pca_full.explained_variance_ratio_) + 1), pca_full.explained_variance_ratio_)
ax.plot(
    range(1, len(pca_full.explained_variance_ratio_) + 1),
    pca_full.explained_variance_ratio_.cumsum(),
    marker="o",
    color="black",
)
ax.set_xlabel("Principal component")
ax.set_ylabel("Explained variance ratio")
ax.set_title("Scree plot")
fig.tight_layout()
plt.show()
plt.close(fig)
```

### Loadings
Loadings tell you which original features contribute to each component.

```python
loadings = pd.DataFrame(
    pca.components_.T,
    index=feature_cols,
    columns=["PC1", "PC2"],
)
print(loadings)
```

### Visualize the embedding
```python
plot_df = pd.DataFrame({
    "PC1": X_pca[:, 0],
    "PC2": X_pca[:, 1],
    "cluster": clusters,
    "species": y_true,
})

fig, axes = plt.subplots(1, 2, figsize=(11, 4))

for cluster, group in plot_df.groupby("cluster"):
    axes[0].scatter(group["PC1"], group["PC2"], label=f"cluster {cluster}", alpha=0.8)
axes[0].set_title("PCA colored by K-Means cluster")
axes[0].set_xlabel("PC1")
axes[0].set_ylabel("PC2")
axes[0].legend()

for species, group in plot_df.groupby("species"):
    axes[1].scatter(group["PC1"], group["PC2"], label=f"species {species}", alpha=0.8)
axes[1].set_title("PCA colored by true species")
axes[1].set_xlabel("PC1")
axes[1].set_ylabel("PC2")
axes[1].legend()

fig.tight_layout()
plt.show()
plt.close(fig)
```

**Important:** PCA components are linear combinations, not original features. Do not interpret "PC1" as "petal length" unless the loadings support it.

---

## 6. t-SNE and UMAP
t-SNE and UMAP are **non-linear** embeddings. They are excellent for visualization but not for feature engineering or distance-based clustering.

```python
try:
    from sklearn.manifold import TSNE

    tsne = TSNE(n_components=2, perplexity=30, random_state=42, init="pca", learning_rate="auto")
    X_tsne = tsne.fit_transform(X_scaled)
    print(X_tsne.shape)
except Exception as exc:
    print(f"t-SNE failed: {exc}")
```

UMAP is provided by the optional `umap-learn` package:

```python
try:
    import umap

    reducer = umap.UMAP(n_components=2, random_state=42)
    X_umap = reducer.fit_transform(X_scaled)
    print(X_umap.shape)
except ImportError:
    print("UMAP is optional; install it with 'uv add umap-learn'.")
```

| Method | Preserves | Use for |
| --- | --- | --- |
| PCA | Global variance | Visualization, compression, interpretation |
| t-SNE | Local neighborhoods | Visualization only |
| UMAP | Local + some global structure | Visualization, exploratory analysis |

Do not feed t-SNE/UMAP coordinates into a downstream model and claim improved accuracy. They are for looking, not for prediction.

---

## 7. Comparing algorithms in R and Python
| Task | R | scikit-learn |
| --- | --- | --- |
| K-Means | `kmeans(x, centers = 3)` | `KMeans(n_clusters=3)` |
| DBSCAN | `dbscan::dbscan(x, eps = 0.5)` | `DBSCAN(eps=0.5)` |
| Hierarchical | `hclust(dist(x))` | `AgglomerativeClustering()` |
| PCA | `prcomp(x, scale. = TRUE)` | `PCA()` + `StandardScaler()` |
| t-SNE | `Rtsne::Rtsne(x)` | `TSNE()` |
| UMAP | `umap::umap(x)` | `umap.UMAP()` |
| Silhouette | `cluster::silhouette()` | `silhouette_score()` |

---

## 8. Polars and PyArrow inputs
```python
import polars as pl
import pyarrow as pa

iris_pl = pl.from_pandas(iris)
iris_arrow = pa.Table.from_pandas(iris, preserve_index=False)

X_pl = iris_pl.select(feature_cols).to_numpy()
X_arrow = iris_arrow.select(feature_cols).to_pandas().to_numpy()

print(X_pl.shape, X_arrow.shape)

# Clustering is identical once the data is numeric
labels_pl = KMeans(n_clusters=3, random_state=42, n_init="auto").fit_predict(
    StandardScaler().fit_transform(X_pl)
)
print(pd.Series(labels_pl).value_counts())
```

The conversion cost is usually small for a feature table. For large data, aggregate or sample in Polars/Spark before converting.

---

## 9. Unsupervised learning in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Feature engineering | Use Spark/Polars on the full table, then sample |
| Clustering scale | K-Means on a sample; assign remaining rows with `predict` |
| PCA on wide tables | Compute a covariance matrix in Spark or use `TruncatedSVD` on sparse data |
| Visualization | Pull a small embedding to pandas/Plotly |
| Segment profiles | Write cluster assignments and centroids to Delta |
| Power BI | Build a segment dashboard from the gold table |

```python
# Assign new observations to existing clusters after fitting
new_observations = X_scaled[:5]
print(kmeans.predict(new_observations))
```

`KMeans.predict()` is cheap and can be applied to new data. `DBSCAN` has no `predict`; you must refit or use a nearest-neighbor assignment strategy.

---

## 🏆 Challenge Exercise: The Flower Segmenter
1. Load the Iris dataset (`load_iris(as_frame=True)`).
2. Remove the species column and scale the numeric features.
3. Use **K-Means** to find 3 clusters.
4. Use **PCA** to reduce the 4-dimensional data to 2 dimensions.
5. Create a scatter plot of the two PCA components, colored by your K-Means cluster labels.
6. Compare the clusters with the actual species using a crosstab.
7. **Step 7:** Try DBSCAN with several `eps` values. How many points are noise?
8. **Step 8:** Compute the silhouette score for K-Means and DBSCAN (excluding noise).
9. **Discussion:** Which algorithm best recovered the species? Why might unsupervised clusters never match the labels exactly?

---

<!-- footer-nav:start -->
[⬅️ Previous: Supervised learning & pipelines](01_supervised_learning.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Deep learning with PyTorch ➡️](03_pytorch_neural_networks.md)
<!-- footer-nav:end -->
