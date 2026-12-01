import random

MOVES = ["камень", "ножницы", "бумага"]
BEATS = {"камень": "ножницы", "ножницы": "бумага", "бумага": "камень"}
KEYS = {"1": "камень", "2": "ножницы", "3": "бумага"}


state = {
    "player": 0,
    "comp": 0,
    "history": [],
    "stats": {"камень": 0, "ножницы": 0, "бумага": 0},
}


def play_round(player_move):
    comp_move = random.choice(MOVES)
    state["stats"][player_move] += 1

    if player_move == comp_move:
        result = "ничья"
    elif BEATS[player_move] == comp_move:
        state["player"] += 1
        result = "игрок"
    else:
        state["comp"] += 1
        result = "компьютер"

    state["history"].append((player_move, comp_move, result))
    print(f"  {player_move} vs {comp_move} -> {result}")
    print(f"  Счёт: {state['player']} : {state['comp']}")


TARGET = 3
print(f"Играем до {TARGET} побед. Ввод: 1-камень/2-ножницы/3-бумага, q — выход.")

while state["player"] < TARGET and state["comp"] < TARGET:
    raw = input("Ваш ход: ").strip().lower()
    if raw == "q":
        break
    if raw not in KEYS:
        print("Неверный ввод")
        continue
    play_round(KEYS[raw])

print("\nИстория:")
for i, (p, c, r) in enumerate(state["history"], 1):
    print(f"  {i}. {p} vs {c} -> {r}")

print("\nСтатистика ходов игрока:", state["stats"])
print(f"Счёт: {state['player']} : {state['comp']}")

if state["player"] >= TARGET:
    print("Победил игрок")
elif state["comp"] >= TARGET:
    print("Победил компьютер")
else:
    print("Игра прервана")
