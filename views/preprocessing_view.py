import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from controllers.preprocessing_controller import PreprocessingController


class PreprocessingView:
    @staticmethod
    def render():
        st.subheader("⚙️ Bước 2: Tiền xử lý dữ liệu")

        if "df" not in st.session_state:
            st.warning("⚠️ Bạn chưa tải dữ liệu. Hãy quay lại Bước 1.")
            return

        # --- Giải thích bước này bằng ngôn ngữ rất đơn giản ---
        st.markdown("""
        > 💡 **Mục đích bước này**: Dữ liệu thô thường có các cột với đơn vị và thang đo rất khác nhau  
        > (ví dụ: Tuổi dao động 18–70, nhưng Số tiền có thể là 1.000.000 – 50.000.000).  
        > Nếu không cân bằng lại, thuật toán sẽ bị "lệch" — cột có số lớn sẽ chi phối toàn bộ kết quả,  
        > còn các cột quan trọng khác bị bỏ qua. Bước này giúp đưa tất cả các cột về cùng một thang đo công bằng.
        """)

        df = st.session_state["df"]
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

        # Tạo danh sách mặc định thông minh: chỉ lấy các cột thuộc nhóm RFM cốt lõi
        if "selected_columns" not in st.session_state:
            default_cols = []
            for col in numeric_cols:
                col_lower = col.lower()
                # Chỉ tự chọn mặc định các cột liên quan đến Recency, Frequency, Monetary
                if any(k in col_lower for k in [
                    "recency", "gan_nhat", "gannhat",
                    "frequency", "tan_suat", "tansuat",
                    "monetary", "gia_tri", "giatri", "doanhthu"
                ]):
                    default_cols.append(col)
            
            # Nếu không tìm thấy cột RFM nào, mới chọn toàn bộ cột số làm dự phòng
            if not default_cols:
                default_cols = numeric_cols
            st.session_state["selected_columns"] = default_cols

        # Đọc danh sách cột từ session_state để duy trì trạng thái khi re-run
        selected_columns = st.multiselect(
            "📌 Chọn các cột muốn dùng để phân nhóm khách hàng:",
            numeric_cols,
            default=st.session_state["selected_columns"]
        )
        
        # Cập nhật ngay vào session_state khi người dùng thay đổi lựa chọn trên giao diện
        st.session_state["selected_columns"] = selected_columns

        if not selected_columns:
            st.warning("Bạn cần chọn ít nhất 1 cột để tiền xử lý.")
            return

        # --- Hiển thị dữ liệu GỐC trước khi xử lý ---
        st.markdown("---")
        st.markdown("### 📋 Dữ liệu gốc (trước khi xử lý)")
        st.caption("Đây là dữ liệu thô bạn vừa tải lên — chưa được chỉnh sửa gì cả.")

        before_df = df[selected_columns].describe().round(2)
        before_df.rename(index={
            'count': 'Số lượng', 'mean': 'Trung bình', 'std': 'Độ lệch chuẩn',
            'min': 'Nhỏ nhất', '25%': 'Phân vị 25%', '50%': 'Trung vị (50%)',
            '75%': 'Phân vị 75%', 'max': 'Lớn nhất'
        }, inplace=True)
        st.dataframe(before_df, use_container_width=True)

        # --- Giải thích những bước sẽ diễn ra ---
        st.markdown("---")
        st.markdown("### 🔧 Quy trình xử lý sẽ được thực hiện tự động")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("""
**Bước 1: Xử lý giá trị ngoại lệ (IQR Clipping)**

Phát hiện và điều chỉnh những giá trị bất thường quá cao hoặc quá thấp so với phần lớn khách hàng.

*Ví dụ: 1 khách hàng mua 9.999 lần trong khi mọi người chỉ mua 20–80 lần → được điều chỉnh về mức hợp lý.*
            """)
        with col2:
            st.info("""
**Bước 2: Log Transformation (cột tiền)**

Cột tiền tệ thường có phân bố lệch nặng — vài khách VIP chi tiêu gấp 100x người bình thường. Log giúp co lại khoảng cách để thuật toán không bị "mù" trước các đầu cực.

*Chỉ áp dụng cho cột có từ khóa "monetary / giá trị / doanhthu".*
            """)
        with col3:
            st.info("""
**Bước 3: Chuẩn hóa StandardScaler**

Đưa tất cả các cột về cùng một thang đo: Trung bình = 0, Độ lệch chuẩn = 1.

*Sau bước này mọi cột đều "bình đẳng" — không cột nào ảnh hưởng lớn hơn cột khác chỉ vì con số to hơn.*
            """)

        # Thêm Popover giải thích thắc mắc về giá trị âm và chuẩn hóa
        st.markdown("")
        with st.popover("💡 Thắc mắc: Tại sao sau khi chuẩn hóa lại có giá trị âm? (Đọc để hiểu rõ bản chất)"):
            st.markdown("""
            ### ❓ Tại sao đưa về chuẩn lại xuất hiện số âm?
            Nhiều người thường nghĩ "đưa về chuẩn" là đưa dữ liệu về khoảng từ **0 đến 1** (không có số âm). 
            Tuy nhiên, trong phân tích dữ liệu, phương pháp **StandardScaler** hoạt động khác:
            
            1. **Lấy mốc trung bình làm điểm 0**: Hệ thống tính toán con số trung bình của toàn bộ khách hàng và coi đó là mốc **0**.
            2. **Khách hàng trên trung bình $\rightarrow$ Số dương**: Những ai mua nhiều hơn, chi tiêu nhiều hơn mức trung bình sẽ nhận giá trị dương (ví dụ: `+1.2`, `+2.5`).
            3. **Khách hàng dưới trung bình $\rightarrow$ Số âm**: Những ai ít mua hơn, chi tiêu ít hơn mức trung bình sẽ nhận giá trị âm (ví dụ: `-0.8`, `-1.5`).
            
            ### ❓ Tại sao không ép dữ liệu về khoảng 0 đến 1?
            * Nếu ép về $0 \rightarrow 1$ (phương pháp Min-Max), khi dữ liệu có một khách hàng cực kỳ cá biệt (ví dụ chi tiêu 100 triệu trong khi tất cả chỉ chi tiêu 1 triệu), toàn bộ khách hàng bình thường khác sẽ bị ép sát về mức `0.01` $\rightarrow$ thuật toán không phân biệt được ai với ai.
            * Chuẩn hóa quanh mốc `0` giúp thuật toán **K-Means / K-Medoids** chạy cực kỳ chính xác vì nó đo khoảng cách từ mỗi khách hàng tới tâm nhóm một cách công bằng nhất.
            """)

        st.markdown("---")
        if st.button("🚀 Bắt đầu tiền xử lý dữ liệu", use_container_width=True):
            with st.spinner("Đang xử lý dữ liệu..."):
                try:
                    X_scaled, scaler, clipped, log_cols = PreprocessingController.preprocess(
                        df, selected_columns
                    )
                except Exception as e:
                    st.error(f"❌ Lỗi tiền xử lý: {e}")
                    return

            # Dọn dẹp bộ nhớ đệm chọn trục biểu đồ cũ để tránh xung đột file mới
            for key in ["2d_x", "2d_y", "3d_x", "3d_y", "3d_z", "labels", "preprocess_cols"]:
                if key in st.session_state:
                    del st.session_state[key]

            st.session_state["X_scaled"] = X_scaled
            st.session_state["selected_columns"] = selected_columns
            st.session_state["preprocess_cols"] = selected_columns
            st.session_state["preprocess_done"] = True
            st.session_state["preprocess_clipped"] = clipped
            st.session_state["preprocess_log_cols"] = log_cols

        # --- Kết quả hiển thị NGOÀI button để không biến mất ---
        if st.session_state.get("preprocess_done"):
            X_scaled = st.session_state["X_scaled"]
            clipped = st.session_state["preprocess_clipped"]
            log_cols = st.session_state["preprocess_log_cols"]
            preprocess_cols = st.session_state.get("preprocess_cols", selected_columns)

            st.success("✅ Tiền xử lý hoàn tất!")

            # Tóm tắt những gì đã xảy ra
            st.markdown("### 📊 Báo cáo kết quả xử lý")

            r1, r2, r3 = st.columns(3)
            with r1:
                status = "🔴 Có điều chỉnh" if clipped > 0 else "🟢 Không có"
                st.metric("Giá trị ngoại lệ bị điều chỉnh", f"{clipped} giá trị", delta=status, delta_color="off")
            with r2:
                if log_cols:
                    st.metric("Log Transformation", f"{len(log_cols)} cột", delta=f"📐 {', '.join(log_cols)}", delta_color="off")
                else:
                    st.metric("Log Transformation", "Không áp dụng")
            with r3:
                st.metric("Chuẩn hóa StandardScaler", f"{len(preprocess_cols)} cột", delta="✅ Hoàn tất", delta_color="off")

            # So sánh trước/sau
            st.markdown("### 🔄 So sánh trước và sau xử lý")
            st.caption("Sau khi chuẩn hóa, tất cả các cột đều nằm quanh mức 0 (trung bình = 0, độ lệch chuẩn = 1). Điều này giúp các cột công bằng như nhau trong thuật toán phân cụm.")

            before_df_display = df[preprocess_cols].describe().round(2)
            before_df_display.rename(index={
                'count': 'Số lượng', 'mean': 'Trung bình', 'std': 'Độ lệch chuẩn',
                'min': 'Nhỏ nhất', '25%': 'Phân vị 25%', '50%': 'Trung vị (50%)',
                '75%': 'Phân vị 75%', 'max': 'Lớn nhất'
            }, inplace=True)

            after_df = pd.DataFrame(X_scaled, columns=preprocess_cols).describe().round(4)
            after_df.rename(index={
                'count': 'Số lượng', 'mean': 'Trung bình', 'std': 'Độ lệch chuẩn',
                'min': 'Nhỏ nhất', '25%': 'Phân vị 25%', '50%': 'Trung vị (50%)',
                '75%': 'Phân vị 75%', 'max': 'Lớn nhất'
            }, inplace=True)

            tab_before, tab_after = st.tabs(["📋 Trước xử lý (dữ liệu gốc)", "✅ Sau xử lý (đã chuẩn hóa)"])
            with tab_before:
                st.dataframe(before_df_display, use_container_width=True)
                st.caption("Chú ý: các cột có thang đo rất khác nhau (Tuổi: 18–70, Tiền: hàng triệu, Recency: 1–365...)")
            with tab_after:
                st.dataframe(after_df, use_container_width=True)
                st.caption("Sau chuẩn hóa: hầu hết giá trị nằm trong khoảng -3 đến +3. Mọi cột đều đã về cùng một thang đo.")

            # Biểu đồ so sánh phân bố trước/sau
            st.markdown("### 📈 Biểu đồ phân bố trước vs. sau chuẩn hóa")
            st.caption("Biểu đồ dưới đây cho thấy hình dạng phân bố của từng cột thay đổi như thế nào sau khi chuẩn hóa.")

            # Hướng dẫn chi tiết cách đọc biểu đồ phân hóa
            with st.expander("❓ Hướng dẫn cách đọc biểu đồ này (Dành cho người mới bắt đầu)", expanded=True):
                st.markdown("""
                Biểu đồ dưới đây được gọi là **Biểu đồ phân bố tần suất (Histogram)**. Nó cho biết mật độ tập trung của khách hàng:
                
                1. **Đọc các trục:**
                   * **Trục ngang (X)**: Giá trị của thuộc tính (ví dụ: Số tuổi từ 18-70, hoặc Số ngày từ 0-365).
                   * **Trục dọc (Y)**: Số lượng khách hàng có giá trị đó. Cột càng cao nghĩa là càng nhiều khách hàng có mức đó.
                
                2. **Đọc các màu sắc:**
                   * 🔴 **Màu Đỏ (Trước xử lý)**: Thể hiện dữ liệu thực tế ban đầu bạn tải lên. Bạn sẽ thấy các cột màu đỏ có thang đo rất lệch nhau giữa các thuộc tính (Tuổi chỉ tới 70, nhưng Số tiền lên tới hàng triệu).
                   * 🔵 **Màu Xanh (Sau chuẩn hóa)**: Thể hiện dữ liệu sau khi đã được đưa về thang đo chuẩn. Bạn sẽ thấy biểu đồ màu xanh của **tất cả các cột** đều dịch chuyển về nằm gọn trong khoảng từ **-3 đến +3** (trung tâm là số 0).
                
                3. **Tại sao hình dáng lại thay đổi?**
                   * Riêng ở cột tiền tệ (Monetary), biểu đồ màu đỏ bị kéo rất dài sang bên phải (do vài khách VIP tiêu quá nhiều tiền). Biểu đồ màu xanh sẽ co lại gọn gàng hơn vì hệ thống đã áp dụng phép toán **Log** để "kéo sát" khoảng cách này lại, giúp thuật toán phân cụm chuẩn xác hơn.
                """)

            after_scaled_df = pd.DataFrame(X_scaled, columns=preprocess_cols)
            for col in preprocess_cols:
                # Xác định tên tiếng Việt trực quan cho tiêu đề biểu đồ
                col_vn = col
                if 'tuoi' in col.lower() or 'age' in col.lower():
                    col_vn = "Tuổi khách hàng"
                elif 'recency' in col.lower() or 'gan_nhat' in col.lower():
                    col_vn = "Số ngày chưa mua lại"
                elif 'frequency' in col.lower() or 'tan_suat' in col.lower() or 'tansuat' in col.lower():
                    col_vn = "Số lần mua hàng"
                elif 'monetary' in col.lower() or 'giatri' in col.lower() or 'gia_tri' in col.lower():
                    col_vn = "Số tiền chi tiêu"

                fig = go.Figure()
                fig.add_trace(go.Histogram(
                    x=df[col], name="🔴 Trước xử lý (Gốc)",
                    marker_color="rgba(239,83,80,0.65)", nbinsx=30
                ))
                fig.add_trace(go.Histogram(
                    x=after_scaled_df[col], name="🔵 Sau chuẩn hóa",
                    marker_color="rgba(66,165,245,0.65)", nbinsx=30
                ))
                fig.update_layout(
                    title=f"Phân tích thuộc tính: {col_vn} ({col})",
                    barmode="overlay",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    height=320,
                    margin=dict(t=50, b=30, l=10, r=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white"),
                    xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
                )
                st.plotly_chart(fig, use_container_width=True)

            st.info("✅ Dữ liệu đã sẵn sàng! Bạn có thể tiếp tục sang **Bước 3: Phân cụm khách hàng**.")