import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

# === DATA DUMMY (sama seperti langkah 1) ===
ratings_data = pd.DataFrame([
    (1, 101, 5),
    (1, 102, 3),
    (2, 101, 4),
    (2, 103, 2),
    (3, 102, 4),
    (3, 104, 5)
], columns=['user_id', 'product_id', 'rating'])

purchase_data = pd.DataFrame([
    (1, 103, 1),
    (2, 104, 1),
    (3, 101, 1)
], columns=['user_id', 'product_id', 'rating'])

combined_data = pd.concat([ratings_data, purchase_data])

# === Buat user-item matrix ===
user_item_matrix = combined_data.pivot_table(
    index='user_id',
    columns='product_id',
    values='rating'
).fillna(0)

# === HITUNG SIMILARITY ANTAR USER ===
similarity_matrix = cosine_similarity(user_item_matrix)
similarity_df = pd.DataFrame(similarity_matrix, index=user_item_matrix.index, columns=user_item_matrix.index)

print("=== USER SIMILARITY MATRIX ===")
print(similarity_df)

# === FUNGSI REKOMENDASI — UJI UNTUK user_id = 1 ===
def get_recommendations(user_id, top_n=2):
    target_idx = user_item_matrix.index.get_loc(user_id)
    user_sim = similarity_matrix[target_idx]

    # Ambil user yang mirip (selain diri sendiri)
    similar_users = [(i, sim) for i, sim in enumerate(user_sim) if i != target_idx]
    similar_users = sorted(similar_users, key=lambda x: x[1], reverse=True)

    # Produk yang sudah dirating oleh user target
    user_rated = set(user_item_matrix.iloc[target_idx][user_item_matrix.iloc[target_idx] > 0].index)

    # Hitung skor rekomendasi
    scores = {}
    for idx, sim in similar_users[:2]:  # ambil 2 user paling mirip
        for product_id, rating in user_item_matrix.iloc[idx].items():
            if product_id in user_rated:
                continue
            if product_id not in scores:
                scores[product_id] = 0
            scores[product_id] += sim * rating

    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    recommended_products = [pid for pid, _ in sorted_scores[:top_n]]
    return recommended_products

# === CETAK HASIL REKOMENDASI UNTUK USER 1 ===
rekomendasi = get_recommendations(1)
print("\n=== REKOMENDASI UNTUK USER 1 ===")
print(rekomendasi)
