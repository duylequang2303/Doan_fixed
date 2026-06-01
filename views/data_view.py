import streamlit as st
from controllers.data_controller import DataController


class DataView:
    @staticmethod
    def render():
        st.header("1. Tải dữ liệu")
        uploaded_file = st.file_uploader("Chọn file CSV", type=["csv"])
        st.subheader("📂 Bước 1: Tải dữ liệu")
        with st.expander("📘 Giải thích bước này", expanded=True):
            st.markdown("""
        ### Tại sao cần tải dữ liệu?
        Dữ liệu là đầu vào của toàn bộ quá trình phân cụm khách hàng.

        ### Bước này hoạt động như thế nào?
        - Người dùng tải file CSV.
        - Hệ thống đọc dữ liệu bằng pandas.
        - Hiển thị dữ liệu để người dùng kiểm tra.
            """)
            
        if uploaded_file is not None:
            try:
                df = DataController.load_data(uploaded_file)
            except Exception as e:
                st.error(f"Không đọc được file CSV: {e}")
                return

            if df.empty:
                st.error("File CSV đang rỗng. Hãy chọn file có dữ liệu.")
                return

            st.session_state["df"] = df
            st.markdown("### 📊 Tổng quan nhanh tập dữ liệu")
            
            # Tạo 4 cột để hiển thị các chỉ số quan trọng nhất
            col1, col2, col3, col4 = st.columns(4)
            
            # Tính toán các chỉ số nhanh
            total_customers = df.shape[0]
            
            # Tìm xem có các cột tương ứng không để tính toán hiển thị trực quan
            age_col = next((c for c in df.columns if 'tuoi' in c.lower() or 'age' in c.lower()), None)
            recency_col = next((c for c in df.columns if 'recency' in c.lower() or 'gan_nhat' in c.lower() or 'gannhat' in c.lower()), None)
            frequency_col = next((c for c in df.columns if 'frequency' in c.lower() or 'tansuat' in c.lower() or 'tan_suat' in c.lower()), None)
            monetary_col = next((c for c in df.columns if 'monetary' in c.lower() or 'giatri' in c.lower() or 'gia_tri' in c.lower()), None)
            
            with col1:
                st.metric("👥 Tổng số khách hàng", f"{total_customers:,} người")
            with col2:
                if age_col:
                    avg_age = int(df[age_col].mean())
                    st.metric("🎂 Độ tuổi trung bình", f"{avg_age} tuổi")
                else:
                    st.metric("🎂 Độ tuổi trung bình", "N/A")
            with col3:
                if recency_col:
                    avg_rec = int(df[recency_col].mean())
                    st.metric("📅 Ngày chưa mua hàng (TB)", f"{avg_rec} ngày")
                else:
                    st.metric("📅 Ngày chưa mua hàng (TB)", "N/A")
            with col4:
                if monetary_col:
                    avg_mon = int(df[monetary_col].mean())
                    st.metric("💰 Chi tiêu trung bình", f"{avg_mon:,.0f} đ".replace(",", "."))
                else:
                    st.metric("💰 Chi tiêu trung bình", "N/A")
            
            # Hiển thị trạng thái dữ liệu thiếu
            missing = df.isnull().sum()
            if missing.any():
                st.warning(f"⚠️ Có {missing.sum()} giá trị thiếu ở các cột: {list(missing[missing>0].index)}")
            else:
                st.success("✅ Tuyệt vời! Dữ liệu đầy đủ, không có giá trị thiếu.")

            # Hiển thị 5 dòng dữ liệu mẫu để trực quan hóa cấu trúc file
            with st.expander("👀 Xem 5 dòng dữ liệu mẫu đầu tiên", expanded=True):
                st.dataframe(df.head(), use_container_width=True)
                st.caption(f"Kích thước file: {df.shape[0]} dòng (khách hàng), {df.shape[1]} cột (thuộc tính).")
            
            # Việt hóa bảng describe và dịch tên cột sang tiếng Việt dễ hiểu
            with st.expander("📈 Xem chi tiết hành vi mua sắm của tập khách hàng (Bảng phân tích dịch nghĩa)", expanded=False):
                # Tạo bản sao để không ảnh hưởng dữ liệu gốc
                desc = df[selected_columns].describe().round(2) if 'selected_columns' in locals() else df.describe().round(2)
                
                # Dịch tên các cột sang tiếng Việt dễ hiểu
                column_translation = {
                    'Tuoi': 'Tuổi khách hàng',
                    'Age': 'Tuổi khách hàng',
                    'NgayGanNhat_Recency': 'Số ngày chưa mua lại (Recency)',
                    'TanSuatMuaHang_Frequency': 'Số lần mua hàng (Frequency)',
                    'GiaTri_Monetary': 'Số tiền đã chi tiêu (Monetary)',
                    'recency': 'Số ngày chưa mua lại',
                    'frequency': 'Số lần mua hàng',
                    'monetary': 'Số tiền đã chi tiêu'
                }
                desc.rename(columns=column_translation, inplace=True)
                
                # Dịch các chỉ số thống kê sang ngôn ngữ đời thường
                translation_dict = {
                    'count': 'Tổng số lượng khách hàng',
                    'mean': 'Con số trung bình phổ biến',
                    'std': 'Mức độ chênh lệch (giữa các khách hàng)',
                    'min': 'Mức thấp nhất ghi nhận',
                    '25%': 'Nhóm thấp (25% khách hàng dưới mức này)',
                    '50%': 'Nhóm trung bình (50% khách hàng dưới mức này)',
                    '75%': 'Nhóm cao (75% khách hàng dưới mức này)',
                    'max': 'Mức cao nhất ghi nhận'
                }
                desc.rename(index=translation_dict, inplace=True)
                st.dataframe(desc, use_container_width=True)
                
                col_tip, col_calc = st.columns([2, 1])
                with col_tip:
                    st.info("""
                    💡 **Hướng dẫn đọc bảng cực kỳ đơn giản**:
                    * **Con số trung bình phổ biến**: Cho biết chân dung của một khách hàng bình thường ở cửa hàng bạn.
                    * **Mức độ chênh lệch**: Số này càng lớn chứng tỏ khách hàng của bạn mua sắm rất không đều nhau (người mua cực nhiều, người mua cực ít).
                    * **Các nhóm 25%, 50%, 75%**: Giúp bạn chia khách hàng thành các mức Thấp - Trung bình - Cao để dễ hình dung phân khúc.
                    """)
                with col_calc:
                    st.markdown("") # tạo khoảng trống căn lề
                    with st.popover("🧮 Xem các chỉ số này được tính thế nào?"):
                        st.markdown("""
                        ### Cách tính các con số thống kê:
                        
                        * **Con số trung bình**: 
                          `Tổng tất cả giá trị` chia cho `Tổng số khách hàng`.
                          
                        * **Mức độ chênh lệch (Độ lệch chuẩn)**: 
                          Đo xem dữ liệu của từng khách hàng có bị lệch xa so với con số trung bình chung hay không.
                          
                        * **Các mốc 25% - 50% - 75%**: 
                          Hãy tưởng tượng bạn xếp hàng **1.000 khách hàng** theo thứ tự từ thấp đến cao (ví dụ từ người chi tiêu ít nhất đến nhiều nhất):
                          - **Thấp nhất**: Người đứng đầu hàng.
                          - **Mốc 25% (Nhóm thấp)**: Giá trị của người đứng ở vị trí thứ 250.
                          - **Mốc 50% (Trung vị)**: Giá trị của người đứng ở giữa hàng (vị trí thứ 500).
                          - **Mốc 75% (Nhóm cao)**: Giá trị của người đứng ở vị trí thứ 750.
                          - **Cao nhất**: Người đứng cuối hàng.
                        """)
        