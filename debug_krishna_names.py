import pandas as pd
df = pd.read_csv('tnea_cutoff_all_pages.csv')
res = []
for name in df['College Name'].unique():
    if 'Krishna' in str(name):
        code = df[df['College Name'] == name]['Councelling Code'].iloc[0]
        res.append(f"{code}: {name}")
with open('krishna_debug.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(res))
print(f"Found {len(res)} colleges")
