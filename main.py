from typing import Optional

from tracker import HabitTracker
from habit import Habit, HabitError
from persistence import JSONDataSource
from stat_engine import StatEngine
from utils import print_success, print_error, print_header, Colors, get_uncompleted_message


def _normaliser_frequence(s: str) -> str:
    k = s.lower().strip()
    if k in ("daily", "quotidien"):
        return "daily"
    if k in ("weekly", "hebdomadaire"):
        return "weekly"
    return k


def _normaliser_tri(s: str) -> Optional[str]:
    k = s.lower().strip()
    if k in ("streak", "serie", "série"):
        return "streak"
    if k in ("rate", "taux"):
        return "rate"
    return None


def _libelle_tri(cle: str) -> str:
    return "série" if cle == "streak" else "taux"


def main() -> None:

    print_header("Bienvenue dans le suivi d'habitudes !")
    print(
        f"{Colors.OKBLUE}Commandes : ajouter, liste, trier par <série/taux>, cocher, statistiques, "
        f"modifier, rappels, supprimer, quitter (alias anglais : add, list, sort by, check, stats, modify, reminders, remove, quit){Colors.ENDC}"
    )
    
    on_save = lambda: print(f"{Colors.OKCYAN}[Système] Données enregistrées.{Colors.ENDC}")
    data_source = JSONDataSource("habits.json", on_save=on_save)
    tracker = HabitTracker(data_source)
    
    uncompleted = tracker.get_uncompleted_today()
    if uncompleted:
        print(get_uncompleted_message(uncompleted))
    
    while True:
        try:
            user_input = input(f"\n{Colors.BOLD}habitudes>{Colors.ENDC} ").strip()
            if not user_input:
                continue
                
            parts = user_input.split()
            command = parts[0].lower()
            args = parts[1:]
            
            if command == "sort" and len(args) > 1 and args[0].lower() == "by":
                command = "sort_by"
                args = args[1:]
            elif command == "trier" and len(args) > 0 and args[0].lower() == "par":
                command = "sort_by"
                args = args[1:]

            match command:
                case "quit" | "exit" | "quitter" | "sortie":
                    print_header("Au revoir !")
                    break
                    
                case "reminders" | "rappels":
                    uncompleted = tracker.get_uncompleted_today()
                    if uncompleted:
                        print(get_uncompleted_message(uncompleted))
                    else:
                        print_success("Toutes les habitudes sont faites pour aujourd'hui !")
                        
                case "add" | "ajouter":
                    if len(args) < 2:
                        print_error("Utilisation : ajouter <nom> <quotidien|hebdomadaire> (ou daily|weekly)")
                        continue
                    frequency = args[-1]
                    name = " ".join(args[:-1])
                    nf = _normaliser_frequence(frequency)
                    try:
                        habit = Habit(name, nf)
                    except (ValueError, HabitError) as e:
                        print_error(str(e))
                        continue
                    tracker.add(habit)
                    aff = Habit._frequence_affichage(habit.frequency)
                    print_success(f"Habitude ajoutée : « {name} » ({aff})")
                    
                case "list" | "liste":
                    habits = tracker.list_all(sort_by="streak")
                    if not habits:
                        print_error("Aucune habitude enregistrée.")
                    else:
                        print_header("Habitudes (tri par série) :")
                        for idx, h in enumerate(habits, 1):
                            aff = Habit._frequence_affichage(h.frequency)
                            print(
                                f"{idx}. {Colors.OKCYAN}{h.name}{Colors.ENDC} "
                                f"(Fréquence : {aff}, Série : {h.streak}, Taux : {h.completion_rate()*100:.1f} %)"
                            )
                            
                case "sort_by":
                    if not args:
                        print_error("Utilisation : trier par <série|taux> (ou sort by <streak|rate>)")
                        continue
                    sort_key = _normaliser_tri(args[0])
                    if sort_key is None:
                        print_error("Clé de tri invalide. Utilisez « série » ou « taux » (ou streak / rate).")
                        continue
                    
                    habits = tracker.list_all(sort_by=sort_key)
                    if not habits:
                        print_error("Aucune habitude enregistrée.")
                    else:
                        lib = _libelle_tri(sort_key)
                        print_header(f"Habitudes (tri par {lib}) :")
                        for idx, h in enumerate(habits, 1):
                            aff = Habit._frequence_affichage(h.frequency)
                            print(
                                f"{idx}. {Colors.OKCYAN}{h.name}{Colors.ENDC} "
                                f"(Fréquence : {aff}, Série : {h.streak}, Taux : {h.completion_rate()*100:.1f} %)"
                            )
                            
                case "modify" | "modifier":
                    if len(args) < 2:
                        print_error(
                            "Utilisation : modifier <nom> nom=<nouveau> OU modifier <nom> freq=<quotidien|hebdomadaire>"
                        )
                        continue
                        
                    param_arg = args[-1]
                    target_name = " ".join(args[:-1])
                    
                    if "=" not in param_arg:
                        print_error(
                            "Utilisation : modifier <nom> nom=<nouveau> OU modifier <nom> freq=<quotidien|hebdomadaire>"
                        )
                        continue
                    cle, valeur = param_arg.split("=", 1)
                    cle_l = cle.lower()
                    
                    if cle_l in ("name", "nom"):
                        tracker.modify_habit(target_name, new_name=valeur)
                        print_success(f"Habitude renommée : « {valeur} »")
                    elif cle_l in ("freq", "frequence", "fréquence"):
                        nf = _normaliser_frequence(valeur)
                        try:
                            tracker.modify_habit(target_name, new_frequency=nf)
                        except HabitError as e:
                            print_error(str(e))
                            continue
                        aff = Habit._frequence_affichage(nf)
                        print_success(f"Fréquence mise à jour : {aff}")
                    else:
                        print_error(
                            "Utilisation : modifier <nom> nom=<nouveau> OU modifier <nom> freq=<quotidien|hebdomadaire>"
                        )

                case "check" | "cocher":
                    if not args:
                        print_error("Utilisation : cocher <nom> (ou check <name>)")
                        continue
                    name = " ".join(args)
                    habit = tracker.get_by_name(name)
                    habit.check()
                    tracker.save()
                    print_success(f"Habitude « {name} » cochée ! Série actuelle : {habit.streak}")
                        
                case "stats" | "statistiques":
                    habits = tracker.list_all()
                    if not habits:
                        print_error("Aucune habitude enregistrée.")
                    else:
                        best = StatEngine.best_current_streak(habits)
                        total = StatEngine.total_completions(habits)
                        active = StatEngine.active_habits(habits)
                        print_header("--- Statistiques ---")
                        print(f"Total des validations : {Colors.OKGREEN}{total}{Colors.ENDC}")
                        print(f"Meilleure série en cours : {Colors.OKGREEN}{best}{Colors.ENDC}")
                        print(f"Habitudes actives : {len(active)} / {len(habits)}")
                        
                        ranking = StatEngine.habit_ranking(habits)
                        print("\nClassement (taux de complétion) :")
                        for idx, (n, r) in enumerate(ranking, 1):
                            print(f"{idx}. {n} : {r*100:.1f} %")
                            
                case "remove" | "supprimer":
                    if not args:
                        print_error("Utilisation : supprimer <nom> (ou remove <name>)")
                        continue
                    name = " ".join(args)
                    tracker.remove(name)
                    print_success(f"Habitude supprimée : « {name} »")
                        
                case _:
                    print_error(f"Commande inconnue : {command}")
                    
        except HabitError as he:
            print_error(f"Erreur : {he}")
        except KeyboardInterrupt:
            print_header("\nAu revoir !")
            break
        except Exception as e:
            print_error(f"Erreur inattendue : {e}")

if __name__ == "__main__":
    main()
