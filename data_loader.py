import pandas as pd
import numpy as np

def load_and_preprocess_cutoff(file_path):
    """
    Loads the TNEA cutoff CSV, cleans it, and normalizes community cutoff columns.
    """
    df = pd.read_csv(file_path)
    
    # Define cutoff columns
    cutoff_cols = ["BC Cutoff", "OC Cutoff", "MBC Cutoff", "SC Cutoff", "ST Cutoff"]
    
    # Normalize cutoff columns: convert to numeric, treat errors as NaN
    for col in cutoff_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    # Standardize column names for easier access (short names)
    column_mapping = {
        "BC Cutoff": "BC",
        "OC Cutoff": "OC",
        "MBC Cutoff": "MBC",
        "SC Cutoff": "SC",
        "ST Cutoff": "ST",
        "Department": "course",
        "College Name": "college",
        "Councelling Code": "code"
    }
    df = df.rename(columns=column_mapping)
    
    # Preserve original order as ranking priority
    df['rank_priority'] = range(len(df))
    
    # Handle missing values: 0 indicates 'open chance'
    df.fillna(0, inplace=True)
    
    return df

if __name__ == "__main__":
    test_path = "tnea_cutoff_all_pages.csv"
    processed_df = load_and_preprocess_cutoff(test_path)
    print(processed_df.head())
    print(f"Total processed rows: {len(processed_df)}")
