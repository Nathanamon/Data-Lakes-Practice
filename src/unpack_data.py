import argparse
from pathlib import Path

import pandas as pd


def unpack_data(input_dir: str, output_file: str) -> None:
    """
    Combine multiple CSV files from a directory into a single CSV file.

    This function reads all CSV files in the input directory, concatenates
    them into a single DataFrame, and saves the result to the output path.

    Parameters
    ----------
    input_dir : str
        Path to the directory containing the CSV files to combine.
    output_file : str
        Path where the combined CSV file will be saved.

    Steps
    -----
    1. List all files in the input directory
    2. Filter to keep only .csv files
    3. Read each CSV file into a pandas DataFrame
    4. Concatenate all DataFrames
    5. Save the combined DataFrame to output_file
    """
    input_path = Path(input_dir)
    output_path = Path(output_file)

    # 1. List all files recursively in the input directory (including subdirectories)
    # 2. Keep only actual files (no .csv extension expected)
    all_files = [f for f in input_path.rglob("*") if f.is_file()]

    # 3. Read each file as a CSV into a pandas DataFrame
    dataframes = [pd.read_csv(f) for f in all_files]

    # 4. Concatenate all DataFrames
    combined_df = pd.concat(dataframes, ignore_index=True)

    # 5. Save the combined DataFrame to output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    combined_df.to_csv(output_path, index=False)
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Unpack and combine CSV files.")
    parser.add_argument("--input_dir", type=str, default="data/bronze")
    parser.add_argument("--output_file", type=str, default="data/bronze/combined_data.csv")

    args = parser.parse_args()  

    unpack_data(args.input_dir, args.output_file)
