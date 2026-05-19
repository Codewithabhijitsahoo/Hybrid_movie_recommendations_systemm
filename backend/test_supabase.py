import os
from supabase import create_client, Client
import random

SUPABASE_URL = "https://jckukarepzqjiksscozi.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Impja3VrYXJlcHpxamlrc3Njb3ppIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzc1MjA0NjYsImV4cCI6MjA5MzA5NjQ2Nn0.m_sDZe7sBvtmBnewT2TWsPqzGA69bbajT42vmDBQzSA"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def run_test():
    print("--- Testing Supabase Connection and Tables ---")
    
    # 1. Sign up a test user
    email = f"flickfinder.test.{random.randint(1000, 9999)}@gmail.com"
    password = "securepassword123"
    print(f"1. Signing up test user: {email}")
    auth_response = supabase.auth.sign_up({
        "email": email,
        "password": password
    })
    
    if auth_response.user is None:
        print("Failed to create user!")
        return
        
    user_id = auth_response.user.id
    print(f"   Success! User ID: {user_id}")
    
    # 2. Add User Preferences
    print("\n2. Adding User Preferences...")
    pref_data = {
        "user_id": user_id,
        "favorite_genres": ["Action", "Sci-Fi"],
        "preferred_language": "English"
    }
    supabase.table("user_preferences").insert(pref_data).execute()
    print("   Success!")
    
    # Let's get a valid movie_id to test likes and ratings
    # Query one movie from the movies table
    movie_res = supabase.table("movies").select("movie_id").limit(1).execute()
    if not movie_res.data:
        print("\nNo movies found in the database. Please add movies first.")
        return
    movie_id = movie_res.data[0]['movie_id']
    
    # 3. Add User Likes
    print(f"\n3. Adding User Like for Movie ID {movie_id}...")
    like_data = {
        "user_id": user_id,
        "movie_id": movie_id
    }
    supabase.table("user_likes").insert(like_data).execute()
    print("   Success!")
    
    # 4. Add Rating
    print(f"\n4. Adding Rating for Movie ID {movie_id}...")
    rating_data = {
        "user_id": user_id,
        "movie_id": movie_id,
        "rating": 4.5
    }
    supabase.table("ratings").insert(rating_data).execute()
    print("   Success!")
    
    # 5. Retrieve the inserted data
    print("\n5. Retrieving Data...")
    prefs = supabase.table("user_preferences").select("*").eq("user_id", user_id).execute()
    print(f"   Preferences: {prefs.data}")
    
    likes = supabase.table("user_likes").select("*").eq("user_id", user_id).execute()
    print(f"   Likes: {likes.data}")
    
    ratings = supabase.table("ratings").select("*").eq("user_id", user_id).execute()
    print(f"   Ratings: {ratings.data}")
    
    print("\n--- All tests passed! ---")

if __name__ == "__main__":
    run_test()
