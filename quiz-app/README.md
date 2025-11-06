# AI Adaptive Quiz System

An intelligent, adaptive quiz application powered by AI algorithms (Divide & Conquer, Greedy, Dynamic Programming) with a modern web interface built using Flask, HTML, CSS, and JavaScript.

## Features

- **Adaptive Learning**: Questions automatically adjust to your skill level in real-time
- **Modern Web UI**: Beautiful, responsive interface with smooth animations
- **Smart Algorithms**: 
  - Divide & Conquer for question categorization
  - Greedy algorithm for optimal question selection
  - Dynamic Programming for performance caching
- **SQLite Database**: Persistent storage for questions, users, and results
- **Real-time Feedback**: Instant answer validation with explanations
- **Performance Tracking**: Track your progress with detailed statistics
- **Leaderboard**: Compete with other users
- **Topic-wise Analytics**: See your performance across different topics

## Tech Stack

### Backend
- **Flask** - Python web framework
- **SQLite3** - Lightweight database
- **Pandas** - Data analysis and CSV handling
- **Flask-CORS** - Cross-Origin Resource Sharing

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern styling with animations
- **Vanilla JavaScript** - Interactive functionality
- **REST API** - Communication with backend

### Algorithms
- Divide & Conquer for question partitioning
- Greedy selection for optimal question choice
- Dynamic Programming for performance memoization

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

### 1. Clone or Navigate to the Project Directory

```bash
cd /home/neeraj/Downloads/quiz_project/project/ai_adaptive_quiz
```

### 2. Create a Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Running the Web Application

1. **Start the Flask server:**

```bash
python app.py
```

2. **Access the application:**

Open your web browser and navigate to:
```
http://localhost:5000
```

3. **Take a quiz:**
   - Enter your name
   - Select the number of questions (5, 10, 15, or 20)
   - Click "Start Quiz"
   - Answer questions and watch your skill level adapt
   - View your detailed results and statistics

### Running the CLI Version (Original)

If you prefer the command-line interface:

```bash
python main.py
```

## Project Structure

```
ai_adaptive_quiz/
├── app.py                 # Flask web application
├── main.py               # CLI version
├── ai_agent.py           # Adaptive quiz agent with AI logic
├── quiz_manager.py       # Quiz session management
├── database.py           # Database operations
├── daa_algo.py          # DAA algorithms (Divide & Conquer, Greedy, DP)
├── questions.json        # Question database
├── requirements.txt      # Python dependencies
├── quiz.db              # SQLite database (auto-created)
├── results.csv          # Quiz results export
├── templates/
│   └── index.html       # Main web interface
├── static/
│   ├── css/
│   │   └── styles.css   # Modern styling
│   └── js/
│       └── app.js       # Frontend logic
└── README.md            # This file
```

## Database Schema

### Tables

1. **users**
   - id (PRIMARY KEY)
   - username (UNIQUE)

2. **questions**
   - id (PRIMARY KEY)
   - topic (TEXT)
   - question (TEXT)
   - answer (TEXT)
   - difficulty (INTEGER: 1=Easy, 2=Medium, 3=Hard)

3. **results**
   - id (PRIMARY KEY)
   - user_id (FOREIGN KEY → users)
   - question_id (FOREIGN KEY → questions)
   - correct (INTEGER: 0 or 1)
   - skill_level (INTEGER: 1-3)
   - timestamp (DATETIME)

## API Endpoints

### POST /api/start
Start a new quiz session
- **Body**: `{ "username": "string", "num_questions": number }`
- **Returns**: `{ "session_id": "string", "username": "string" }`

### GET /api/question/:session_id
Get the next question
- **Returns**: Question data with topic, difficulty, and current skill level

### POST /api/answer/:session_id
Submit an answer
- **Body**: `{ "answer": "string" }`
- **Returns**: Feedback with correctness and updated skill level

### GET /api/summary/:session_id
Get quiz summary
- **Returns**: Score, statistics, and topic-wise performance

### GET /api/leaderboard
Get top performers
- **Returns**: List of top 10 users with their statistics

### GET /api/stats
Get overall statistics
- **Returns**: Total questions, users, attempts, and average accuracy

## Features Overview

### Adaptive Algorithm
The quiz uses a skill-based adaptive system:
- **Initial Skill Level**: 2 (Medium)
- **Correct Answer**: Skill level increases (max 3)
- **Wrong Answer**: Skill level decreases (min 1)
- **Question Selection**: Greedy algorithm selects questions closest to current skill level

### Performance Tracking
- Real-time skill level updates
- Topic-wise performance analytics
- Historical data storage in SQLite
- CSV export for detailed analysis

## Adding Custom Questions

Edit `questions.json` to add your own questions:

```json
{
  "id": 8,
  "topic": "Python",
  "question": "What is a lambda function?",
  "answer": "anonymous function",
  "difficulty": 2
}
```

**Difficulty Levels:**
- 1 = Easy
- 2 = Medium
- 3 = Hard

The database will automatically update when you restart the application.

## Configuration

### Change Port
Edit `app.py` line 264:
```python
app.run(debug=True, host='0.0.0.0', port=5000)  # Change port here
```

### Database Location
The SQLite database is stored in the same directory as `app.py`. To change:
```python
# In database.py
DB_PATH = "your/custom/path/quiz.db"
```

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5000
sudo lsof -ti:5000 | xargs kill -9
```

### Database Locked
```bash
# Stop all instances and delete the database
rm quiz.db
# Restart the application to recreate it
```

### Permission Issues
```bash
# Make files writable
chmod -R u+w .
```

## Example Quiz Flow

1. User enters name and selects 5 questions
2. System creates a session and initializes skill level to 2
3. First question: Medium difficulty (matches skill 2)
4. User answers correctly → Skill increases to 3
5. Next question: Hard difficulty (matches skill 3)
6. User answers incorrectly → Skill decreases to 2
7. System continues adapting until all questions are answered
8. Final summary shows score, skill progression, and topic performance

## Contributing

To add more features:
1. Fork the repository
2. Create a feature branch
3. Add your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available for educational purposes.

## Educational Value

This project demonstrates:
- **Design & Analysis of Algorithms (DAA)**: Practical implementation of Divide & Conquer, Greedy, and DP
- **Database Management**: SQLite operations with Python
- **Web Development**: Full-stack application with Flask
- **API Design**: RESTful API principles
- **Frontend Development**: Modern HTML/CSS/JavaScript
- **Software Architecture**: Clean code organization and separation of concerns

## Author

Created as an educational project demonstrating AI-powered adaptive learning systems.

## Acknowledgments

- Flask team for the excellent web framework
- The Python community for amazing libraries
- Contributors and testers

---

**Enjoy your adaptive quiz experience!**
