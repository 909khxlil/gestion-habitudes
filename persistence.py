import abc
import json
import os
from typing import Generator, List, Dict, Any, Callable, Optional
from habit import Habit

class DataSource(abc.ABC):
    
    @abc.abstractmethod
    def save(self, habits: List[Habit]) -> None:
        pass
        
    @abc.abstractmethod
    def load(self) -> Generator[Dict[str, Any], None, None]:
        pass

class JSONDataSource(DataSource):
    
    def __init__(self, filepath: str = "habits.json", on_save: Optional[Callable[[], None]] = None) -> None:
        self.filepath = filepath
        self.on_save = on_save
        
    def save(self, habits: List[Habit]) -> None:
        data = []
        for h in habits:
            data.append({
                "name": h.name,
                "frequency": h.frequency,
                "completion_history": h.completion_history,
                "streak": h.streak
            })
            
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
            
        if self.on_save:
            self.on_save()
            
    def load(self) -> Generator[Dict[str, Any], None, None]:
        if not os.path.exists(self.filepath):
            return
            
        with open(self.filepath, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        yield item
            except json.JSONDecodeError:
                pass

if __name__ == "__main__":
    def on_saved() -> None:
        print("Enregistrement réussi.")
        
    ds = JSONDataSource("test_habits.json", on_save=on_saved)
    from habit import DailyHabit
    h1 = DailyHabit("Run")
    ds.save([h1])
    
    if os.path.exists("test_habits.json"):
        os.remove("test_habits.json")
