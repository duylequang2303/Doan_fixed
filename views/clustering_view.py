import streamlit as st
import pandas as pd
from controllers.clustering_controller import ClusteringController
from models.cluster_analysis import ClusterAnalysis

class ClusteringView:
    @staticmethod
    def render():
        st.subheader("🧠 Bước 3: Phân cụm khách hàng")

        st.markdown("""
        > 💡 **Mục đích bước này**: Tự động chia toàn bộ khách hàng thành các nhóm có đặc điểm tương đồng.
        > Khách hàng trong cùng một nhóm sẽ có hành vi mua sắm giống nhau — từ đó bạn có thể
        > đưa ra chiến lược chăm sóc và marketing phù hợp riêng cho từng nhóm.
        """)

        col_algo, col_help = st.columns([2, 1])
        with col_algo:
            algorithm = st.selectbox(
                "Chọn thuật toán phân cụm:",
                ["K-Means", "K-Medoids"]
            )
        with col_help:
            st.markdown("")
            with st.popover("❓ Hai thuật toán này khác gì nhau?"):
                st.markdown("""
**K-Means** — Nhanh hơn, phù hợp dữ liệu lớn.
Tìm điểm trung bình của mỗi nhóm làm "đại diện" (điểm này có thể không phải khách hàng thật).

**K-Medoids** — Chậm hơn nhưng bền vững hơn với dữ liệu bất thường.
Chọn 1 khách hàng thật làm "đại diện" của nhóm — dễ giải thích hơn.

👉 Nếu không chắc, hãy chọn **K-Means** trước.
                """)

        if "best_k" in st.session_state:
            best_k_val = st.session_state['best_k']
            st.info(f"💡 Ở Bước 4, hệ thống đã phân tích và gợi ý **K = {best_k_val} nhóm** là phù hợp nhất với dữ liệu này. Slider dưới đã được đặt sẵn theo gợi ý đó.")

        default_k = st.session_state.get("best_k", 3)
        n_clusters = st.slider(
            "Số nhóm muốn chia (K) — Kéo thanh để thay đổi:",
            2, 10, default_k,
            help="Số nhóm K càng lớn = chia càng chi tiết, nhưng cũng khó giải thích hơn. Khuyến nghị: 3–5 nhóm."
        )

        # ── Tính toán khi bấm nút, lưu vào session_state ──────────────────────
        if st.button("Chạy phân cụm"):
            X = st.session_state["X_scaled"]
            df = st.session_state["df"].copy()

            with st.spinner("Đang chạy phân cụm..."):
                result = ClusteringController.run_clustering(X, algorithm, n_clusters)

                labels = result["labels"]
                df["Cluster"] = labels

                st.session_state["labels"] = labels
                st.session_state["model"] = result["model"]
                st.session_state["result_df"] = df

                selected_columns = st.session_state.get("selected_columns", [])
                try:
                    cluster_summary = ClusterAnalysis.summarize_clusters(df, selected_columns)
                    cluster_interpretations = ClusterAnalysis.interpret_clusters(cluster_summary)
                    st.session_state["cluster_summary"] = cluster_summary
                    st.session_state["cluster_interpretations"] = cluster_interpretations
                except Exception as e:
                    st.session_state.pop("cluster_summary", None)
                    st.session_state.pop("cluster_interpretations", None)
                    st.warning(f"Chưa thể phân tích ý nghĩa cụm: {e}")

            st.success("Phân cụm thành công!")

        # ── Hiển thị kết quả từ session_state (luôn hiển thị nếu đã có) ────────
        if "result_df" not in st.session_state:
            return

        result_df = st.session_state["result_df"]
        cluster_summary = st.session_state.get("cluster_summary")
        cluster_interpretations = st.session_state.get("cluster_interpretations", {})

        with st.expander("📋 Xem dữ liệu thô sau khi gán nhóm (5 dòng đầu)", expanded=False):
            st.caption("Cột 'Cluster' ở cuối bảng cho biết mỗi khách hàng được xếp vào nhóm số mấy.")
            st.dataframe(result_df.head(), use_container_width=True)

        if cluster_summary is not None:
            st.markdown("### 📌 Chân dung trung bình của từng nhóm khách hàng")
            st.caption(
                "Bảng dưới đây so sánh các chỉ số trung bình của từng nhóm. "
                "Nhìn vào đây để thấy rõ: nhóm nào mua nhiều nhất? Nhóm nào lâu không quay lại?"
            )
            summary_display = cluster_summary.copy()
            summary_display.insert(0, "Nhóm khách hàng",
                [cluster_interpretations.get(i, {}).get("TenCum", f"Cụm {i}")
                 for i in summary_display.index])
            st.dataframe(summary_display, use_container_width=True)
            st.markdown("""
> **Đọc bảng này như thế nào?**  
> - Mỗi hàng = một nhóm khách hàng.  
> - Mỗi cột = giá trị trung bình của chỉ số đó trong nhóm đó.  
> - **Recency thấp** = mới mua gần đây → tốt. **Frequency & Monetary cao** = mua nhiều, chi nhiều → tốt.
            """)

        if cluster_interpretations:
            st.markdown("### 🧠 Ý nghĩa và gợi ý hành động cho từng nhóm")
            st.caption("Hệ thống tự động phân tích đặc điểm từng nhóm và đặt tên phù hợp dựa trên hành vi mua sắm.")

            for cluster_id, info in cluster_interpretations.items():
                ten_cum  = info["TenCum"]
                nhan_xet = info["NhanXet"]
                
                # Xác định màu sắc động dựa trên từ khóa trong tên nhóm
                ten_cum_lower = ten_cum.lower()
                if "vip" in ten_cum_lower:
                    color = "#FFD700" # Vàng gold sang trọng
                elif any(k in ten_cum_lower for k in ["rời bỏ", "ngủ đông", "đã mất"]):
                    color = "#FF6B6B" # Đỏ cam cảnh báo
                elif any(k in ten_cum_lower for k in ["trung thành", "thường xuyên"]):
                    color = "#74C69D" # Xanh lá tươi tắn
                elif any(k in ten_cum_lower for k in ["tiềm năng", "mới", "hứa hẹn"]):
                    color = "#4DABF7" # Xanh dương năng động
                else:
                    color = "#AA76E4" # Tím quý phái cho các nhóm lai khác

                st.markdown(f"""
<div style="background:{color}22; border-left:4px solid {color};
padding:12px 16px; border-radius:8px; margin-bottom:8px">
<b>Nhóm {cluster_id} — {ten_cum}</b><br>{nhan_xet}
</div>""", unsafe_allow_html=True)

            st.markdown("---")
            st.info("✅ Bạn đã có kết quả phân cụm! Tiếp theo hãy sang **Bước 4** để đánh giá chất lượng, hoặc **Bước 5** để xuất kết quả ra file.")