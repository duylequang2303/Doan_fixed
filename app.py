import warnings
# 1. Ẩn toàn bộ cảnh báo của Python (bao gồm cả DeprecationWarning từ thư viện thứ 3)
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=UserWarning)

import os
# 2. Thiết lập cấu hình Streamlit để tắt các cảnh báo deprecation ở mức terminal
os.environ["STREAMLIT_CLIENT_SHOW_ERROR_DETAILS"] = "false"

from views.main_view import MainView

if __name__ == "__main__":
    app = MainView()
    app.run()