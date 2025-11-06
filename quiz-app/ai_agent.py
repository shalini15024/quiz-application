import sqlite3
import os
from daa_algo import divide_questions, greedy_select, update_performance

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")

class AdaptiveQuizAgent:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.skill_level = 2
        self.asked = set()
        self.easy, self.medium, self.hard = [], [], []
        self.load_and_divide_questions()

    def load_and_divide_questions(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id, topic, question, answer, difficulty FROM questions")
        rows = cur.fetchall()
        conn.close()
        questions = [
            {"id": r[0], "topic": r[1], "question": r[2], "answer": r[3], "difficulty": r[4]}
            for r in rows
        ]
        # divide and conquer paradigm
        self.easy, self.medium, self.hard = divide_questions(questions)

    def select_next_question(self):
        # use greedy + heuristic selection based on user skill
        pool = self.easy + self.medium + self.hard
        available = [q for q in pool if q["id"] not in self.asked]
        if not available:
            return None
        next_q = greedy_select(available, self.skill_level)
        self.asked.add(next_q["id"])
        return next_q

    def update_skill(self, q, correct):
        # update user skill level and cache topic-wise performance (dynamic programming)
        update_performance(q["topic"], correct)
        if correct:
            self.skill_level = min(3, self.skill_level + 1)
        else:
            self.skill_level = max(1, self.skill_level - 1)
