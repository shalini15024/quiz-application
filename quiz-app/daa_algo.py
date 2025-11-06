# divide and conquer algorithm
def divide_questions(questions):
    # divide questions into groups based on difficulty
    easy = [q for q in questions if q["difficulty"] == 1]
    medium = [q for q in questions if q["difficulty"] == 2]
    hard = [q for q in questions if q["difficulty"] == 3]
    return easy, medium, hard


# greedy algorithm
def greedy_select(questions, skill_level):
    # select the question with minimal difficulty difference
    best = min(questions, key=lambda q: abs(q["difficulty"] - skill_level))
    return best


# dynamic programming - memoization
performance_cache = {}

def get_cached_performance(topic):
    # return cached user performance per topic (if any)
    # note: currently not used in the application but available for future analytics
    return performance_cache.get(topic, {"correct": 0, "attempts": 0})

def update_performance(topic, correct):
    # memoize user performance results
    if topic not in performance_cache:
        performance_cache[topic] = {"correct": 0, "attempts": 0}
    performance_cache[topic]["attempts"] += 1
    if correct:
        performance_cache[topic]["correct"] += 1
