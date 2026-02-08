import pandas as pd
import pyarrow.parquet as pq
import os

PARQUET_FILE = "parquet/yellow_tripdata_2024-01.parquet"
OUTPUT_DIR = "csv"
ROWS_PER_CSV = 100_000

os.makedirs(OUTPUT_DIR, exist_ok=True)

parquet_file = pq.ParquetFile(PARQUET_FILE)

csv_index = 1
rows_written = 0
current_df = []

for batch in parquet_file.iter_batches():
    df = batch.to_pandas()
    current_df.append(df)
    rows_written += len(df)

    if rows_written >= ROWS_PER_CSV:
        out_df = pd.concat(current_df, ignore_index=True)
        out_path = os.path.join(OUTPUT_DIR, f"part_{csv_index}.csv")
        out_df.iloc[:ROWS_PER_CSV].to_csv(out_path, index=False)

        # keep leftover rows for next file
        remainder = out_df.iloc[ROWS_PER_CSV:]
        current_df = [remainder] if not remainder.empty else []
        rows_written = len(remainder)
        csv_index += 1

# write final CSV if anything remains
if current_df:
    out_df = pd.concat(current_df, ignore_index=True)
    out_path = os.path.join(OUTPUT_DIR, f"part_{csv_index}.csv")
    out_df.to_csv(out_path, index=False)

print("Conversion complete.")
