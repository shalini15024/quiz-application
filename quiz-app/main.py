import os
import json
from quiz_manager import QuizManager
from database import create_tables, insert_questions_from_json

if __name__ == "__main__":
    # setup database
    create_tables()

    # load questions into database
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "questions.json")

    if not os.path.exists(json_path):
        print("Error: questions.json not found. Place it in the same folder as main.py.")
        exit()

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    insert_questions_from_json(data)

    # start quiz
    username = input("Enter your name: ").strip()
    if not username:
        username = "guest"
    quiz = QuizManager(username)
    quiz.start_quiz(num_questions=5)
    quiz.show_summary()
