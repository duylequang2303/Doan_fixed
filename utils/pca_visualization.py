# Unused module - consider removing if not needed for future features
# from sklearn.decomposition import PCA
# import matplotlib.pyplot as plt


# class PCAVisualizer:

#     @staticmethod
#     def visualize(X_scaled, labels):

#         pca = PCA(n_components=2)

#         X_pca = pca.fit_transform(X_scaled)

#         fig, ax = plt.subplots(figsize=(8, 6))

#         scatter = ax.scatter(
#             X_pca[:, 0],
#             X_pca[:, 1],
#             c=labels,
#             cmap='viridis'
#         )

#         ax.set_title('PCA Cluster Visualization')
#         ax.set_xlabel('Principal Component 1')
#         ax.set_ylabel('Principal Component 2')

#         plt.colorbar(scatter)

#         return fig