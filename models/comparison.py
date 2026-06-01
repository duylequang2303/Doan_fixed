# Unused module - consider removing if not needed for future features
# from models.kmeans_model import KMeansModel
# from models.kmedoids_model import KMedoidsModel
# from models.evaluation import Evaluation


# class Comparison:
#     @staticmethod
#     def compare(X, n_clusters=3):
#         results = {}

#         for name, model_class in {
#             "K-Means": KMeansModel,
#             "K-Medoids": KMedoidsModel,
#         }.items():
#             model = model_class(n_clusters)
#             labels = model.fit_predict(X)
#             score = Evaluation.silhouette(X, labels)

#             results[name] = {
#                 "silhouette_score": score
#             }

#         return results