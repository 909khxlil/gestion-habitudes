from typing import List, Optional, Any
import datetime
from habit import Habit, DailyHabit, WeeklyHabit, HabitNotFoundError, DuplicateHabitError

class HabitTracker:
    
    def __init__(self, data_source: Any = None) -> None:
        self._habits: List[Habit] = []
        self._data_source = data_source
        if self._data_source:
            self._load_from_source()

    def _load_from_source(self) -> None:
        for data in self._data_source.load():
            freq = data.get("frequency", "daily")
            name = data.get("name", "Sans nom")
            
            habit = DailyHabit(name) if freq == "daily" else WeeklyHabit(name)
            habit._completion_history = data.get("completion_history", [])
            habit._streak = data.get("streak", 0)
            self._habits.append(habit)

    def save(self) -> None:
        if self._data_source:
            self._data_source.save(self._habits)
            
    def __len__(self) -> int:
        return len(self._habits)
        
    def __str__(self) -> str:
        n = len(self)
        if n <= 1:
            return f"Suivi d'habitudes : {n} habitude"
        return f"Suivi d'habitudes : {n} habitudes"
        
    def __repr__(self) -> str:
        return f"HabitTracker(habitudes={len(self)})"

    def add(self, habit: Habit) -> None:
        for existing in self._habits:
            if existing.name.lower() == habit.name.lower():
                raise DuplicateHabitError(f"L'habitude « {habit.name} » existe déjà.")
                
        self._habits.append(habit)
        self.save()

    def remove(self, name: str) -> None:
        for habit in self._habits:
            if habit.name.lower() == name.lower():
                self._habits.remove(habit)
                self.save()
                return
        raise HabitNotFoundError(f"Habitude « {name} » introuvable.")

    def get_by_name(self, name: str) -> Habit:
        for habit in self._habits:
            if habit.name.lower() == name.lower():
                return habit
        raise HabitNotFoundError(f"Habitude « {name} » introuvable.")

    def list_all(self, sort_by: Optional[str] = None) -> List[Habit]:
        habits_copy = self._habits.copy()
        
        if sort_by == "streak":
            habits_copy.sort(key=lambda h: h.streak, reverse=True)
        elif sort_by == "rate":
            habits_copy.sort(key=lambda h: h.completion_rate(), reverse=True)
            
        return habits_copy

    def get_uncompleted_today(self) -> List[Habit]:
        today_str = datetime.date.today().isoformat()
        uncompleted = []
        for h in self._habits:
            if today_str not in h.completion_history:
                uncompleted.append(h)
        return uncompleted

    def modify_habit(self, name: str, new_name: Optional[str] = None, new_frequency: Optional[str] = None) -> None:
        habit = self.get_by_name(name)
        
        if new_name is not None:
            if new_name.lower() != name.lower():
                for existing in self._habits:
                    if existing.name.lower() == new_name.lower():
                        raise DuplicateHabitError(
                            f"Impossible de renommer : l'habitude « {new_name} » existe déjà."
                        )
            habit.name = new_name
            
        if new_frequency is not None:
            habit.frequency = new_frequency
            
        self.save()

if __name__ == "__main__":
    tracker = HabitTracker()
    h = DailyHabit("Code")
    tracker.add(h)
    print(tracker.list_all())
    
    try:
        tracker.get_by_name("NonExistent")
    except HabitNotFoundError as e:
        print(f"Erreur attendue : {e}")
