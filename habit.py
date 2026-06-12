import datetime
from typing import List

class HabitError(Exception):
    pass

class HabitNotFoundError(HabitError):
    pass

class DuplicateHabitError(HabitError):
    pass

class InvalidFrequencyError(HabitError):
    pass

class Habit:

    VALID_FREQUENCIES = ("daily", "weekly")
    __slots__ = ['_name', '_frequency', '_completion_history', '_streak']

    def __init__(self, name: str, frequency: str) -> None:
        if not name or not name.strip():
            raise ValueError("Le nom de l'habitude ne peut pas être vide.")
            
        freq_lower = frequency.lower()
        if freq_lower not in self.VALID_FREQUENCIES:
            raise InvalidFrequencyError(
                f"Fréquence invalide « {frequency} ». Indiquez « quotidien » ou « hebdomadaire » (ou daily / weekly)."
            )
            
        self._name = name.strip()
        self._frequency = freq_lower
        self._completion_history: List[str] = []
        self._streak = 0

    @staticmethod
    def _frequence_affichage(code: str) -> str:
        return "quotidien" if code == "daily" else "hebdomadaire"

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Le nom de l'habitude ne peut pas être vide.")
        self._name = value.strip()

    @property
    def frequency(self) -> str:
        return self._frequency

    @frequency.setter
    def frequency(self, value: str) -> None:
        freq_lower = value.lower()
        if freq_lower not in self.VALID_FREQUENCIES:
            raise InvalidFrequencyError(
                f"Fréquence invalide « {value} ». Indiquez « quotidien » ou « hebdomadaire » (ou daily / weekly)."
            )
        self._frequency = freq_lower

    @property
    def completion_history(self) -> List[str]:
        return self._completion_history.copy()

    @property
    def streak(self) -> int:
        return self._streak

    def check(self) -> None:
        today_str = datetime.date.today().isoformat()
        if today_str not in self._completion_history:
            self._completion_history.append(today_str)
            self._streak = self.get_streak()

    def get_streak(self) -> int:
        if not self._completion_history:
            return 0
            
        unique_dates = sorted(list(set(self._completion_history)))
        last_date = datetime.date.fromisoformat(unique_dates[-1])
        today = datetime.date.today()
        
        max_gap = 1 if self._frequency == "daily" else 7
        
        if (today - last_date).days > max_gap:
            return 0

        def _calc_streak_recursive(dates: List[str], index: int) -> int:
            if index <= 0:
                return 1
            curr_d = datetime.date.fromisoformat(dates[index])
            prev_d = datetime.date.fromisoformat(dates[index - 1])
            
            if (curr_d - prev_d).days <= max_gap:
                return 1 + _calc_streak_recursive(dates, index - 1)
            return 1
            
        return _calc_streak_recursive(unique_dates, len(unique_dates) - 1)

    def completion_rate(self) -> float:
        if not self._completion_history:
            return 0.0
        unique_dates = sorted(list(set(self._completion_history)))
        first_date = datetime.date.fromisoformat(unique_dates[0])
        today = datetime.date.today()
        days_passed = (today - first_date).days + 1
        if days_passed <= 0:
            return 1.0
            
        rate = len(unique_dates) / days_passed
        return min(rate, 1.0)
        
    def __str__(self) -> str:
        f_aff = self._frequence_affichage(self._frequency)
        return f"Habitude « {self._name} » ({f_aff}) — Série : {self._streak}"
        
    def __repr__(self) -> str:
        return f"Habit('{self._name}', '{self._frequency}')"

class DailyHabit(Habit):
    def __init__(self, name: str) -> None:
        super().__init__(name, "daily")

class WeeklyHabit(Habit):
    def __init__(self, name: str) -> None:
        super().__init__(name, "weekly")
        
    def get_streak(self) -> int:
        if not self._completion_history:
            return 0
            
        unique_dates = sorted(list(set(self._completion_history)))
        last_date = datetime.date.fromisoformat(unique_dates[-1])
        today = datetime.date.today()
        
        if (today - last_date).days > 7:
            return 0

        def _calc_streak_recursive(dates: List[str], index: int) -> int:
            if index <= 0:
                return 1
            curr_d = datetime.date.fromisoformat(dates[index])
            prev_d = datetime.date.fromisoformat(dates[index - 1])
            
            if (curr_d - prev_d).days <= 7:
                return 1 + _calc_streak_recursive(dates, index - 1)
            return 1
            
        return _calc_streak_recursive(unique_dates, len(unique_dates) - 1)

if __name__ == "__main__":
    h = DailyHabit("Read")
    h.check()
    print(h)
    
    wh = WeeklyHabit("Run")
    wh.check()
    print(wh)
