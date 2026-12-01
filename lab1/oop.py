import random

MOVES = ["камень", "ножницы", "бумага"]
BEATS = {"камень": "ножницы", "ножницы": "бумага", "бумага": "камень"}
KEYS = {"1": "камень", "2": "ножницы", "3": "бумага"}


class Game:
    def __init__(self, target=3):
        self.player = 0
        self.comp = 0
        self.history = []
        self.stats = {"камень": 0, "ножницы": 0, "бумага": 0}
        self.target = target

    def play_round(self, player_move):
        comp_move = random.choice(MOVES)
        self.stats[player_move] += 1

        if player_move == comp_move:
            result = "ничья"
        elif BEATS[player_move] == comp_move:
            self.player += 1
            result = "игрок"
        else:
            self.comp += 1
            result = "компьютер"

        self.history.append((player_move, comp_move, result))
        print(f"  {player_move} vs {comp_move} -> {result}")
        print(f"  Счёт: {self.player} : {self.comp}")

    def over(self):
        return self.player >= self.target or self.comp >= self.target

    def show_results(self):
        print("\nИстория:")
        for i, (p, c, r) in enumerate(self.history, 1):
            print(f"  {i}. {p} vs {c} -> {r}")
        print("\nСтатистика ходов игрока:", self.stats)
        print(f"Счёт: {self.player} : {self.comp}")
        if self.player >= self.target:
            print("Победил игрок")
        elif self.comp >= self.target:
            print("Победил компьютер")


game = Game(target=3)
print(f"Играем до {game.target} побед. Ввод: 1-камень/2-ножницы/3-бумага, q — выход.")

while not game.over():
    raw = input("Ваш ход: ").strip().lower()
    if raw == "q":
        break
    if raw not in KEYS:
        print("Неверный ввод")
        continue
    game.play_round(KEYS[raw])

game.show_results()
