import pandas as pd
df = pd.read_csv('tnea_cutoff_all_pages.csv')
s = df[df['College Name'].str.contains('Sri Krishna', case=False, na=False)]['College Name'].unique()
with open('sri_krishna_colleges.txt', 'w') as f:
    f.write('\n'.join(s))
