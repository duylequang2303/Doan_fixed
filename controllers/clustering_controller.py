from models.kmeans_model import KMeansModel
from models.kmedoids_model import KMedoidsModel


class ClusteringController:
    @staticmethod
    def run_clustering(data, algorithm, n_clusters):
        if algorithm == "K-Means":
            model = KMeansModel(n_clusters)
        else:
            model = KMedoidsModel(n_clusters)

        labels = model.fit_predict(data)

        return {
            "model": model,
            "labels": labels,
            "centers": model.get_centers(),
        }