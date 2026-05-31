import pandas as pd
import numpy as np

def load_data_hr(filepath):
    df = pd.read_csv(filepath)
    if 'Rank' in df.columns:
        df = df.drop(columns=['Rank'])
    return df
def hitung_saw(df, weights, criteria_cols):
    attr = [1 if c == 'Local Purchasing Power Index' else 0 for c in criteria_cols]

    matrix_x = df[criteria_cols].values
    m, n = matrix_x.shape
    matrix_r = np.zeros((m, n))

    # Normalisasi
    for j in range(n):
        if attr[j] == 1:
            matrix_r[:, j] = matrix_x[:, j] / np.max(matrix_x[:, j])
        else:
            matrix_r[:, j] = np.min(matrix_x[:, j]) / matrix_x[:, j]

    # Preferensi
    v_score = np.dot(matrix_r, weights)
    
    df_result = df.copy()
    df_result['Score'] = v_score
    return df_result, matrix_r