import pandas as pd


class DataLoader:
    @staticmethod
    def load_csv(uploaded_file):
        return pd.read_csv(uploaded_file)