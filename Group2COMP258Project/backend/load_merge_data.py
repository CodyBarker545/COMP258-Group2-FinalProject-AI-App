#Script to load csv files into separate dataframes and merge them into one

# -- Important --
# No need to run this script if merged_svc_data_2020_2024.parquet already exists in the data folder.

# If you need to re-generate the merged file, please create data folder and download three files 
# listed below from 
# https://open.toronto.ca/dataset/traffic-volumes-midblock-vehicle-speed-volume-and-classification-counts/
# and run this script.

import os
import pandas as pd

print("Loading and merging data...")

#Defining data directory
data_dir = os.path.join(os.path.dirname(__file__), "data")

#Loading datasets
df_speed = pd.read_csv(os.path.join(data_dir, "svc_raw_data_speed_2020_2024.csv"))
df_volume = pd.read_csv(os.path.join(data_dir, "svc_raw_data_volume_2020_2024.csv"))
df_class = pd.read_csv(os.path.join(data_dir, "svc_raw_data_class_2020_2024.csv"))

#Converting timestamps to datetime objects
df_speed["time_start"] = pd.to_datetime(df_speed["time_start"])
df_speed["time_end"] = pd.to_datetime(df_speed["time_end"])

df_volume["time_start"] = pd.to_datetime(df_volume["time_start"])
df_volume["time_end"] = pd.to_datetime(df_volume["time_end"])

df_class["time_start"] = pd.to_datetime(df_class["time_start"])
df_class["time_end"] = pd.to_datetime(df_class["time_end"])

#Merging datasets on common columns

#Merging volume and class data first
df_merged = pd.merge(
    df_volume,
    df_class,
    on=["count_id", "location_name", "longitude", "latitude",
        "centreline_id", "time_start", "time_end", "direction"],
    how="outer",
    suffixes=("", "_class")
)

#Adding speed
df_merged = pd.merge(
    df_merged,
    df_speed,
    on=["count_id", "location_name", "longitude", "latitude",
        "centreline_id", "time_start", "time_end", "direction"],
    how="outer",
    suffixes=("", "_speed")
)

print("Data loading and merging completed.")

#Checking merged dataframe
print("\nMerged Dataframe Preview:")
print(df_merged.head())
print(f"Merged dataframe shape: {df_merged.shape}")


#Saving merged dataframe to parquet file
print("\nSaving merged dataframe to parquet file...")
output_path = os.path.join(data_dir, "merged_svc_data_2020_2024.parquet")
df_merged.to_parquet(output_path, index=False)
print(f"Merged dataframe saved to {output_path}")