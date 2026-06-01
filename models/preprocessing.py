import numpy as np
import pandas as pd

from sklearn.preprocessing import StandardScaler


class Preprocessor:
    @staticmethod
    def process(df, selected_columns):
        if not selected_columns:
            raise ValueError("Bạn phải chọn ít nhất 1 cột số để tiền xử lý.")

        X = df[selected_columns].copy()

        # Chuyển dữ liệu sang numeric
        X = X.apply(pd.to_numeric, errors='coerce')

        # Xử lý missing values
        X = X.fillna(X.mean())

        if X.isna().any().any():
            raise ValueError("Dữ liệu có cột rỗng/không chuyển được sang số. Hãy chọn cột numeric hợp lệ.")

        # Xử lý outlier bằng IQR
        clipped = 0
        for column in X.columns:
            Q1 = X[column].quantile(0.25)
            Q3 = X[column].quantile(0.75)
            IQR = Q3 - Q1

            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR

            clipped += int(((X[column] < lower) | (X[column] > upper)).sum())
            X[column] = X[column].clip(lower, upper)

        # Log Transformation cho cột Monetary
        log_cols = []
        for col in X.columns:
            if any(k in col.lower() for k in ["monetary", "giatri", "gia_tri", "doanhthu"]):
                X[col] = np.log1p(X[col].clip(lower=0))
                log_cols.append(col)

        # Standard Scaling
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        return X_scaled, scaler, clipped, log_cols