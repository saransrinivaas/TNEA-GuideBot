import pandas as pd
import re

def research():
    df = pd.read_csv('tnea_cutoff_all_pages.csv')
    
    # Departments
    depts = sorted(df['Department'].unique().tolist())
    print("---DEPARTMENTS---")
    for d in depts:
        print(d)
        
    # Colleges/Cities
    # Heuristic: The city is often the last part of the 'College Name' before the pincode or after a comma
    colleges = df['College Name'].unique().tolist()
    print("\n---SAMPLED COLLEGES---")
    for c in colleges[:50]:
        print(c)

if __name__ == "__main__":
    research()
