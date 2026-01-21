from flask import Flask, jsonify, render_template
import redis

"""
Flask application to provide a simple leaderboard backed by Redis.

This app exposes two endpoints for retrieving the top 10 and bottom 10 projects
based on their scores stored in a Redis sorted set. It also renders an
index page where users can load the leaderboard via buttons.

To run this application:
1. Ensure Redis is running locally on the default port (6379).
2. Install dependencies listed in requirements.txt.
3. Execute this script with `python app.py`.
"""

app = Flask(__name__)

# Configure a connection to the local Redis server
r = redis.StrictRedis(host='localhost', port=6379, db=0)


def add_sample_data():
    """Populate the Redis sorted set with some sample project data.

    This function adds several projects to the 'project_leaderboard' sorted set
    with associated scores. It's called at startup to ensure there is data to
    display on the leaderboard. You can adjust or remove this function in
    production, or replace it with your own mechanism for setting scores.
    """
    sample_projects = {
        'Project A': 100,
        'Project B': 85,
        'Project C': 60,
        'Project D': 120,
        'Project E': 95,
        'Project F': 50,
        'Project G': 45,
        'Project H': 75,
        'Project I': 40,
        'Project J': 65,
    }
    # Clear existing data to avoid duplicates if the function is called multiple times
    r.delete('project_leaderboard')
    for name, score in sample_projects.items():
        r.zadd('project_leaderboard', {name: score})


# Populate Redis when the server starts
add_sample_data()


@app.route('/')
def index():
    """Render the homepage with buttons to load the leaderboard."""
    return render_template('index.html')


@app.route('/top10')
def top10():
    """Return the top 10 projects with the highest scores.

    Retrieves the first 10 elements from the sorted set in descending order.
    Returns a JSON list of dictionaries containing project names and scores.
    """
    # zrevrange returns elements in descending score order
    top = r.zrevrange('project_leaderboard', 0, 9, withscores=True)
    result = [
        {
            'name': project.decode('utf-8') if isinstance(project, bytes) else project,
            'score': int(score),
        }
        for project, score in top
    ]
    return jsonify(result)


@app.route('/bottom10')
def bottom10():
    """Return the bottom 10 projects with the lowest scores.

    Retrieves the last 10 elements from the sorted set in ascending order.
    Returns a JSON list of dictionaries containing project names and scores.
    """
    bottom = r.zrange('project_leaderboard', -10, -1, withscores=True)
    result = [
        {
            'name': project.decode('utf-8') if isinstance(project, bytes) else project,
            'score': int(score),
        }
        for project, score in bottom
    ]
    return jsonify(result)


if __name__ == '__main__':
    # Run the Flask application in debug mode for development convenience
    app.run(debug=True)