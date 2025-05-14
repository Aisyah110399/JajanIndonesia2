import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from app import db
from models import User, Product, Rating, OrderItem, Order

def build_user_item_matrix():
    """Build a user-item matrix of ratings for collaborative filtering"""
    # Get all ratings
    ratings = Rating.query.all()
    
    if not ratings:
        return None, None, None
    
    # Create dataframe from ratings
    ratings_data = pd.DataFrame([(r.user_id, r.product_id, r.rating) for r in ratings], 
                               columns=['user_id', 'product_id', 'rating'])
    
    # Also include purchase history as implicit ratings
    order_items = OrderItem.query.join(Order).filter(Order.status != 'cancelled').all()
    purchase_data = pd.DataFrame([(o.order.user_id, o.product_id, 1) for o in order_items],
                                columns=['user_id', 'product_id', 'rating'])
    
    # Combine explicit and implicit ratings
    combined_data = pd.concat([ratings_data, purchase_data])
    
    # Create user-item matrix
    user_item_matrix = combined_data.pivot_table(index='user_id', columns='product_id', values='rating')
    
    # Fill missing values with 0
    user_item_matrix = user_item_matrix.fillna(0)
    
    return user_item_matrix, user_item_matrix.index, user_item_matrix.columns

def get_recommendations(user_id, num_recommendations=5):
    """Generate product recommendations for a user using collaborative filtering"""
    # Build the user-item matrix
    user_item_matrix, user_indices, item_indices = build_user_item_matrix()
    
    if user_item_matrix is None or user_id not in user_item_matrix.index:
        # If no ratings or user has no ratings, return some popular products
        return get_popular_products(num_recommendations)
    
    # Compute user similarity matrix using cosine similarity
    user_similarity = cosine_similarity(user_item_matrix)
    
    # Get index of the target user
    user_idx = list(user_indices).index(user_id)
    
    # Get similarity scores for the target user with all other users
    user_sim_scores = user_similarity[user_idx]
    
    # Create a dictionary of user index and similarity score
    user_sim_dict = {i: score for i, score in enumerate(user_sim_scores) if i != user_idx}
    
    # Sort users by similarity in descending order
    similar_users = sorted(user_sim_dict.items(), key=lambda x: x[1], reverse=True)
    
    # Get top similar users
    top_similar_users = similar_users[:10]
    
    # Get the products rated by the user
    user_rated_products = set(user_item_matrix.iloc[user_idx].loc[user_item_matrix.iloc[user_idx] > 0].index)
    
    # Generate recommendations
    recommendations = {}
    
    for user, sim_score in top_similar_users:
        # Get products rated by the similar user
        rated_products = user_item_matrix.iloc[user].loc[user_item_matrix.iloc[user] > 0]
        
        for product_id, rating in rated_products.items():
            # Skip products already rated by the target user
            if product_id in user_rated_products:
                continue
                
            # Calculate weighted rating
            if product_id not in recommendations:
                recommendations[product_id] = 0
                
            recommendations[product_id] += rating * sim_score
    
    # Sort recommendations by score
    sorted_recommendations = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
    
    # Get top N recommendations
    top_recommendations = [prod_id for prod_id, _ in sorted_recommendations[:num_recommendations]]
    
    # If we don't have enough recommendations, fill with popular products
    if len(top_recommendations) < num_recommendations:
        popular_products = get_popular_products(num_recommendations - len(top_recommendations))
        popular_product_ids = [p.id for p in popular_products]
        
        # Add popular products not already in recommendations
        for product_id in popular_product_ids:
            if product_id not in top_recommendations:
                top_recommendations.append(product_id)
                
                if len(top_recommendations) >= num_recommendations:
                    break
    
    # Get actual product objects
    recommended_products = Product.query.filter(Product.id.in_(top_recommendations)).all()
    
    return recommended_products

def get_popular_products(limit=5):
    """Get popular products based on ratings and order frequency"""
    # First try to get products with highest average ratings
    top_rated_products = db.session.query(Product).\
        join(Rating).\
        group_by(Product.id).\
        order_by(db.func.avg(Rating.rating).desc()).\
        limit(limit).all()
    
    if len(top_rated_products) >= limit:
        return top_rated_products
    
    # If not enough rated products, get most frequently ordered products
    most_ordered_products = db.session.query(Product).\
        join(OrderItem).\
        group_by(Product.id).\
        order_by(db.func.sum(OrderItem.quantity).desc()).\
        limit(limit - len(top_rated_products)).all()
    
    combined_products = top_rated_products + most_ordered_products
    
    # If still not enough, just get random products
    if len(combined_products) < limit:
        remaining_products = Product.query.\
            filter(~Product.id.in_([p.id for p in combined_products])).\
            order_by(db.func.random()).\
            limit(limit - len(combined_products)).all()
        
        combined_products += remaining_products
    
    return combined_products
