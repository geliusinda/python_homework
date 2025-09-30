import re
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.data as pldata

df = pldata.wind(return_type='pandas')

print(df.head(10).to_string(index=False))
print(df.tail(10).to_string(index=False))

def to_float(s):
    if isinstance(s, str):
        nums = re.findall(r'\d+\.?\d*', s)
        if len(nums) == 2:
            a, b = map(float, nums)
            return (a + b) / 2
        try:
            return float(s)
        except:
            return None
    return s

df['strength'] = df['strength'].astype(str).str.strip()
df['strength'] = df['strength'].apply(to_float)
df = df.dropna(subset=['strength'])

fig = px.scatter(df, x='frequency', y='strength', color='direction',
                 title='Wind Strength vs Frequency by Direction',
                 labels={'frequency': 'Frequency', 'strength': 'Strength'})
fig.write_html(Path('wind.html'), include_plotlyjs='cdn', auto_open=False)
