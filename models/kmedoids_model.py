from sklearn_extra.cluster import KMedoids


class KMedoidsModel:
    def __init__(self, n_clusters):
        self.model = KMedoids(
            n_clusters=n_clusters,
            metric='euclidean',
            method='pam',
            init='k-medoids++',
            max_iter=300,
            random_state=42
        )

    def fit_predict(self, X):
        return self.model.fit_predict(X)

    def get_centers(self):
        return self.model.cluster_centers_

    def get_labels(self):
        return self.model.labels_