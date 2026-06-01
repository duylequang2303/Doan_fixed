from models.preprocessing import Preprocessor


class PreprocessingController:
    @staticmethod
    def preprocess(df, selected_columns):
        return Preprocessor.process(df, selected_columns)