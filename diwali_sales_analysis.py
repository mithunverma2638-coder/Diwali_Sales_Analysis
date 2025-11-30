
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

plt.style.use('seaborn-v0_8')

# ✅ Your confirmed path
DATA_FILE = Path(r"C:\Users\Mithun Verma\OneDrive - ATTERO RECYCLING PRIVATE LIMITED\Desktop\Project 1\Diwali_Sales_Data.csv")

def load_and_clean(path):
    df = pd.read_csv(path)
    df.columns = [c.strip().replace(' ', '_').replace('-', '_') for c in df.columns]
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
    df['Orders'] = pd.to_numeric(df['Orders'], errors='coerce')
    df = df.drop_duplicates()
    df = df.dropna(subset=['User_ID','Product_ID','State','Product_Category'])
    return df

def main():
    df = load_and_clean(DATA_FILE)
    print("Rows:", len(df))
    print("Total Revenue:", df['Amount'].sum())
    print("Total Orders:", df['Orders'].sum())
    print("Average Order Value:", df['Amount'].sum() / df['Orders'].sum())

if __name__ == "__main__":
    main()
