import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class MovieRecommender:
    def __init__(self, csv_path='movies.csv'):
        """Initialize the recommender system"""
        try:
            # Load dataset
            self.movies = pd.read_csv(csv_path, on_bad_lines='skip')
            print(f"✅ Loaded {len(self.movies)} movies")
            
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            return
        
        # Clean data
        self.movies['overview'] = self.movies['overview'].fillna('')
        self.movies['genres'] = self.movies['genres'].fillna('')
        
        # Combine features for similarity calculation
        self.movies['combined_features'] = (
            self.movies['genres'].astype(str) + ' ' + 
            self.movies['overview'].astype(str)
        )
        
        # Create TF-IDF matrix
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            analyzer='word',
            ngram_range=(1, 2)
        )
        
        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.movies['combined_features']
        )
        
        # Precompute similarity matrix
        self.similarity_matrix = cosine_similarity(self.tfidf_matrix)
        
    def get_all_movies(self):
        """Return list of all movie titles"""
        return sorted(self.movies['title'].tolist())
    
    def get_recommendations(self, movie_title, n_recommendations=5):
        """
        Get top N movie recommendations based on similarity
        
        Args:
            movie_title: Title of the movie to get recommendations for
            n_recommendations: Number of recommendations to return
            
        Returns:
            List of recommended movies with details
        """
        try:
            # Find movie index
            movie_idx = self.movies[
                self.movies['title'].str.lower() == movie_title.lower()
            ].index
            
            if len(movie_idx) == 0:
                return None
            
            movie_idx = movie_idx[0]
            
            # Get similarity scores
            similarity_scores = self.similarity_matrix[movie_idx]
            
            # Sort by similarity (exclude the movie itself)
            similar_movies_idx = similarity_scores.argsort()[::-1][1:n_recommendations+1]
            
            # Get movie details
            recommendations = []
            for idx in similar_movies_idx:
                movie = self.movies.iloc[idx]
                recommendations.append({
                    'title': movie['title'],
                    'genres': movie['genres'],
                    'overview': movie['overview'],
                    'rating': movie.get('rating', 'N/A'),
                    'similarity_score': float(similarity_scores[idx])
                })
            
            return recommendations
            
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def search_movies(self, query):
        """Search for movies by title"""
        try:
            results = self.movies[
                self.movies['title'].str.lower().str.contains(query.lower(), na=False)
            ]['title'].tolist()
            return results[:10]  # Return top 10 results
        except:
            return []

# Initialize recommender
recommender = MovieRecommender('movies.csv')