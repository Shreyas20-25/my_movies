from flask import Flask, render_template, request, jsonify
from recommendation import MovieRecommender  # ← FIX: Import the class
import os

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['JSON_SORT_KEYS'] = False

# Initialize recommender  ← FIX: Create instance of the class
try:
    recommender = MovieRecommender('movies.csv')
except Exception as e:
    print(f"Error initializing recommender: {e}")
    recommender = None

@app.route('/')
def index():
    """Home page - display all movies in dropdown"""
    if recommender is None:
        return "Error: Could not load movies", 500
    
    movies = recommender.get_all_movies()
    return render_template('index.html', movies=movies)

@app.route('/recommend', methods=['POST'])
def recommend():
    """API endpoint for getting recommendations"""
    if recommender is None:
        return jsonify({'error': 'Recommender not initialized'}), 500
    
    data = request.get_json()
    movie_title = data.get('movie_title', '').strip()
    
    if not movie_title:
        return jsonify({'error': 'Movie title is required'}), 400
    
    recommendations = recommender.get_recommendations(movie_title, n_recommendations=5)
    
    if recommendations is None:
        return jsonify({'error': 'Movie not found'}), 404
    
    return jsonify({
        'movie_title': movie_title,
        'recommendations': recommendations
    })

@app.route('/search', methods=['GET'])
def search():
    """Search for movies"""
    if recommender is None:
        return jsonify({'results': []})
    
    query = request.args.get('q', '').strip()
    
    if len(query) < 2:
        return jsonify({'results': []})
    
    results = recommender.search_movies(query)
    return jsonify({'results': results})

@app.route('/api/movies')
def get_movies():
    """Return all movies for autocomplete"""
    if recommender is None:
        return jsonify({'movies': []})
    
    movies = recommender.get_all_movies()
    return jsonify({'movies': movies})

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)