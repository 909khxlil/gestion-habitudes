import time
import datetime
from typing import Callable, Any, TypeVar, List

from habit import Habit

T = TypeVar('T')

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_success(message: str) -> None:
    print(f"{Colors.OKGREEN}{message}{Colors.ENDC}")

def print_error(message: str) -> None:
    print(f"{Colors.FAIL}{message}{Colors.ENDC}")

def print_header(message: str) -> None:
    print(f"{Colors.BOLD}{Colors.OKCYAN}{message}{Colors.ENDC}")

def timer(func: Callable[..., Any]) -> Callable[..., Any]:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        elapsed = end_time - start_time
        print(f"{Colors.WARNING}[Chrono] {func.__name__} : {elapsed:.5f} s{Colors.ENDC}")
        return result
    return wrapper

def format_date(date_obj: datetime.date) -> str:
    return date_obj.strftime("%d/%m/%Y")

def validate_frequency(freq: str) -> bool:
    k = freq.lower().strip()
    return k in Habit.VALID_FREQUENCIES or k in ("quotidien", "hebdomadaire")

def get_uncompleted_message(uncompleted_habits: List[Habit]) -> str:
    if not uncompleted_habits:
        return ""
    names = ", ".join(h.name for h in uncompleted_habits)
    return f"{Colors.FAIL}⚠️ Pas encore fait aujourd'hui : {names}{Colors.ENDC}"

if __name__ == "__main__":
    print_header("--- Test des utilitaires ---")
    print_success("Message de succès.")
    print_error("Message d'erreur.")
    
    @timer
    def dummy_task() -> None:
        time.sleep(0.1)
        
    print("Tâche chronométrée :")
    dummy_task()
    print(f"Date formatée : {format_date(datetime.date.today())}")
