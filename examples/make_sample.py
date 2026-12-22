"""Writes sample_orders.csv: invented orders with known problems, for trying the app."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 400
df = pd.DataFrame({
    "order_id": np.arange(1001, 1001 + n),
    "city": rng.choice(["Bengaluru", "Pune", "Delhi", "Mumbai"], n),
    "quantity": rng.integers(1, 6, n),
    "price": rng.normal(450, 90, n).round(2),
})
df.loc[rng.choice(n, 28, replace=False), "price"] = np.nan
df.loc[rng.choice(n, 12, replace=False), "city"] = "delhi "
df.loc[[40, 222, 351], ["quantity", "price"]] = [[90, 9000], [120, 15], [75, 12000]]
pd.concat([df, df.sample(9, random_state=1)]).to_csv("sample_orders.csv", index=False)
