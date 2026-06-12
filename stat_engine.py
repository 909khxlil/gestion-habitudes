from functools import reduce
from typing import List, Tuple
from datetime import date, timedelta
from habit import Habit

class StatEngine:
    
    @staticmethod
    def best_current_streak(habits: List[Habit]) -> int:
        if not habits:
            return 0
        streaks = map(lambda h: h.streak, habits)
        return reduce(lambda a, b: a if a > b else b, streaks, 0)
        
    @staticmethod
    def active_habits(habits: List[Habit]) -> List[Habit]:
        return list(filter(lambda h: h.streak > 0, habits))
        
    @staticmethod
    def monthly_completion_rate(habit: Habit) -> float:
        today = date.today()
        thirty_days_ago = today - timedelta(days=30)
        
        def is_within_30_days(date_str: str) -> bool:
            try:
                d = date.fromisoformat(date_str)
                return thirty_days_ago <= d <= today
            except ValueError:
                return False
                
        unique_history = list(set(habit.completion_history))
        recent_completions = list(filter(is_within_30_days, unique_history))
        return len(recent_completions) / 30.0

    @staticmethod
    def weekly_completion_rate(habit: Habit) -> float:
        today = date.today()
        seven_days_ago = today - timedelta(days=7)
        
        def is_within_7_days(date_str: str) -> bool:
            try:
                d = date.fromisoformat(date_str)
                return seven_days_ago <= d <= today
            except ValueError:
                return False
                
        unique_history = list(set(habit.completion_history))
        recent_completions = list(filter(is_within_7_days, unique_history))
        return len(recent_completions) / 7.0

    @staticmethod
    def total_completions(habits: List[Habit]) -> int:
        if not habits:
            return 0
        completions_counts = map(lambda h: len(set(h.completion_history)), habits)
        return reduce(lambda a, b: a + b, completions_counts, 0)

    @staticmethod
    def habit_ranking(habits: List[Habit]) -> List[Tuple[str, float]]:
        tuples = map(lambda h: (h.name, h.completion_rate()), habits)
        return sorted(list(tuples), key=lambda t: t[1], reverse=True)

if __name__ == "__main__":
    from habit import DailyHabit
    h1 = DailyHabit("Read")
    h2 = DailyHabit("Code")
    habits = [h1, h2]
    
    print(f"Meilleure série : {StatEngine.best_current_streak(habits)}")
    print(f"Classement : {StatEngine.habit_ranking(habits)}")
