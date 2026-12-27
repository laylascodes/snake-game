import random
import tkinter as tk

ROWS = 25
COLS = 25
TILE_SIZE = 25
WINDOW_HEIGHT = ROWS * TILE_SIZE
WINDOW_WIDTH = COLS * TILE_SIZE
GAME_SPEED_MS = 100


class Tile:
    def __init__(self, x, y):
        self.x = x
        self.y = y


window = tk.Tk()
window.title("Snake")
window.resizable(False, False)

score = 0
high_score = 0
snake = [Tile(5 * TILE_SIZE, 5 * TILE_SIZE)]
food = None
velocity_x = 0
velocity_y = 0
game_over = False

score_label = tk.Label(
    window,
    text="Score: 0    High score: 0",
    font=("Arial", 14),
    anchor="w",
)
score_label.pack(fill="x", padx=8, pady=6)

canvas = tk.Canvas(
    window,
    bg="black",
    height=WINDOW_HEIGHT,
    width=WINDOW_WIDTH,
    borderwidth=0,
    highlightthickness=0,
)
canvas.pack()

window.update_idletasks()
window_width = window.winfo_reqwidth()
window_height = window.winfo_reqheight()
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()
window.geometry(
    f"{window_width}x{window_height}+"
    f"{(screen_width - window_width) // 2}+"
    f"{(screen_height - window_height) // 2}"
)


def place_food():
    occupied = {(segment.x, segment.y) for segment in snake}
    available = [
        (x * TILE_SIZE, y * TILE_SIZE)
        for y in range(ROWS)
        for x in range(COLS)
        if (x * TILE_SIZE, y * TILE_SIZE) not in occupied
    ]
    if not available:
        return None
    x, y = random.choice(available)
    return Tile(x, y)


food = place_food()


def update_score_label():
    score_label.config(text=f"Score: {score}    High score: {high_score}")


def change_direction(event):
    global velocity_x, velocity_y

    if game_over:
        return

    requested_direction = {
        "Up": (0, -1),
        "Down": (0, 1),
        "Left": (-1, 0),
        "Right": (1, 0),
    }.get(event.keysym)
    if requested_direction is None:
        return

    new_x, new_y = requested_direction
    if (new_x, new_y) != (-velocity_x, -velocity_y):
        velocity_x, velocity_y = new_x, new_y


def move():
    global snake, food, score, high_score, game_over

    if game_over or (velocity_x == 0 and velocity_y == 0):
        return

    head = Tile(
        snake[0].x + velocity_x * TILE_SIZE,
        snake[0].y + velocity_y * TILE_SIZE,
    )
    if (
        head.x < 0
        or head.x >= WINDOW_WIDTH
        or head.y < 0
        or head.y >= WINDOW_HEIGHT
    ):
        game_over = True
        return

    eating = head.x == food.x and head.y == food.y
    body_to_check = snake if eating else snake[:-1]
    if any(head.x == segment.x and head.y == segment.y for segment in body_to_check):
        game_over = True
        return

    snake.insert(0, head)
    if eating:
        score += 1
        high_score = max(high_score, score)
        food = place_food()
        update_score_label()
        if food is None:
            game_over = True
    else:
        snake.pop()


def draw():
    canvas.delete("all")

    if food is not None:
        canvas.create_rectangle(
            food.x,
            food.y,
            food.x + TILE_SIZE,
            food.y + TILE_SIZE,
            fill="red",
            outline="",
        )

    for index, segment in enumerate(snake):
        canvas.create_rectangle(
            segment.x,
            segment.y,
            segment.x + TILE_SIZE,
            segment.y + TILE_SIZE,
            fill="lime green" if index == 0 else "lime green",
            outline="",
        )

    if game_over:
        message = "You win!" if food is None else "Game over!"
        canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            text=f"{message}\nPress R to restart",
            fill="white",
            font=("Arial", 20, "bold"),
            justify="center",
        )


def game_tick():
    if not game_over:
        move()
    draw()
    if not game_over:
        window.after(GAME_SPEED_MS, game_tick)


def restart(event=None):
    global score, snake, food, velocity_x, velocity_y, game_over

    if not game_over:
        return

    score = 0
    snake = [Tile(5 * TILE_SIZE, 5 * TILE_SIZE)]
    food = place_food()
    velocity_x = 0
    velocity_y = 0
    game_over = False
    update_score_label()
    draw()
    window.after(GAME_SPEED_MS, game_tick)


window.bind("<KeyPress>", change_direction)
window.bind("<r>", restart)
window.bind("<R>", restart)
draw()
window.after(GAME_SPEED_MS, game_tick)
window.mainloop()
