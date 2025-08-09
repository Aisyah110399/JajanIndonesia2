import pandas as pd

# Data dummy: rating eksplisit dari pengguna
ratings_data = pd.DataFrame([
    (1, 101, 5),
    (1, 102, 3),
    (2, 101, 4),
    (2, 103, 2),
    (3, 102, 4),
    (3, 104, 5)
], columns=['user_id', 'product_id', 'rating'])

# Data dummy: pembelian sebagai implicit rating (semua diberi nilai 1)
purchase_data = pd.DataFrame([
    (1, 103, 1),
    (2, 104, 1),
    (3, 101, 1)
], columns=['user_id', 'product_id', 'rating'])

# Gabungkan kedua data
combined_data = pd.concat([ratings_data, purchase_data])

# Buat user-item matrix
user_item_matrix = combined_data.pivot_table(
    index='user_id',
    columns='product_id',
    values='rating'
)

# Isi nilai kosong dengan 0
user_item_matrix_filled = user_item_matrix.fillna(0)

# Cetak hasil
print("=== User-Item Matrix ===")
print(user_item_matrix_filled)
