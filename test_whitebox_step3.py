import pandas as pd

# === DATA DUMMY ===

# Data rating produk dari user
rating_data = pd.DataFrame([
    (1, 'A', 5),
    (2, 'A', 4),
    (1, 'B', 3),
    (2, 'B', 4),
    (3, 'C', 5)
], columns=['user_id', 'product_id', 'rating'])

# Data pemesanan produk
order_data = pd.DataFrame([
    ('A', 2),
    ('B', 3),
    ('C', 1),
    ('D', 4),   # D belum punya rating
    ('E', 2)    # E juga belum punya rating
], columns=['product_id', 'order_count'])

# Daftar seluruh produk
all_products = ['A', 'B', 'C', 'D', 'E', 'F']

# === FUNGSI Fallback get_popular_products ===
def get_popular_products(limit=5):
    result = []

    # 1. Produk dengan rating tertinggi
    avg_rating = rating_data.groupby('product_id')['rating'].mean()
    top_rated = avg_rating.sort_values(ascending=False).head(limit)
    result.extend(top_rated.index.tolist())

    if len(result) >= limit:
        return result[:limit]

    # 2. Tambahkan produk berdasarkan pemesanan terbanyak
    sisa = limit - len(result)
    ordered = order_data.set_index('product_id')['order_count'].sort_values(ascending=False)
    for pid in ordered.index:
        if pid not in result:
            result.append(pid)
            if len(result) >= limit:
                return result

    # 3. Tambahkan produk acak jika masih kurang
    for pid in all_products:
        if pid not in result:
            result.append(pid)
            if len(result) >= limit:
                break

    return result[:limit]

# === CETAK HASILNYA ===
popular = get_popular_products(5)
print("=== PRODUK POPULER / FALLBACK ===")
print(popular)
