import glob
import pandas as pd

files = [f for f in glob.glob("raw/**/*.csv", recursive=True) if "hate" in f.lower()]
if not files:
    raise SystemExit("No hate crime CSV found.")
path = files[0]
print("Reading:", path)

df = pd.read_csv(path, low_memory=False)
df.columns = [c.lower() for c in df.columns]

print("\nRows:", len(df))
print("\nColumns:", list(df.columns))

def find(*names):
    return next((c for c in names if c in df.columns), None)

year = find("data_year", "year")
bias = find("bias_desc", "bias_motivation")
agency = find("pug_name", "agency_name", "pub_agency_name")
state = find("state_abbr", "state")

if year:
    print("\nYears:", df[year].min(), "to", df[year].max())
    df = df[df[year] >= 2022]
    print("Rows from 2022 on:", len(df))

if bias:
    print("\nBias types (2022 on):")
    print(df[bias].value_counts().to_string())

if agency and state:
    print("\nSample cities, incidents 2022 on:")
    for city, st in [("Chicago", "IL"), ("Houston", "TX"), ("Dearborn", "MI"), ("Boise", "ID")]:
        n = len(df[(df[agency].str.contains(city, case=False, na=False)) & (df[state] == st)])
        print(f"  {city}, {st}: {n}")