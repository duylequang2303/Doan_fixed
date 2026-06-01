import streamlit as st
from utils.export_manager import ExportManager


class ExportView:
    @staticmethod
    def render():
        if "result_df" not in st.session_state:
            return

        st.header("5. Xuất kết quả")

        df = st.session_state.get("result_df")
        summary = st.session_state.get("cluster_summary")
        interp = st.session_state.get("cluster_interpretations", {})

        col1, col2 = st.columns(2)
        with col1:
            csv = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button("⬇️ Tải CSV", csv, "ket_qua_phan_cum.csv", "text/csv")
        with col2:
            if summary is not None:
                xlsx = ExportManager.to_excel(df, summary, interp)
                st.download_button(
                    "⬇️ Tải Excel (đầy đủ)",
                    xlsx,
                    "ket_qua_phan_cum.xlsx",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )