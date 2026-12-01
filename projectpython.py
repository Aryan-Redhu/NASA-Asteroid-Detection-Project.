import requests
import pandas as pd
from datetime import datetime, timedelta
import time

API_KEY = "DEMO_KEY" # Placeholder for privacy
records = []
start = datetime(2023, 1, 1)
end = datetime(2025, 1, 1)

while start <= end:
    next_date = start + timedelta(days=6)
    url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date={start.date()}&end_date={next_date.date()}&api_key={API_KEY}"

    try:
        response = requests.get(url)
        data = response.json()
        print(f"Fetching: {start.date()} to {next_date.date()}")

        for date in data['near_earth_objects']:
            for obj in data['near_earth_objects'][date]:
                records.append({
                    "name": obj['name'],
                    "diameter": obj['estimated_diameter']['meters']['estimated_diameter_max'],
                    "velocity": float(obj['close_approach_data'][0]['relative_velocity']['kilometers_per_hour']),
                    "distance": float(obj['close_approach_data'][0]['miss_distance']['kilometers']),
                    "hazardous": obj['is_potentially_hazardous_asteroid']
                })
        time.sleep(1) # Prevents API blocking

    except Exception as e:
        print("Error:", e)

    start = next_date + timedelta(days=1)

df = pd.DataFrame(records)
df.to_csv("final_neo_data.csv", index=False)



df['Risk_Score'] = df['diameter'] * df['velocity']
df.head()


df.columns = df.columns.str.strip()
df = df.dropna()
df = df.drop_duplicates()
df['diameter'] = df['diameter'].astype(float)
df['velocity'] = df['velocity'].astype(float)
df['distance'] = df['distance'].astype(float)
df['hazardous'] = df['hazardous'].astype(int)
df['name'] = df['name'].str.replace('[()]', '', regex=True)
df = df[df['diameter'] < df['diameter'].quantile(0.99)]

df.to_csv("cleaned_neo_data.csv", index=False)



# Correlation matrix
df[['diameter','velocity','distance','Risk_Score']].corr()

# Covariance matrix
df[['diameter','velocity','distance']].cov()


import seaborn as sns
import matplotlib.pyplot as plt

# Histograms for Diameter, Velocity, and Distance
df['diameter'].hist()
plt.title("Diameter Distribution")
plt.show()

df['velocity'].hist()
plt.title("Velocity Distribution")
plt.show()

df['distance'].hist()
plt.title("Distance Distribution")
plt.show()
