import pandas as pd


class ClusterAnalysis:
    @staticmethod
    def summarize_clusters(df, selected_columns):
        """
        Tính giá trị trung bình của các thuộc tính theo từng cụm.
        """
        if "Cluster" not in df.columns:
            raise ValueError("Dữ liệu chưa có cột Cluster.")

        valid_columns = [col for col in selected_columns if col in df.columns]

        if not valid_columns:
            raise ValueError("Không có cột hợp lệ để phân tích cụm.")

        summary = df.groupby("Cluster")[valid_columns].mean().round(2)
        summary["SoLuongKhachHang"] = df.groupby("Cluster").size()

        return summary

    @staticmethod
    def interpret_clusters(summary):
        """
        Phân tích hành vi khách hàng của từng cụm dựa trên các giá trị trung bình RFM
        để gán nhãn phân khúc tiếp thị chuẩn xác, không bao giờ bị trùng lặp tên nhóm.
        """
        interpretations = {}
        columns = list(summary.columns)

        recency_col = ClusterAnalysis._find_column(
            columns,
            ["recency", "ngaygannhat", "ngay_gan_nhat"]
        )

        frequency_col = ClusterAnalysis._find_column(
            columns,
            ["frequency", "tansuat", "tan_suat", "solanmua", "so_lan_mua"]
        )

        monetary_col = ClusterAnalysis._find_column(
            columns,
            ["monetary", "giatri", "gia_tri", "doanhthu", "doanh_thu"]
        )

        # Nếu tìm đủ 3 cột RFM
        if recency_col and frequency_col and monetary_col:
            # 1. Tính toán giá trị trung bình của toàn bộ tập dữ liệu để làm mốc so sánh
            # Ở đây chúng ta tính trung bình của các tâm cụm để làm mốc tương đối
            r_mid = summary[recency_col].median()
            f_mid = summary[frequency_col].median()
            m_mid = summary[monetary_col].median()

            # 2. Xếp hạng từng cụm (từ 1 đến số cụm) để tính điểm ưu tiên
            # R thấp = tốt = rank nhỏ
            r_rank = summary[recency_col].rank(ascending=True) 
            # F cao = tốt = rank nhỏ (cho dễ tính tổng)
            f_rank = summary[frequency_col].rank(ascending=False)
            # M cao = tốt = rank nhỏ
            m_rank = summary[monetary_col].rank(ascending=False)

            # Tính điểm tổng hợp: cụm nào có tổng rank nhỏ nhất là VIP nhất, lớn nhất là tệ nhất
            total_rank = {}
            for cid in summary.index:
                total_rank[cid] = r_rank[cid] + f_rank[cid] + m_rank[cid]

            # Sắp xếp các cụm từ tốt nhất đến kém nhất dựa trên tổng rank
            sorted_by_quality = sorted(total_rank, key=lambda c: total_rank[c])
            vip_cluster_id = sorted_by_quality[0]
            lost_cluster_id = sorted_by_quality[-1]

            # Danh sách nhãn phân khúc tiếp thị (đã dịch nghĩa)
            assigned_labels = {}

            for cid in summary.index:
                r_val = summary.loc[cid, recency_col]
                f_val = summary.loc[cid, frequency_col]
                m_val = summary.loc[cid, monetary_col]

                # So sánh giá trị của cụm này với mốc trung vị
                is_recent = r_val < r_mid
                is_frequent = f_val >= f_mid
                is_high_spending = m_val >= m_mid

                # Phân loại dựa trên ma trận RFM
                if cid == vip_cluster_id:
                    label = "Khách hàng VIP"
                    reason = "Nhóm khách hàng tinh hoa nhất của bạn: Mới mua gần đây, mua thường xuyên liên tục và chi tiêu cực kỳ nhiều. Hãy tặng đặc quyền VIP, quà tri ân và chương trình chăm sóc cá nhân hóa."
                elif cid == lost_cluster_id:
                    label = "Khách hàng đã rời bỏ"
                    reason = "Nhóm khách hàng đã quá lâu chưa quay lại, tần suất mua cực thấp và chi tiêu rất ít. Khó cứu vãn, chỉ nên remarketing tự động với chi phí thấp."
                elif is_recent and is_frequent and not is_high_spending:
                    label = "Khách hàng mua thường xuyên giá trị thấp"
                    reason = "Khách hàng mua hàng rất đều đặn và gần đây nhưng giá trị giỏ hàng còn nhỏ. Nên áp dụng chính sách bán chéo, bán combo sản phẩm để tăng số tiền chi tiêu."
                elif is_recent and not is_frequent and is_high_spending:
                    label = "Khách hàng tiềm năng chi tiêu lớn"
                    reason = "Khách hàng mới giao dịch gần đây, chi tiêu số tiền lớn nhưng chưa mua nhiều lần. Cần chăm sóc sau bán hàng thật tốt, gửi voucher khuyến khích mua lần thứ 2, thứ 3."
                elif is_recent and not is_frequent and not is_high_spending:
                    label = "Khách hàng mới trải nghiệm"
                    reason = "Nhóm mới giao dịch gần đây, lượng đơn và số tiền còn ít. Cần gửi tài liệu hướng dẫn, chương trình chào mừng thành viên mới để giữ chân họ."
                elif not is_recent and is_frequent and is_high_spending:
                    label = "Khách VIP cũ cần níu kéo"
                    reason = "Khách hàng từng mua rất nhiều và chi tiêu lớn nhưng đã lâu không quay lại. Cực kỳ quan trọng! Cần có nhân viên gọi điện trực tiếp, gửi quà tri ân đặc biệt hoặc ưu đãi giảm giá độc quyền để kích hoạt lại."
                elif not is_recent and is_frequent and not is_high_spending:
                    label = "Khách hàng trung thành có dấu hiệu nguội lạnh"
                    reason = "Nhóm mua nhiều lần trong quá khứ nhưng thời gian gần đây chưa mua lại. Nên gửi thông báo sản phẩm mới, tin nhắn nhắc nhở kèm ưu đãi cá nhân."
                elif not is_recent and not is_frequent and is_high_spending:
                    label = "Khách mua số lượng lớn thỉnh thoảng ghé thăm"
                    reason = "Nhóm thỉnh thoảng mới mua nhưng mỗi lần mua đều chi nhiều tiền. Nên giới thiệu các gói ưu đãi mua sỉ, chính sách chiết khấu số lượng lớn."
                else: # not is_recent and not is_frequent and not is_high_spending
                    label = "Khách hàng đang ngủ đông"
                    reason = "Nhóm đã lâu không mua hàng, tần suất và chi tiêu đều dưới trung bình. Nên tự động gửi email/tin nhắn thông báo ưu đãi định kỳ định vị thương hiệu."

                assigned_labels[cid] = (label, reason)

            # 3. Rà soát trùng lặp nhãn (Nếu có trùng nhãn do dữ liệu biên độ hẹp, thêm hậu tố phân biệt)
            used_labels = {}
            for cid in summary.index:
                label, reason = assigned_labels[cid]
                if label in used_labels:
                    # Nếu bị trùng tên, thêm chỉ số phụ để phân biệt
                    suffix = used_labels[label] + 1
                    used_labels[label] = suffix
                    
                    # Cập nhật nhãn phân biệt
                    # Ví dụ: "Khách hàng tiềm năng (Nhóm B)"
                    new_label = f"{label} (Nhóm {chr(64 + suffix)})"
                    interpretations[cid] = {
                        "TenCum": new_label,
                        "NhanXet": reason + f" *(Lưu ý: Nhóm này có đặc điểm hành vi tương đồng với nhóm {label} nhưng có các chỉ số chi tiết khác biệt).* "
                    }
                else:
                    used_labels[label] = 1
                    interpretations[cid] = {
                        "TenCum": label,
                        "NhanXet": reason
                    }
        else:
            # Fallback khi không tìm được cột RFM
            for idx, cluster_id in enumerate(summary.index):
                interpretations[cluster_id] = {
                    "TenCum": f"Phân khúc khách hàng {chr(65 + idx)}",
                    "NhanXet": "Hành vi của nhóm có sự đặc thù về các chỉ số cơ bản, cần kết hợp xem bảng số liệu trung bình để đề xuất chiến dịch marketing chi tiết."
                }

        return interpretations

    @staticmethod
    def _find_column(columns, keywords):
        """
        Tìm tên cột theo từ khóa, không phân biệt hoa thường.
        """
        normalized_columns = {
            col: col.lower().replace(" ", "").replace("-", "").replace("_", "")
            for col in columns
        }

        for col, normalized in normalized_columns.items():
            for keyword in keywords:
                keyword = keyword.lower().replace(" ", "").replace("-", "").replace("_", "")
                if keyword in normalized:
                    return col

        return None