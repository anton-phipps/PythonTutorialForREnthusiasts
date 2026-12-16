"""Auto-generated from tutorials/07_ml_deep_learning/02_unsupervised_learning.md. Do not edit by hand."""

# Source: tutorials/07_ml_deep_learning/02_unsupervised_learning.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 23
    (23, 'import numpy as np\nimport pandas as pd\nimport matplotlib\nmatplotlib.use("Agg")\nimport matplotlib.pyplot as plt\n\nfrom sklearn.datasets import load_iris\nfrom sklearn.preprocessing import StandardScaler\n\niris = load_iris(as_frame=True).frame\nfeature_cols = [\n    "sepal length (cm)",\n    "sepal width (cm)",\n    "petal length (cm)",\n    "petal width (cm)",\n]\n\nX = iris[feature_cols]\ny_true = iris["target"]\n\nscaler = StandardScaler()\nX_scaled = scaler.fit_transform(X)\n\nprint(X.head())\nprint(X_scaled[:3])'),
    # Block at source line 54
    (54, 'comparison = pd.DataFrame({\n    "feature": feature_cols,\n    "raw_std": X.std().values,\n    "scaled_std": X_scaled.std(axis=0),\n})\nprint(comparison)'),
    # Block at source line 68
    (68, 'from sklearn.cluster import KMeans\n\nkmeans = KMeans(n_clusters=3, random_state=42, n_init="auto")\nclusters = kmeans.fit_predict(X_scaled)\n\niris_clusters = iris.assign(cluster=clusters)\nprint(iris_clusters.groupby("cluster")[feature_cols].mean())'),
    # Block at source line 79
    (79, 'print(pd.crosstab(iris_clusters["cluster"], iris["target"]))'),
    # Block at source line 86
    (86, 'inertias = []\nsilhouettes = []\n\nfrom sklearn.metrics import silhouette_score\n\nfor k in range(2, 7):\n    km = KMeans(n_clusters=k, random_state=42, n_init="auto")\n    labels = km.fit_predict(X_scaled)\n    inertias.append(km.inertia_)\n    silhouettes.append(silhouette_score(X_scaled, labels))\n\nelbow = pd.DataFrame({"k": range(2, 7), "inertia": inertias, "silhouette": silhouettes})\nprint(elbow)'),
    # Block at source line 108
    (108, 'fig, ax = plt.subplots(figsize=(6, 4))\nax.plot(elbow["k"], elbow["inertia"], marker="o")\nax.set_xlabel("Number of clusters")\nax.set_ylabel("Inertia")\nax.set_title("Elbow method")\nfig.tight_layout()\nplt.show()\nplt.close(fig)'),
    # Block at source line 120
    (120, 'centers_scaled = kmeans.cluster_centers_\ncenters_original = scaler.inverse_transform(centers_scaled)\n\nprint(pd.DataFrame(centers_original, columns=feature_cols))'),
    # Block at source line 132
    (132, 'from sklearn.cluster import DBSCAN\n\ndbscan = DBSCAN(eps=0.8, min_samples=5)\ndb_labels = dbscan.fit_predict(X_scaled)\n\nprint(pd.Series(db_labels).value_counts().sort_index())\nprint(f"Number of clusters (excluding noise): {len(set(db_labels)) - (1 if -1 in db_labels else 0)}")\nprint(f"Noise points: {(db_labels == -1).sum()}")'),
    # Block at source line 146
    (146, 'from sklearn.neighbors import NearestNeighbors\n\nneighbors = NearestNeighbors(n_neighbors=5).fit(X_scaled)\ndistances, _ = neighbors.kneighbors(X_scaled)\nk_distances = np.sort(distances[:, -1])\n\nfor eps in [0.5, 0.8, 1.0, 1.2]:\n    labels = DBSCAN(eps=eps, min_samples=5).fit_predict(X_scaled)\n    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)\n    print(f"eps={eps:.1f}: clusters={n_clusters}, noise={(labels == -1).sum()}")'),
    # Block at source line 168
    (168, 'from sklearn.cluster import AgglomerativeClustering\nfrom scipy.cluster.hierarchy import dendrogram, linkage\n\nhier = AgglomerativeClustering(n_clusters=3, linkage="ward")\nhier_labels = hier.fit_predict(X_scaled)\n\nprint(pd.Series(hier_labels).value_counts())\n\n# Dendrogram (use a sample for readability)\nlinked = linkage(X_scaled, method="ward")\nfig, ax = plt.subplots(figsize=(10, 4))\ndendrogram(linked, ax=ax, truncate_mode="lastp", p=20)\nax.set_title("Hierarchical clustering dendrogram")\nax.set_xlabel("Cluster size / observation")\nfig.tight_layout()\nplt.show()\nplt.close(fig)'),
    # Block at source line 200
    (200, 'from sklearn.decomposition import PCA\n\npca = PCA(n_components=2, random_state=42)\nX_pca = pca.fit_transform(X_scaled)\n\nprint("Explained variance ratio:", pca.explained_variance_ratio_)\nprint("Cumulative:", pca.explained_variance_ratio_.cumsum())'),
    # Block at source line 211
    (211, 'pca_full = PCA(random_state=42).fit(X_scaled)\n\nfig, ax = plt.subplots(figsize=(6, 4))\nax.bar(range(1, len(pca_full.explained_variance_ratio_) + 1), pca_full.explained_variance_ratio_)\nax.plot(\n    range(1, len(pca_full.explained_variance_ratio_) + 1),\n    pca_full.explained_variance_ratio_.cumsum(),\n    marker="o",\n    color="black",\n)\nax.set_xlabel("Principal component")\nax.set_ylabel("Explained variance ratio")\nax.set_title("Scree plot")\nfig.tight_layout()\nplt.show()\nplt.close(fig)'),
    # Block at source line 233
    (233, 'loadings = pd.DataFrame(\n    pca.components_.T,\n    index=feature_cols,\n    columns=["PC1", "PC2"],\n)\nprint(loadings)'),
    # Block at source line 243
    (243, 'plot_df = pd.DataFrame({\n    "PC1": X_pca[:, 0],\n    "PC2": X_pca[:, 1],\n    "cluster": clusters,\n    "species": y_true,\n})\n\nfig, axes = plt.subplots(1, 2, figsize=(11, 4))\n\nfor cluster, group in plot_df.groupby("cluster"):\n    axes[0].scatter(group["PC1"], group["PC2"], label=f"cluster {cluster}", alpha=0.8)\naxes[0].set_title("PCA colored by K-Means cluster")\naxes[0].set_xlabel("PC1")\naxes[0].set_ylabel("PC2")\naxes[0].legend()\n\nfor species, group in plot_df.groupby("species"):\n    axes[1].scatter(group["PC1"], group["PC2"], label=f"species {species}", alpha=0.8)\naxes[1].set_title("PCA colored by true species")\naxes[1].set_xlabel("PC1")\naxes[1].set_ylabel("PC2")\naxes[1].legend()\n\nfig.tight_layout()\nplt.show()\nplt.close(fig)'),
    # Block at source line 279
    (279, 'try:\n    from sklearn.manifold import TSNE\n\n    tsne = TSNE(n_components=2, perplexity=30, random_state=42, init="pca", learning_rate="auto")\n    X_tsne = tsne.fit_transform(X_scaled)\n    print(X_tsne.shape)\nexcept Exception as exc:\n    print(f"t-SNE failed: {exc}")'),
    # Block at source line 292
    (292, 'try:\n    import umap\n\n    reducer = umap.UMAP(n_components=2, random_state=42)\n    X_umap = reducer.fit_transform(X_scaled)\n    print(X_umap.shape)\nexcept ImportError:\n    print("UMAP is optional; install it with \'uv add umap-learn\'.")'),
    # Block at source line 327
    (327, 'import polars as pl\nimport pyarrow as pa\n\niris_pl = pl.from_pandas(iris)\niris_arrow = pa.Table.from_pandas(iris, preserve_index=False)\n\nX_pl = iris_pl.select(feature_cols).to_numpy()\nX_arrow = iris_arrow.select(feature_cols).to_pandas().to_numpy()\n\nprint(X_pl.shape, X_arrow.shape)\n\n# Clustering is identical once the data is numeric\nlabels_pl = KMeans(n_clusters=3, random_state=42, n_init="auto").fit_predict(\n    StandardScaler().fit_transform(X_pl)\n)\nprint(pd.Series(labels_pl).value_counts())'),
    # Block at source line 360
    (360, '# Assign new observations to existing clusters after fitting\nnew_observations = X_scaled[:5]\nprint(kmeans.predict(new_observations))'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
