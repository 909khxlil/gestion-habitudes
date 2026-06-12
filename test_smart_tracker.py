import unittest
import datetime
import os

from habit import Habit, DailyHabit, WeeklyHabit, HabitNotFoundError, DuplicateHabitError, InvalidFrequencyError
from tracker import HabitTracker
from stat_engine import StatEngine
from persistence import JSONDataSource

class TestHabitAndSubclasses(unittest.TestCase):
    def test_creation_validation(self) -> None:
        with self.assertRaises(ValueError):
            Habit("", "daily")
        with self.assertRaises(InvalidFrequencyError):
            Habit("Code", "monthly")
            
        h = DailyHabit("Read")
        self.assertEqual(h.name, "Read")
        self.assertEqual(h.frequency, "daily")
        
    def test_daily_streak(self) -> None:
        h = DailyHabit("Code")
        today = datetime.date.today()
        h._completion_history = [
            (today - datetime.timedelta(days=3)).isoformat(),
            (today - datetime.timedelta(days=2)).isoformat()
        ]
        self.assertEqual(h.get_streak(), 0)
        
        h._completion_history = [
            (today - datetime.timedelta(days=2)).isoformat(),
            (today - datetime.timedelta(days=1)).isoformat()
        ]
        self.assertEqual(h.get_streak(), 2)

    def test_weekly_streak(self) -> None:
        wh = WeeklyHabit("Gym")
        today = datetime.date.today()
        
        wh._completion_history = [
            (today - datetime.timedelta(days=6)).isoformat()
        ]
        self.assertEqual(wh.get_streak(), 1)
        
        wh._completion_history = [
            (today - datetime.timedelta(days=8)).isoformat()
        ]
        self.assertEqual(wh.get_streak(), 0)

    def test_completion_rate(self) -> None:
        h = DailyHabit("Read")
        self.assertEqual(h.completion_rate(), 0.0)
        
        today = datetime.date.today()
        h._completion_history = [
            (today - datetime.timedelta(days=1)).isoformat(),
            today.isoformat()
        ]
        self.assertEqual(h.completion_rate(), 1.0)
        
    def test_str_repr(self) -> None:
        h = DailyHabit("Read")
        self.assertIn("Read", str(h))
        self.assertIn("quotidien", str(h))
        self.assertEqual(repr(h), "Habit('Read', 'daily')")


class TestHabitTracker(unittest.TestCase):
    def setUp(self) -> None:
        self.tracker = HabitTracker()
        
    def test_add_duplicate(self) -> None:
        self.tracker.add(DailyHabit("Run"))
        with self.assertRaises(DuplicateHabitError):
            self.tracker.add(DailyHabit("run"))
            
    def test_get_not_found(self) -> None:
        with self.assertRaises(HabitNotFoundError):
            self.tracker.get_by_name("Ghost")
            
    def test_remove_not_found(self) -> None:
        with self.assertRaises(HabitNotFoundError):
            self.tracker.remove("Ghost")
            
    def test_modify_habit(self) -> None:
        self.tracker.add(DailyHabit("Run"))
        self.tracker.modify_habit("Run", new_name="Sprint", new_frequency="weekly")
        
        h = self.tracker.get_by_name("Sprint")
        self.assertEqual(h.name, "Sprint")
        self.assertEqual(h.frequency, "weekly")
        
        self.tracker.add(DailyHabit("Walk"))
        with self.assertRaises(DuplicateHabitError):
            self.tracker.modify_habit("Sprint", new_name="walk")

    def test_sorting(self) -> None:
        h1 = DailyHabit("H1")
        h2 = DailyHabit("H2")
        h1._streak = 5
        h2._streak = 10
        self.tracker.add(h1)
        self.tracker.add(h2)
        
        sorted_habits = self.tracker.list_all(sort_by="streak")
        self.assertEqual(sorted_habits[0].name, "H2")
        
    def test_uncompleted_today(self) -> None:
        h1 = DailyHabit("Done")
        h2 = DailyHabit("NotDone")
        h1.check()
        self.tracker.add(h1)
        self.tracker.add(h2)
        
        uncompleted = self.tracker.get_uncompleted_today()
        self.assertEqual(len(uncompleted), 1)
        self.assertEqual(uncompleted[0].name, "NotDone")


class TestStatEngine(unittest.TestCase):
    def test_empty_lists(self) -> None:
        self.assertEqual(StatEngine.best_current_streak([]), 0)
        self.assertEqual(StatEngine.total_completions([]), 0)
        self.assertEqual(StatEngine.habit_ranking([]), [])
        
    def test_weekly_rate_and_ranking(self) -> None:
        h1 = DailyHabit("H1")
        h2 = DailyHabit("H2")
        
        today = datetime.date.today()
        h1._completion_history = [(today - datetime.timedelta(days=i)).isoformat() for i in range(7)]
        h2._completion_history = [(today - datetime.timedelta(days=i)).isoformat() for i in range(3)]
        
        self.assertEqual(StatEngine.weekly_completion_rate(h1), 1.0)
        self.assertAlmostEqual(StatEngine.weekly_completion_rate(h2), 3/7)
        
        ranking = StatEngine.habit_ranking([h1, h2])
        self.assertEqual(ranking[0][0], "H1")


class TestJSONDataSource(unittest.TestCase):
    def setUp(self) -> None:
        self.test_file = "test_persistence.json"
        
    def tearDown(self) -> None:
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
            
    def test_save_load_callback(self) -> None:
        self.callback_called = False
        def on_save() -> None:
            self.callback_called = True
            
        ds = JSONDataSource(self.test_file, on_save=on_save)
        ds.save([DailyHabit("Test")])
        self.assertTrue(self.callback_called)
        
        loaded = list(ds.load())
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["name"], "Test")
        
    def test_corrupted_json(self) -> None:
        with open(self.test_file, "w") as f:
            f.write("{invalid json]")
            
        ds = JSONDataSource(self.test_file)
        loaded = list(ds.load())
        self.assertEqual(len(loaded), 0)


if __name__ == "__main__":
    unittest.main()
