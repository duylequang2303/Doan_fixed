class Insights:
    @staticmethod
    def generate(silhouette_score):
        if silhouette_score >= 0.7:
            return "Phân cụm rất tốt, các cụm tách biệt rõ ràng."
        elif silhouette_score >= 0.5:
            return "Phân cụm tốt, kết quả đáng tin cậy."
        elif silhouette_score >= 0.25:
            return "Phân cụm ở mức chấp nhận được."
        else:
            return "Phân cụm chưa tốt, nên thử số cụm khác hoặc tiền xử lý lại dữ liệu."