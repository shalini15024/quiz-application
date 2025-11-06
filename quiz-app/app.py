from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import os
import json
from datetime import timedelta
from database import create_tables, insert_questions_from_json, get_connection
from quiz_manager import QuizManager
from ai_agent import AdaptiveQuizAgent

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)
CORS(app)

# initialize database and load questions
def init_app():
    create_tables()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "questions.json")
    
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        insert_questions_from_json(data)
        print("Database initialized and questions loaded")
    else:
        print("Warning: questions.json not found")

# store active quiz sessions
active_sessions = {}

@app.route('/')
def index():
    # serve the main quiz interface
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_quiz():
    # initialize a new quiz session
    data = request.json
    username = data.get('username', 'guest').strip()
    num_questions = data.get('num_questions', 5)
    
    if not username:
        username = 'guest'
    
    # Create a new quiz manager for this user
    quiz = QuizManager(username)
    session_id = os.urandom(16).hex()
    
    active_sessions[session_id] = {
        'quiz': quiz,
        'username': username,
        'num_questions': num_questions,
        'current_question': 0,
        'results': []
    }
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'username': username,
        'num_questions': num_questions
    })

@app.route('/api/question/<session_id>', methods=['GET'])
def get_question(session_id):
    # get the next question for the session
    if session_id not in active_sessions:
        return jsonify({'success': False, 'error': 'Invalid session'}), 404
    
    sess = active_sessions[session_id]
    
    if sess['current_question'] >= sess['num_questions']:
        return jsonify({'success': False, 'error': 'Quiz completed', 'completed': True})
    
    question = sess['quiz'].agent.select_next_question()
    
    if not question:
        return jsonify({'success': False, 'error': 'No more questions available'})
    
    sess['current_question'] += 1
    sess['last_question'] = question
    
    return jsonify({
        'success': True,
        'question': {
            'id': question['id'],
            'topic': question['topic'],
            'question': question['question'],
            'difficulty': question['difficulty'],
            'number': sess['current_question'],
            'total': sess['num_questions']
        },
        'skill_level': sess['quiz'].agent.skill_level
    })

@app.route('/api/answer/<session_id>', methods=['POST'])
def submit_answer(session_id):
    # submit an answer and get feedback
    if session_id not in active_sessions:
        return jsonify({'success': False, 'error': 'Invalid session'}), 404
    
    sess = active_sessions[session_id]
    data = request.json
    user_answer = data.get('answer', '').strip()
    
    if 'last_question' not in sess:
        return jsonify({'success': False, 'error': 'No active question'}), 400
    
    question = sess['last_question']
    correct = user_answer.lower() in question['answer'].lower()
    
    # update skill level
    sess['quiz'].agent.update_skill(question, correct)
    
    # save result to database
    sess['quiz'].save_result(question['id'], correct)
    
    # store result in session
    result = {
        'question_id': question['id'],
        'topic': question['topic'],
        'question': question['question'],
        'user_answer': user_answer,
        'correct_answer': question['answer'],
        'correct': correct,
        'skill_level': sess['quiz'].agent.skill_level
    }
    sess['results'].append(result)
    
    return jsonify({
        'success': True,
        'correct': correct,
        'correct_answer': question['answer'],
        'skill_level': sess['quiz'].agent.skill_level,
        'completed': sess['current_question'] >= sess['num_questions']
    })

@app.route('/api/summary/<session_id>', methods=['GET'])
def get_summary(session_id):
    # get quiz summary and statistics
    if session_id not in active_sessions:
        return jsonify({'success': False, 'error': 'Invalid session'}), 404
    
    sess = active_sessions[session_id]
    results = sess['results']
    
    if not results:
        return jsonify({'success': False, 'error': 'No results available'})
    
    correct_count = sum(1 for r in results if r['correct'])
    total_count = len(results)
    score_percentage = (correct_count / total_count * 100) if total_count > 0 else 0
    avg_skill = sum(r['skill_level'] for r in results) / total_count if total_count > 0 else 0
    
    # topic-wise performance
    topic_stats = {}
    for r in results:
        topic = r['topic']
        if topic not in topic_stats:
            topic_stats[topic] = {'correct': 0, 'total': 0}
        topic_stats[topic]['total'] += 1
        if r['correct']:
            topic_stats[topic]['correct'] += 1
    
    return jsonify({
        'success': True,
        'username': sess['username'],
        'score': {
            'correct': correct_count,
            'total': total_count,
            'percentage': round(score_percentage, 1)
        },
        'avg_skill_level': round(avg_skill, 2),
        'final_skill_level': sess['quiz'].agent.skill_level,
        'results': results,
        'topic_performance': topic_stats
    })

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    # get top users by performance
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            u.username,
            COUNT(r.id) as total_questions,
            SUM(r.correct) as correct_answers,
            ROUND(AVG(r.skill_level), 2) as avg_skill,
            MAX(r.skill_level) as max_skill
        FROM users u
        LEFT JOIN results r ON u.id = r.user_id
        GROUP BY u.id
        HAVING total_questions > 0
        ORDER BY correct_answers DESC, avg_skill DESC
        LIMIT 10
    """)
    
    rows = cur.fetchall()
    conn.close()
    
    leaderboard = [
        {
            'username': r[0],
            'total_questions': r[1],
            'correct_answers': r[2],
            'accuracy': round((r[2] / r[1] * 100) if r[1] > 0 else 0, 1),
            'avg_skill': r[3],
            'max_skill': r[4]
        }
        for r in rows
    ]
    
    return jsonify({
        'success': True,
        'leaderboard': leaderboard
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    # get overall quiz statistics
    conn = get_connection()
    cur = conn.cursor()
    
    # total questions in database
    cur.execute("SELECT COUNT(*) FROM questions")
    total_questions = cur.fetchone()[0]
    
    # total users
    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]
    
    # total quiz attempts
    cur.execute("SELECT COUNT(*) FROM results")
    total_attempts = cur.fetchone()[0]
    
    # overall accuracy
    cur.execute("SELECT ROUND(AVG(correct) * 100, 1) FROM results")
    avg_accuracy = cur.fetchone()[0] or 0
    
    conn.close()
    
    return jsonify({
        'success': True,
        'stats': {
            'total_questions': total_questions,
            'total_users': total_users,
            'total_attempts': total_attempts,
            'avg_accuracy': avg_accuracy
        }
    })

if __name__ == '__main__':
    init_app()
    print("\nAI Adaptive Quiz System - Web Interface")
    print("=" * 50)
    print("Access the application at: http://localhost:5000")
    print("=" * 50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
