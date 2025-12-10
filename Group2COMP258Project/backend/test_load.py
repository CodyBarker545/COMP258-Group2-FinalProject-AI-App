import pandas as pd

df = pd.read_parquet("data/merged_svc_data_2020_2024.parquet")


print("Loaded merged dataframe preview:")
print(df.head())
print(f"Loaded merged dataframe shape: {df.shape}")
print(f"Columns in the dataframe: {df.columns.tolist()}")

df["direction"].unique()
print(f"Unique values in 'direction' column: {df['direction'].unique()}")
