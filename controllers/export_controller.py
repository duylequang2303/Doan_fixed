from utils.export_manager import ExportManager


class ExportController:
    @staticmethod
    def export_csv(df, filename="clustered_results.csv"):
        return ExportManager.to_csv(df, filename)

    @staticmethod
    def export_excel(df, filename="clustered_results.xlsx"):
        return ExportManager.to_excel(df, filename)