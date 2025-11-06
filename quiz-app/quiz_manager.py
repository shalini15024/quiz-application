import time
import pandas as pd
from ai_agent import AdaptiveQuizAgent
from database import get_connection

class QuizManager:
    def __init__(self, username):
        self.agent = AdaptiveQuizAgent()
        self.results = []
        self.username = username
        self.user_id = self.get_or_create_user()

    def get_or_create_user(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (self.username,))
        conn.commit()
        cur.execute("SELECT id FROM users WHERE username=?", (self.username,))
        uid = cur.fetchone()[0]
        conn.close()
        return uid

    def start_quiz(self, num_questions=5):
        print(f"\nStarting DAA + AI Adaptive Quiz for {self.username}\n")
        for i in range(num_questions):
            start_time = time.time()
            q = self.agent.select_next_question()
            if not q:
                print("No more questions available.")
                break

            ans = input(f"Q{i+1}: {q['question']} -> ").strip()
            correct = ans.lower() in q["answer"].lower()
            self.agent.update_skill(q, correct)
            end_time = time.time()

            self.results.append({
                "QID": q["id"],
                "Topic": q["topic"],
                "Correct": correct,
                "TimeTaken(s)": round(end_time - start_time, 5),
                "Skill": self.agent.skill_level
            })
            self.save_result(q["id"], correct)
            print("Correct!" if correct else f"Wrong! Correct answer: {q['answer']}")
            print(f"Skill Level: {self.agent.skill_level}\n")

    def save_result(self, question_id, correct):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO results (user_id, question_id, correct, skill_level)
            VALUES (?, ?, ?, ?)
        """, (self.user_id, question_id, int(correct), self.agent.skill_level))
        conn.commit()
        conn.close()

    def show_summary(self):
        df = pd.DataFrame(self.results)
        correct = df["Correct"].sum()
        total = len(df)
        print(f"\nScore: {correct}/{total} ({(correct/total)*100:.1f}%)")
        print(f"Average Skill Level: {df['Skill'].mean():.2f}")
        print(f"Average Selection Time: {df['TimeTaken(s)'].mean():.5f}s (O(n))\n")
        df.to_csv("results.csv", index=False)
        print("Results saved to results.csv")
