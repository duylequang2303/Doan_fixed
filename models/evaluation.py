from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score
)
from sklearn.cluster import KMeans


class Evaluation:

    @staticmethod
    def silhouette(X, labels):
        if len(set(labels)) < 2:
            raise ValueError("Silhouette Score cần ít nhất 2 cụm khác nhau.")
        return silhouette_score(X, labels)

    @staticmethod
    def davies_bouldin(X, labels):
        if len(set(labels)) < 2:
            raise ValueError("Davies-Bouldin Index cần ít nhất 2 cụm khác nhau.")
        return davies_bouldin_score(X, labels)

    @staticmethod
    def calinski_harabasz(X, labels):
        if len(set(labels)) < 2:
            raise ValueError("Calinski-Harabasz Score cần ít nhất 2 cụm khác nhau.")
        return calinski_harabasz_score(X, labels)

    @staticmethod
    def evaluate_all(X, labels):
        return {
            "Silhouette Score": Evaluation.silhouette(X, labels),
            "Davies-Bouldin Index": Evaluation.davies_bouldin(X, labels),
            "Calinski-Harabasz Score": Evaluation.calinski_harabasz(X, labels)
        }

    @staticmethod
    def elbow(X, max_k=10):
        max_k = min(max_k, len(X) - 1)

        if max_k < 2:
            raise ValueError("Cần ít nhất 3 dòng dữ liệu để vẽ Elbow Method.")

        ks = []
        inertias = []
        silhouette_scores = []

        for k in range(2, max_k + 1):
            model = KMeans(
                n_clusters=k,
                init="k-means++",
                n_init=10,
                max_iter=300,
                random_state=42
            )

            labels = model.fit_predict(X)

            ks.append(k)
            inertias.append(model.inertia_)

            if len(set(labels)) >= 2:
                score = silhouette_score(X, labels)
            else:
                score = -1

            silhouette_scores.append(score)

        best_k = ks[silhouette_scores.index(max(silhouette_scores))]

        return ks, inertias, silhouette_scores, best_k
    