from sklearn.cluster import KMeans


class KMeansModel:
    def __init__(self, n_clusters):
        self.model = KMeans(
            n_clusters=n_clusters,
            init='k-means++',
            n_init=10,
            max_iter=300,
            tol=1e-4,
            random_state=42
        )

    def fit_predict(self, X):
        return self.model.fit_predict(X)

    def get_centers(self):
        return self.model.cluster_centers_

    def get_inertia(self):
        return self.model.inertia_

    def get_labels(self):
        return self.model.labels_