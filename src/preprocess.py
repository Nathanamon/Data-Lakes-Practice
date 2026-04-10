import argparse
from pathlib import Path

import pandas as pd
import numpy as np
from collections import Counter
from sklearn.preprocessing import LabelEncoder


def preprocess_data(data_file: str, output_dir: str) -> None:
    """
    Preprocess raw protein sequence data for model training.

    This function loads the raw data, cleans it, encodes labels, and splits
    it into train/validation/test sets. The split strategy must handle the
    extreme class imbalance in the Pfam dataset.

    Parameters
    ----------
    data_file : str
        Path to the combined raw data CSV file.
    output_dir : str
        Directory where processed files will be saved.

    Steps
    -----
    1. Load the data with pandas
    2. Remove rows with missing values
    3. Encode the 'family_accession' column with LabelEncoder
    4. Design and implement a split strategy that handles class imbalance
    5. Save train.csv, val.csv, and test.csv to output_dir

    Notes
    -----
    sklearn's train_test_split with stratify will fail on this dataset
    because some classes have only one sample. You need to implement
    a custom strategy.
    """
    data_path = Path(data_file)
    output_path = Path(output_dir)

    # 1. Load the data with pandas
    data = pd.read_csv("data/bronze/combined_data.csv")

    # 2. Remove rows with missing values
    data = data.dropna()

    # 3. Encode the 'family_accession' column with LabelEncoder
    le = LabelEncoder()
    data["family_accession"] = le.fit_transform(data["family_accession"])

    # 4. Design and implement a split strategy that handles class imbalance
    """
    La stratégie qui sera mise en place dépendra de la distribution des données avec priorité au test / val set.
    - pour une classe avec 1 seule séquence -> train car impossible de diviser 
    - pour une classe avec 2 séquence -> 1 train, 1 test
    - pour une classe avec 3+ séquences -> stratified split 75/15/15
    """

    def stratify_split_pfam(
        data: pd.DataFrame,
        
        train_size: float = 0.75,
        val_size: float = 0.15,
        test_size: float = 0.15,
        random_state: int = 42,
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

        class1 = data[data['family_accession'] == 1]
        class2 = data[data['family_accession'] == 2]
        class3 = data[data['family_accession'] >= 3]

        




if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Preprocess Pfam data.")
    parser.add_argument("--data_file", type=str, required=True)
    parser.add_argument("--output_dir", type=str, required=True)

    args = parser.parse_args()

    preprocess_data(args.data_file, args.output_dir)
