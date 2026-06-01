import streamlit as st

from views.data_view import DataView
from views.preprocessing_view import PreprocessingView
from views.clustering_view import ClusteringView
from views.evaluation_view import EvaluationView
from views.export_view import ExportView


class MainView:
    def run(self):
        st.set_page_config(
            page_title="Phân Phân Khúc Khách Hàng",
            layout="wide",
            initial_sidebar_state="expanded"
        )

        # Áp dụng Custom CSS để giao diện trông sang xịn mịn và bớt "đen thùi lùi" đơn điệu
        st.markdown("""
        <style>
            /* Màu nền tổng thể có chiều sâu hơn (Soft Dark-Blue) */
            .stApp {
                background: linear-gradient(135deg, #0e1117 0%, #161b22 100%);
                color: #e6edf3;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            /* Làm tiêu đề chính dạng Gradient màu sắc rực rỡ */
            .main-title {
                background: linear-gradient(90deg, #ff7e5f 0%, #feb47b 50%, #4facfe 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-weight: 800;
                font-size: 2.8rem;
                padding-bottom: 0.5rem;
                text-shadow: 0px 4px 12px rgba(0,0,0,0.1);
            }
            
            /* Định dạng các khối chứa (Cards) */
            div[data-testid="stExpander"], div.stAlert {
                border-radius: 12px !important;
                border: 1px solid rgba(255, 255, 255, 0.08) !important;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2) !important;
                background-color: rgba(30, 35, 45, 0.6) !important;
                backdrop-filter: blur(10px);
            }
            
            /* Làm nổi bật thanh bên (Sidebar) */
            section[data-testid="stSidebar"] {
                background-color: #0b0e14 !important;
                border-right: 1px solid rgba(255, 255, 255, 0.05);
            }
            
            /* Định dạng các nút bấm chính */
            .stButton>button {
                border-radius: 8px !important;
                background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%) !important;
                color: white !important;
                font-weight: 600 !important;
                border: none !important;
                box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3) !important;
                transition: all 0.3s ease !important;
            }
            
            .stButton>button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(79, 172, 254, 0.5) !important;
            }
            
            /* Các tab biểu đồ trông sạch sẽ và hiện đại hơn */
            button[data-baseweb="tab"] {
                font-size: 1rem !important;
                font-weight: 600 !important;
                color: #8b949e !important;
            }
            
            button[data-baseweb="tab"][aria-selected="true"] {
                color: #58a6ff !important;
                border-bottom-color: #58a6ff !important;
            }
        </style>
        """, unsafe_allow_html=True)

        st.markdown('<h1 class="main-title">🎯 Hệ Thống Phân Khúc Khách Hàng Doanh Nghiệp</h1>', unsafe_allow_html=True)
        st.markdown("---")

        # Khởi tạo bước hiện tại nếu chưa có
        if "current_step" not in st.session_state:
            st.session_state["current_step"] = "1. Tải dữ liệu"

        with st.sidebar:
            st.header("📍 Các bước thực hiện")
            
            # Kiểm tra trạng thái mở khóa các bước tiếp theo
            has_data = "df" in st.session_state
            has_scaled = "X_scaled" in st.session_state
            has_labels = "labels" in st.session_state

            # Tạo danh sách các bước có trạng thái khóa/mở khóa rõ ràng
            steps = ["1. Tải dữ liệu"]
            
            if has_data:
                steps.append("2. Tiền xử lý dữ liệu")
            else:
                steps.append("🔒 2. Tiền xử lý dữ liệu (Chưa có dữ liệu)")
                
            if has_scaled:
                steps.append("3. Phân cụm khách hàng")
            else:
                steps.append("🔒 3. Phân cụm khách hàng (Chưa tiền xử lý)")
                
            if has_labels:
                steps.append("4. Đánh giá chất lượng")
                steps.append("5. Xuất kết quả báo cáo")
            else:
                steps.append("🔒 4. Đánh giá chất lượng (Chưa phân cụm)")
                steps.append("🔒 5. Xuất kết quả (Chưa phân cụm)")

            # Xác định index hiện tại trong danh sách 'steps' dựa trên 'current_step' đã lưu
            default_index = 0
            for idx, step_name in enumerate(steps):
                # Nếu bước đã lưu nằm trong tên hiển thị (bao gồm cả icon khóa nếu có)
                if st.session_state["current_step"] in step_name:
                    default_index = idx
                    break

            # Sử dụng callback hoặc kiểm tra tương tác để lưu lại bước được click chọn
            selected_step_raw = st.radio(
                "Chọn bước làm việc:",
                steps,
                index=default_index,
                key="step_navigation_radio"
            )

            # Phân tích và chuyển đổi từ nhãn hiển thị thô sang nhãn chuẩn lưu trong session_state
            if "1. Tải dữ liệu" in selected_step_raw:
                selected_step = "1. Tải dữ liệu"
            elif "2. Tiền xử lý" in selected_step_raw:
                selected_step = "2. Tiền xử lý dữ liệu"
            elif "3. Phân cụm" in selected_step_raw:
                selected_step = "3. Phân cụm khách hàng"
            elif "4. Đánh giá" in selected_step_raw:
                selected_step = "4. Đánh giá chất lượng"
            elif "5. Xuất kết quả" in selected_step_raw:
                selected_step = "5. Xuất kết quả báo cáo"
            else:
                selected_step = "1. Tải dữ liệu"

            # Cập nhật lại trạng thái bước đã chọn vào session_state để ghi nhớ cho lần render tiếp theo
            if st.session_state["current_step"] != selected_step:
                st.session_state["current_step"] = selected_step
                st.rerun()

            st.markdown("---")
            st.header("⚙️ Hệ thống")
            if st.button("🔄 Làm mới toàn bộ (Reset)", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.session_state["current_step"] = "1. Tải dữ liệu"
                st.rerun()

        # Hiển thị view tương ứng dựa trên bước được chọn ở Sidebar
        if selected_step == "1. Tải dữ liệu":
            DataView.render()
            if has_data:
                st.markdown("---")
                if st.button("👉 Tiếp tục sang Bước 2: Tiền xử lý dữ liệu", use_container_width=True):
                    # Tự động nhảy sang bước tiếp theo trong lần render tới
                    st.info("Hãy chọn '2. Tiền xử lý dữ liệu' ở thanh bên trái (Sidebar) để tiếp tục.")
                    
        elif selected_step == "2. Tiền xử lý dữ liệu":
            if not has_data:
                st.warning("⚠️ Vui lòng hoàn thành tải dữ liệu ở bước 1 trước.")
            else:
                PreprocessingView.render()
                if has_scaled:
                    st.markdown("---")
                    st.info("💡 Bạn có thể tiếp tục chọn '3. Phân cụm khách hàng' ở thanh bên trái để phân nhóm.")

        elif selected_step == "3. Phân cụm khách hàng":
            if not has_scaled:
                st.warning("⚠️ Vui lòng tiền xử lý dữ liệu ở bước 2 trước.")
            else:
                ClusteringView.render()
                if has_labels:
                    st.markdown("---")
                    st.info("💡 Bạn có thể tiếp tục chọn '4. Đánh giá chất lượng' ở thanh bên trái để xem biểu đồ chi tiết.")

        elif selected_step == "4. Đánh giá chất lượng":
            if not has_labels:
                st.warning("⚠️ Vui lòng chạy phân cụm ở bước 3 trước.")
            else:
                EvaluationView.render()

        elif selected_step == "5. Xuất kết quả báo cáo":
            if not has_labels:
                st.warning("⚠️ Vui lòng chạy phân cụm ở bước 3 trước.")
            else:
                ExportView.render()