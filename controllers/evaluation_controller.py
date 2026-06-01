from models.evaluation import Evaluation


class EvaluationController:
    @staticmethod
    def silhouette_score(data, labels):
        return Evaluation.silhouette(data, labels)

    @staticmethod
    def davies_bouldin_score(data, labels):
        return Evaluation.davies_bouldin(data, labels)

    @staticmethod
    def calinski_harabasz_score(data, labels):
        return Evaluation.calinski_harabasz(data, labels)

    @staticmethod
    def evaluate_all(data, labels):
        return Evaluation.evaluate_all(data, labels)

    @staticmethod
    def elbow(data, max_k=10):
        return Evaluation.elbow(data, max_k)