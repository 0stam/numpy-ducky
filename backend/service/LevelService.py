from backend.repository.LevelRepository import LevelRepository

class LevelService:
    def __init__(self, level_repo: LevelRepository) -> None:
        self._level_repo = level_repo


    def get_all_levels(self):
        return self._level_repo.get_all_levels()

    def get_level_by_id(self, level_id: int):
        return self._level_repo.get_level_by_id(level_id)
    

    # -> numpy array 
    # mozliwe "0-9 [](),:-" - jeszcze sprawdzic
    def check_user_solution(self, level_id: int, user_code: str):
        # Implementacja sprawdzania rozwiązania użytkownika
        # To jest miejsce na logikę sprawdzania poprawności kodu użytkownika
        pass
    


# uruchomienie w main.py
def main():
    levelsRepo = LevelRepository("backend/data/levels.json")

    print(levelsRepo.get_all_levels())


if __name__ == "__main__":
    main()