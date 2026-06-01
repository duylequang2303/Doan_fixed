import streamlit as st

from controllers.evaluation_controller import EvaluationController
from models.insights import Insights
from utils.visualization import Visualization


class EvaluationView:
    @staticmethod
    def render():
        st.subheader("📊 Bước 4: Đánh giá kết quả phân cụm")

        st.markdown("""
        > 💡 **Mục đích bước này**: Sau khi chia khách hàng thành các nhóm, chúng ta cần kiểm tra xem
        > việc phân chia có hợp lý không. Có 3 câu hỏi cần trả lời:
        > - Các nhóm có **tách biệt rõ ràng** không, hay bị lẫn lộn vào nhau?
        > - Bên trong mỗi nhóm, khách hàng có **giống nhau** không?
        > - Số nhóm K bạn chọn có **phải là con số tốt nhất** không?
        """)

        if "X_scaled" not in st.session_state or "labels" not in st.session_state:
            st.warning("⚠️ Bạn chưa chạy phân cụm. Hãy hoàn thành Bước 3 trước.")
            return

        X = st.session_state["X_scaled"]
        labels = st.session_state["labels"]

        # ── Hàm đánh giá chất lượng ──────────────────────────────────────────────
        def quality_label(score, metric):
            if metric == "silhouette":
                if score >= 0.7:    return "🟢 Rất tốt"
                elif score >= 0.5:  return "🟡 Tốt"
                elif score >= 0.25: return "🟠 Chấp nhận được"
                else:               return "🔴 Kém — cần thử K khác"
            elif metric == "davies":
                if score <= 1.0:    return "🟢 Rất tốt"
                elif score <= 2.0:  return "🟡 Tốt"
                else:               return "🔴 Kém — các nhóm bị chồng lấp nhiều"
            elif metric == "calinski":
                if score >= 200:    return "🟢 Rất tốt"
                elif score >= 100:  return "🟡 Tốt"
                else:               return "🔴 Kém"

        # ── 3 chỉ số đánh giá ────────────────────────────────────────────────────
        try:
            scores = EvaluationController.evaluate_all(X, labels)
            sil = scores["Silhouette Score"]
            dbi = scores["Davies-Bouldin Index"]
            chi = scores["Calinski-Harabasz Score"]

            st.markdown("### 🎯 Điểm chất lượng phân cụm")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Silhouette Score (Độ khớp nhóm)", f"{sil:.4f}",
                          delta=quality_label(sil, "silhouette"), delta_color="off")
            with col2:
                st.metric("Davies-Bouldin Index (Độ chồng lấn)", f"{dbi:.4f}",
                          delta=quality_label(dbi, "davies"), delta_color="off")
            with col3:
                st.metric("Calinski-Harabasz Score (Độ phân tách)", f"{chi:.1f}",
                          delta=quality_label(chi, "calinski"), delta_color="off")
            # Hiển thị bảng giải thích trực quan trực tiếp (không ẩn)
            st.markdown(f"""
            | Chỉ số | Ý nghĩa thực tế | Trạng thái hiện tại |
            | :--- | :--- | :--- |
            | **Silhouette Score** | Đo xem từng khách hàng có bị xếp nhầm nhóm hay không (Thang từ -1 đến 1). Càng sát 1 càng tốt. | **{"Rất tốt" if sil >= 0.7 else "Tốt" if sil >= 0.5 else "Chấp nhận được" if sil >= 0.25 else "Kém (cần chỉnh lại)"}** (đạt {sil:.4f}) |
            | **Davies-Bouldin Index** | Đo mức độ chồng lấn, lẫn lộn giữa các nhóm. Càng thấp càng tốt. | **{"Rất tốt" if dbi <= 1.0 else "Tốt" if dbi <= 2.0 else "Kém (chồng lấn nhiều)"}** (đạt {dbi:.4f}) |
            | **Calinski-Harabasz Score** | Đo độ chặt chẽ nội bộ nhóm và độ xa nhau giữa các nhóm. Càng cao càng tốt. | **{"Rất tốt" if chi >= 200 else "Tốt" if chi >= 100 else "Kém"}** (đạt {chi:.1f}) |
            """)

            # Popover giải thích nguyên lý tính toán
            with st.popover("🧮 Tìm hiểu cách hệ thống tính ra 3 chỉ số này"):
                st.markdown("""
                ### Nguyên lý tính toán trực quan:
                
                #### 1. Silhouette Score (Độ khớp nhóm)
                * **Cách tính đơn giản**: Với mỗi khách hàng, hệ thống đo 2 khoảng cách:
                  - **(a)** Khoảng cách trung bình từ khách hàng này đến những người *trong cùng nhóm*.
                  - **(b)** Khoảng cách trung bình từ khách hàng này đến nhóm *láng giềng gần nhất*.
                * **Giải thích**: Nếu bạn cực kỳ giống người trong nhóm của mình ($a$ rất nhỏ) và rất khác biệt so với nhóm bên cạnh ($b$ rất lớn), điểm sẽ tiến sát về **1**. Nếu điểm âm tức là bạn đang ở quá xa nhóm của mình và đứng gần nhóm khác hơn (bị xếp nhầm nhóm).
                
                ---
                
                #### 2. Davies-Bouldin Index (Độ chồng lấn)
                * **Cách tính đơn giản**: 
                  - Đo "bán kính" (độ rộng phân tán) của từng nhóm khách hàng.
                  - Đo khoảng cách giữa tâm của các nhóm với nhau.
                * **Giải thích**: Nếu các nhóm có bán kính lớn (khách hàng trong nhóm phân tán rộng) và nằm sát nhau $\rightarrow$ chúng sẽ đè chồng lên nhau, chỉ số này sẽ lớn (tệ). Chúng ta muốn các nhóm nhỏ gọn và nằm cách xa nhau $\rightarrow$ chỉ số này nhỏ (tốt).
                
                ---
                
                #### 3. Calinski-Harabasz Score (Độ phân tách)
                * **Cách tính đơn giản**: 
                  - Tính toán mức độ phân tách **giữa các nhóm** (tâm các nhóm cách xa nhau).
                  - Tính toán độ chặt chẽ **nội bộ nhóm** (mọi người trong nhóm đứng sát cạnh nhau).
                * **Giải thích**: Chúng ta muốn khoảng cách giữa các nhóm thật lớn và khoảng cách trong cùng một nhóm thật nhỏ $\rightarrow$ Chỉ số này càng cao càng tốt.
                """)

            st.info(Insights.generate(sil))

        except Exception as e:
            st.warning(f"Chưa tính được các chỉ số đánh giá: {e}")

        selected_columns = st.session_state.get("selected_columns", [])

        # ── 4 tabs biểu đồ ──────────────────────────────────────────────────────
        tab1, tab2, tab3, tab4 = st.tabs([
            "📈 Phân bố số lượng theo nhóm",
            "🔵 Bản đồ phân tán 2D",
            "🌐 Không gian 3D (R-F-M)",
            "📉 Elbow — Tìm số nhóm tối ưu"
        ])

        with tab1:
            st.markdown("#### 📈 Mỗi nhóm khách hàng có bao nhiêu người?")
            st.caption(
                "Biểu đồ dưới đây cho thấy số lượng khách hàng trong mỗi nhóm. "
                "Nhìn vào để biết: nhóm nào đông nhất? Có nhóm nào quá nhỏ không? "
                "Nếu một nhóm có rất ít người (dưới 5%), bạn nên cân nhắc giảm số nhóm K."
            )
            chart_type = st.selectbox(
                "Chọn kiểu biểu đồ muốn xem:",
                ["Biểu đồ cột", "Biểu đồ đường", "Biểu đồ miền", "Biểu đồ tròn"]
            )
            interp_map = st.session_state.get("cluster_interpretations", {})
            labels_map = {i: interp_map[i]["TenCum"] for i in interp_map} if interp_map else None
            Visualization.plot_cluster_distribution(labels, chart_type, labels_map=labels_map)
            st.markdown("""
> **Đọc biểu đồ này như thế nào?**
> - **Biểu đồ cột/đường**: Trục ngang = tên nhóm, trục dọc = số khách hàng.
> - **Biểu đồ tròn**: Mỗi miếng = một nhóm, số % cho biết nhóm đó chiếm bao nhiêu phần trăm tổng số khách hàng.
> - Phân bố lý tưởng: các nhóm có kích thước tương đối đều nhau (không có nhóm quá bé hoặc quá to so với phần còn lại).
            """)

        with tab2:
            st.markdown("#### 🔵 Bản đồ vị trí khách hàng (2 chiều)")
            st.caption(
                "Mỗi chấm trên biểu đồ = 1 khách hàng. Các chấm cùng màu = cùng nhóm. "
                "Biểu đồ này giúp bạn nhìn bằng mắt xem các nhóm có thực sự tách biệt nhau không."
            )
            
            # Sử dụng đúng danh sách cột thực tế đã được tiền xử lý
            eval_cols = st.session_state.get("preprocess_cols", selected_columns)
            
            if len(eval_cols) >= 2:
                col_x, col_y = st.columns(2)
                with col_x:
                    x_axis = st.selectbox("Trục ngang (X)", eval_cols, index=0, key="2d_x")
                with col_y:
                    y_axis = st.selectbox("Trục dọc (Y)", eval_cols, index=1, key="2d_y")
                Visualization.plot_clusters(X, labels, x_axis, y_axis, eval_cols)
                st.markdown(f"""
> **Đọc biểu đồ này như thế nào?**
> - Trục ngang = **{x_axis}** của khách hàng (sau khi chuẩn hóa, giá trị xoay quanh 0).
> - Trục dọc = **{y_axis}** của khách hàng.
> - Các đám chấm **tách biệt rõ** → phân cụm tốt. Các đám **chồng lấp nhau** → phân cụm kém, nên thử K khác.
> - Thử đổi trục X/Y để xem nhóm nào nổi bật hơn theo từng góc nhìn.
                """)
            else:
                st.warning("⚠️ Cần ít nhất 2 thuộc tính để vẽ biểu đồ phân tán 2D.")

        with tab3:
            st.markdown("#### 🌐 Nhìn khách hàng trong không gian 3 chiều")
            st.caption(
                "Giống biểu đồ 2D nhưng thêm một chiều nữa — giúp bạn thấy sự phân tách giữa các nhóm rõ hơn. "
                "Bạn có thể xoay biểu đồ bằng chuột để nhìn từ nhiều góc độ."
            )
            
            # Sử dụng đúng danh sách cột thực tế đã được tiền xử lý
            eval_cols = st.session_state.get("preprocess_cols", selected_columns)
            
            if len(eval_cols) >= 3:
                c1, c2, c3 = st.columns(3)
                with c1:
                    x_col = st.selectbox("Trục X (ngang)", eval_cols, index=0, key="3d_x")
                with c2:
                    y_col = st.selectbox("Trục Y (dọc)", eval_cols, index=1, key="3d_y")
                with c3:
                    z_col = st.selectbox("Trục Z (chiều sâu)", eval_cols, index=2, key="3d_z")
                Visualization.plot_clusters_3d(X, labels, x_col, y_col, z_col, eval_cols)
                st.markdown(f"""
> **Cách xem biểu đồ 3D**:
> - Nhấn giữ chuột trái và kéo để **xoay** biểu đồ.
> - Dùng con lăn chuột để **phóng to/thu nhỏ**.
> - Trục X = **{x_col}**, Trục Y = **{y_col}**, Trục Z = **{z_col}**.
> - Nếu các cụm màu trông **tách biệt** từ nhiều góc nhìn → kết quả phân cụm tốt.
                """)
            else:
                st.warning(f"❌ Cần ít nhất 3 thuộc tính. Bạn chỉ chọn {len(eval_cols)} thuộc tính.")

        with tab4:
            st.markdown("#### 📉 Tìm số nhóm K tốt nhất — Phương pháp Elbow (Khuỷu tay)")
            st.markdown("""
> 💡 **Nếu bạn không biết nên chia thành bao nhiêu nhóm**, đây là công cụ để tìm câu trả lời.
> 
> **Cách hoạt động**: Hệ thống sẽ thử chia khách hàng từ 2 nhóm đến 10 nhóm,
> tính toán mức độ "chặt chẽ" của từng cách, rồi vẽ đồ thị.
> Điểm mà đồ thị **bắt đầu bẻ cong** (giống khuỷu tay) = số nhóm tốt nhất.
            """)

            if st.button("🚀 Bắt đầu tìm số nhóm tối ưu", use_container_width=True):
                with st.spinner("Đang thử các giá trị K từ 2 đến 10... (mất khoảng 10-30 giây)"):
                    try:
                        ks, inertias, silhouette_scores, best_k = EvaluationController.elbow(X)
                        st.session_state["best_k"] = best_k
                        st.session_state["elbow_ks"] = ks
                        st.session_state["elbow_inertias"] = inertias
                    except Exception as e:
                        st.error(f"Không vẽ được Elbow Method: {e}")
                        return

            if "elbow_ks" in st.session_state:
                Visualization.plot_elbow(
                    st.session_state["elbow_ks"],
                    st.session_state["elbow_inertias"]
                )
                best_k = st.session_state["best_k"]
                st.success(f"✅ Hệ thống gợi ý: nên dùng **K = {best_k} nhóm**.")
                st.markdown(f"""
> **Đọc biểu đồ Elbow như thế nào?**
> - Trục ngang = số nhóm K đang thử (từ 2 đến 10).
> - Trục dọc = "Inertia" — đo tổng khoảng cách trong nội bộ các nhóm. **Càng nhỏ càng tốt**.
> - Khi tăng K thêm, Inertia giảm dần — nhưng đến một điểm nào đó việc thêm nhóm không còn giúp được nhiều.
> - Điểm đó gọi là **điểm khuỷu tay** — chính là **K = {best_k}** mà hệ thống đã tự phát hiện.
> - 👉 Bạn có thể quay lại **Bước 3** và đặt K = {best_k} để chạy lại phân cụm.
                """)
            else:
                st.caption("👆 Bấm nút để hệ thống tự tìm số nhóm K phù hợp nhất cho dữ liệu của bạn.")