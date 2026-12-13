import tkinter as tk
import random
import time

W = 700
H = 450

BG = "#0b0f1a"
GREEN = "#22ff88"
RED = "#ff3355"
YELLOW = "#ffd22e"
CYAN = "#33ccff"
WHITE = "#e8f0ff"
GREY = "#4a5570"

# game variables
state = "menu"   # menu, waiting, go, decoy, pause, locked, gameover
level = 1
score = 0
lives = 3
hits = 0
streak = 0
times = []
go_time = 0
window = 850
timer = None
best = 0

try:
    f = open("best.txt")
    best = int(f.read())
    f.close()
except (FileNotFoundError, ValueError):
    best = 0


def set_timer(ms, func):
    global timer
    if timer is not None:
        root.after_cancel(timer)
    timer = root.after(ms, func)


def draw_top():
    canvas.create_text(20, 22, anchor="w", fill=CYAN, font=("Consolas", 14, "bold"), text=f"LEVEL {level}")
    canvas.create_text(W / 2, 22, fill=WHITE, font=("Consolas", 14, "bold"), text=f"SCORE {score}")
    canvas.create_text(W - 20, 22, anchor="e", fill=RED, font=("Consolas", 16, "bold"), text="♥ " * lives)
    canvas.create_text(20, 46, anchor="w", fill=GREY, font=("Consolas", 10), text=f"BEST {best}   STREAK {streak}")


def draw_circle(color, big, small, bar=False):
    canvas.delete("all")
    draw_top()
    canvas.create_oval(232, 117, 468, 353, outline=color, width=3)
    canvas.create_oval(250, 135, 450, 335, fill=color, outline="")
    canvas.create_text(W / 2, 235, text=big, fill=BG, font=("Consolas", 30, "bold"))
    canvas.create_text(W / 2, 375, text=small, fill=WHITE, font=("Consolas", 14))
    if bar:
        canvas.create_rectangle(100, 410, 600, 424, outline=GREY)
        canvas.create_rectangle(100, 410, 600, 424, fill=color, outline="", tags="bar")


def update_bar():
    if state != "go" and state != "decoy":
        return
    passed = (time.time() - go_time) * 1000
    left = max(0, 1 - passed / window)
    canvas.coords("bar", 100, 410, 100 + 500 * left, 424)
    canvas.after(16, update_bar)


def draw_menu():
    canvas.delete("all")
    canvas.create_text(W / 2, 90, text="OVERDRIVE", fill=GREEN, font=("Consolas", 54, "bold"))
    canvas.create_text(W / 2, 145, text="R E A C T I O N   P R O T O C O L", fill=CYAN, font=("Consolas", 14, "bold"))
    rules = [
        "Click when the circle turns GREEN.",
        "Do NOT click on YELLOW. That's a decoy.",
        "Too early, too late, or a decoy = lose a life.",
        "It gets faster. And meaner.",
    ]
    y = 215
    for line in rules:
        canvas.create_text(W / 2, y, text=line, fill=WHITE, font=("Consolas", 13))
        y += 28
    canvas.create_text(W / 2, 365, text=f"BEST SCORE: {best}", fill=YELLOW, font=("Consolas", 14, "bold"))
    canvas.create_text(W / 2, 410, text="[ CLICK OR PRESS SPACE TO START ]", fill=GREEN, font=("Consolas", 13, "bold"))


def draw_gameover():
    if len(times) > 0:
        avg = int(sum(times) / len(times))
        fastest = int(min(times))
        stats = f"Average: {avg} ms     Fastest: {fastest} ms"
    else:
        stats = "No successful reactions recorded."

    canvas.delete("all")
    canvas.create_text(W / 2, 90, text="SYSTEM FAILURE", fill=RED, font=("Consolas", 42, "bold"))
    canvas.create_text(W / 2, 170, text=f"SCORE: {score}", fill=WHITE, font=("Consolas", 28, "bold"))
    canvas.create_text(W / 2, 215, text=f"Reached level {level}", fill=CYAN, font=("Consolas", 14))
    canvas.create_text(W / 2, 250, text=stats, fill=WHITE, font=("Consolas", 13))
    if score >= best and score > 0:
        canvas.create_text(W / 2, 300, text="*** NEW HIGH SCORE ***", fill=YELLOW, font=("Consolas", 18, "bold"))
    else:
        canvas.create_text(W / 2, 300, text=f"Best: {best}", fill=GREY, font=("Consolas", 14))
    canvas.create_text(W / 2, 400, text="[ CLICK OR PRESS SPACE TO REBOOT ]", fill=GREEN, font=("Consolas", 13, "bold"))


def new_game():
    global level, score, lives, hits, streak, times
    level = 1
    score = 0
    lives = 3
    hits = 0
    streak = 0
    times = []
    start_round()


def start_round():
    global state
    state = "waiting"
    draw_circle(RED, "WAIT", "Stay ready...")
    low = max(500, 1500 - level * 60)
    high = max(low + 700, 3500 - level * 100)
    set_timer(random.randint(low, high), show_signal)


def show_signal():
    global state, window, go_time
    window = max(300, 850 - (level - 1) * 45)
    go_time = time.time()

    decoy_chance = 0
    if level >= 3:
        decoy_chance = min(0.4, 0.08 * (level - 2))

    if random.random() < decoy_chance:
        state = "decoy"
        draw_circle(YELLOW, "DON'T", "Hold still!", True)
        set_timer(window, decoy_ok)
    else:
        state = "go"
        draw_circle(GREEN, "GO!", "CLICK NOW", True)
        set_timer(window, too_slow)
    update_bar()


def hit():
    global state, score, hits, streak, level
    ms = (time.time() - go_time) * 1000
    times.append(ms)
    hits += 1
    streak += 1

    points = max(10, int(window - ms)) + level * 10 + streak * 5
    score += points
    level = 1 + hits // 2

    if ms < 200:
        rank = "INHUMAN"
    elif ms < 250:
        rank = "ELITE"
    elif ms < 320:
        rank = "SHARP"
    elif ms < 450:
        rank = "SOLID"
    else:
        rank = "SLOW"

    state = "pause"
    draw_circle(CYAN, f"{int(ms)}ms", f"{rank}   +{points}")
    set_timer(1000, start_round)


def decoy_ok():
    global state, score, hits, streak, level
    hits += 1
    streak += 1
    score += 50
    level = 1 + hits // 2
    state = "pause"
    draw_circle(CYAN, "SAFE", "Decoy ignored   +50")
    set_timer(1000, start_round)


def too_slow():
    miss("TOO SLOW")


def miss(reason):
    global state, lives, streak
    lives -= 1
    streak = 0
    if lives <= 0:
        end_game()
    else:
        state = "pause"
        draw_circle(RED, "MISS", reason)
        set_timer(1200, start_round)


def end_game():
    global state, best
    if score > best:
        best = score
        f = open("best.txt", "w")
        f.write(str(best))
        f.close()
    state = "locked"
    draw_gameover()
    set_timer(700, unlock)


def unlock():
    global state
    state = "gameover"


def click(event=None):
    if state == "menu" or state == "gameover":
        new_game()
    elif state == "waiting":
        miss("TOO EARLY")
    elif state == "go":
        hit()
    elif state == "decoy":
        miss("FELL FOR THE DECOY")


root = tk.Tk()
root.title("OVERDRIVE: Reaction Protocol")
root.resizable(False, False)

canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
canvas.pack()
canvas.bind("<Button-1>", click)
root.bind("<space>", click)

draw_menu()
root.mainloop()
