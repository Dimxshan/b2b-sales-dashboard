import pandas as pd
import numpy as np
from datetime import timedelta

# Set random seed biar datanya konsisten tiap kali di-run
np.random.seed(42)
n_rows = 1000 # Kita bikin 1000 baris data transaksi

# 1. Generate tanggal acak selama tahun 2025
start_date = pd.to_datetime("2025-01-01")
dates = [start_date + timedelta(days=np.random.randint(0, 365)) for _ in range(n_rows)]

# 2. Bikin struktur datanya
data = {
    "Date": dates,
    "Client_Name": np.random.choice(["Natter Group", "TechCorp", "GlobalLogistics", "FinServe", "EcoEnergy"], n_rows),
    "Industry": np.random.choice(["Finance", "Technology", "Logistics", "Manufacturing", "Energy"], n_rows),
    "Product_Line": np.random.choice(["Cloud Infrastructure", "Cybersecurity", "Data Analytics", "Trading Algorithm", "IoT Sensors"], n_rows),
    "Quantity": np.random.randint(1, 50, n_rows),
    "Unit_Price": np.random.choice([500, 1500, 3000, 5000, 12000], n_rows),
}

# 3. Convert ke DataFrame dan hitung Total Revenue
df = pd.DataFrame(data)
df["Total_Revenue"] = df["Quantity"] * df["Unit_Price"]

# Sort berdasarkan tanggal biar rapi
df = df.sort_values(by="Date").reset_index(drop=True)

# 4. Save ke folder data
df.to_csv("data/b2b_sales.csv", index=False)
print("✅ Dataset b2b_sales.csv berhasil dibuat di dalam folder data/!")