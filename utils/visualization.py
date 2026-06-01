import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import numpy as np


class Visualization:

    @staticmethod
    def plot_cluster_distribution(labels, chart_type="Biểu đồ cột", labels_map=None):

        cluster_counts = pd.Series(labels).value_counts().sort_index()

        if labels_map:
            cluster_counts.index = [
                labels_map.get(i, f"Cụm {i}") for i in cluster_counts.index
            ]

        chart_methods = {
            "Biểu đồ cột": Visualization._bar_chart,
            "Biểu đồ đường": Visualization._line_chart,
            "Biểu đồ miền": Visualization._area_chart,
            "Biểu đồ tròn": Visualization._pie_chart,
        }

        chart_function = chart_methods.get(chart_type)

        if chart_function:
            chart_function(cluster_counts)
        else:
            st.warning("Loại biểu đồ không hợp lệ")

    @staticmethod
    def _bar_chart(data):
        st.bar_chart(data)

    @staticmethod
    def _line_chart(data):
        st.line_chart(data)

    @staticmethod
    def _area_chart(data):
        st.area_chart(data)

    @staticmethod
    def _pie_chart(data):
        fig, ax = plt.subplots()
        ax.pie(
            data,
            labels=data.index,
            autopct="%1.1f%%"
        )
        ax.set_title("Tỷ lệ khách hàng theo nhóm")
        st.pyplot(fig)

    @staticmethod
    def plot_elbow(ks, inertias):
        fig, ax = plt.subplots()
        ax.plot(ks, inertias, marker="o")
        ax.set_xlabel("Số cụm (k)")
        ax.set_ylabel("Inertia")
        ax.set_title("Elbow Method")
        ax.grid(True)
        st.pyplot(fig)

    @staticmethod
    def plot_clusters(X, labels, x_label, y_label, selected_columns):
        """
        Vẽ biểu đồ phân cụm 2D dựa trên 2 thuộc tính được chọn.
        """
        try:
            cols_clean = [str(c).strip() for c in selected_columns]
            xi = cols_clean.index(str(x_label).strip())
            yi = cols_clean.index(str(y_label).strip())
        except ValueError as e:
            st.error(f"❌ Không tìm thấy cột trong dữ liệu: {e}")
            return

        # Đảm bảo X là mảng numpy và labels là mảng 1 chiều phẳng
        X_arr = np.array(X)
        labels_arr = np.array(labels).flatten()

        fig, ax = plt.subplots()
        scatter = ax.scatter(
            X_arr[:, xi],
            X_arr[:, yi],
            c=labels_arr,
            cmap="tab10"
        )
        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        ax.set_title(f"Biểu đồ phân cụm 2D: {x_label} vs {y_label}")
        ax.grid(True)
        st.pyplot(fig)

    @staticmethod
    def plot_clusters_3d(X, labels, x_label, y_label, z_label, selected_columns):
        """
        Vẽ biểu đồ phân cụm 3D. Dùng selected_columns để xác định đúng cột.
        """
        try:
            # Làm sạch khoảng trắng/ký tự đặc biệt để đối chiếu chính xác
            cols_clean = [str(c).strip() for c in selected_columns]
            xi = cols_clean.index(str(x_label).strip())
            yi = cols_clean.index(str(y_label).strip())
            zi = cols_clean.index(str(z_label).strip())
        except ValueError as e:
            st.error(f"❌ Không tìm thấy cột trong dữ liệu đã tiền xử lý. Hãy nhấn nút Tiền xử lý lại ở Bước 2.")
            return

        # Ép kiểu an toàn sang numpy array để tránh lỗi chỉ mục mảng
        X_arr = np.array(X)
        labels_arr = np.array(labels).flatten()

        if X_arr.shape[1] <= max(xi, yi, zi):
            st.warning(f"❌ Dữ liệu đã xử lý có {X_arr.shape[1]} thuộc tính, không khớp với chỉ mục {max(xi, yi, zi)}.")
            return

        try:
            # Tạo DataFrame sạch để vẽ Plotly 3D
            df_3d = pd.DataFrame()
            df_3d[x_label] = X_arr[:, xi]
            df_3d[y_label] = X_arr[:, yi]
            df_3d[z_label] = X_arr[:, zi]
            df_3d["Nhóm"] = labels_arr.astype(str)
            df_3d = df_3d.dropna()

            if len(df_3d) == 0:
                st.error("❌ Không có dữ liệu hợp lệ để vẽ biểu đồ 3D")
                return

            fig = px.scatter_3d(
                df_3d,
                x=x_label,
                y=y_label,
                z=z_label,
                color="Nhóm",
                title=f"Phân cụm 3D: {x_label} – {y_label} – {z_label}",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_traces(marker=dict(size=5))
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Lỗi khi vẽ biểu đồ 3D: {e}")
