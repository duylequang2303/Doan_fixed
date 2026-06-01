from models.data_loader import DataLoader


class DataController:
    @staticmethod
    def load_data(uploaded_file):
        return DataLoader.load_csv(uploaded_file)