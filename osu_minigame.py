import math
import random
import tkinter as tk

WIDTH, HEIGHT = 900, 600
GAME_TIME = 30
RADIUS = 35
POINTS_PER_HIT = 10
MISS_PENALTY = 22
CIRCLE_LIFETIME_MS = 720
RED_TIME_MS = 250
MIN_STEP, MAX_STEP = 120, 300
HUD_HEIGHT = 80

MIN_X, MAX_X = RADIUS + 10, WIDTH - RADIUS - 10
MIN_Y, MAX_Y = HUD_HEIGHT + RADIUS, HEIGHT - RADIUS - 10

BG = "#1b2540"
CIRCLE_COLOR = "#6c6fe0"
CIRCLE_BORDER = "#b9bbff"
LINE_COLOR = "#4a4f9c"
FAIL_COLOR = "#e04848"
FAIL_BORDER = "#ff9a9a"
TIMER_COLOR = "#9be564"
SCORE_COLOR = "#8f9bff"
TEXT_COLOR = "#e8eaff"
FONT = "Arial"


def create_button(parent, text, command):
    return tk.Button(parent, text=text, font=(FONT, 18, "bold"),
                     bg=CIRCLE_COLOR, fg="white", width=14, pady=8,
                     cursor="hand2", command=command)


class OsuGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("OSU!")
        self.geometry(f"{WIDTH}x{HEIGHT}")
        self.resizable(False, False)

        self.score = 0
        self.best_score = 0
        self.time_left = 0
        self.number = 1
        
        self.current = (0, 0)
        self.next_pos = (0, 0)
        self.failing = False
        self.chain_job = None

        self.menu_frame = self.build_menu()
        self.result_frame = self.build_result()
        
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.canvas.bind("<Button-1>", self.on_click)

        self.show_menu()

    def hide_all(self):
        self.menu_frame.pack_forget()
        self.canvas.pack_forget()
        self.result_frame.pack_forget()

    def show_menu(self):
        self.hide_all()
        self.menu_frame.pack(fill="both", expand=True)

    def build_menu(self):
        frame = tk.Frame(self, bg=BG)
        
        title = tk.Label(frame, text="OSU!", font=(FONT, 64, "bold"), bg=BG, fg=TEXT_COLOR)
        title.pack(pady=(100, 5))
        
        rules_text = (f"Жми на кружки по порядку: 1, 2, 3, 4...\n"
                      f"Каждый кружок живёт {CIRCLE_LIFETIME_MS / 1000:g} сек. "
                      f"Не успел - штраф {MISS_PENALTY} очков и счёт кружков с 1.\n"
                      f"Игра длится {GAME_TIME} сек.")
        rules = tk.Label(frame, text=rules_text, font=(FONT, 14), bg=BG, fg=SCORE_COLOR)
        rules.pack(pady=(0, 35))
        
        create_button(frame, "Играть", self.start_game).pack(pady=8)
        create_button(frame, "Выход", self.destroy).pack(pady=8)
        return frame

    def build_result(self):
        frame = tk.Frame(self, bg=BG)
        
        title = tk.Label(frame, text="Время вышло!", font=(FONT, 40, "bold"), bg=BG, fg=TIMER_COLOR)
        title.pack(pady=(110, 10))
        
        self.result_score_label = tk.Label(frame, font=(FONT, 24), bg=BG, fg=SCORE_COLOR)
        self.result_score_label.pack()
        
        self.result_best_label = tk.Label(frame, font=(FONT, 16), bg=BG, fg=TEXT_COLOR)
        self.result_best_label.pack(pady=(5, 40))
        
        create_button(frame, "Играть снова", self.start_game).pack(pady=8)
        create_button(frame, "В меню", self.show_menu).pack(pady=8)
        return frame

    def start_game(self):
        self.score = 0
        self.time_left = GAME_TIME
        self.canvas.delete("all")
        
        self.hide_all()
        self.canvas.pack(fill="both", expand=True)
        
        self.start_chain()
        self.update_timer()

    def update_timer(self):
        self.draw_hud()
        if self.time_left <= 0:
            self.finish_game()
        else:
            self.time_left -= 1
            self.after(1000, self.update_timer)

    def finish_game(self):
        if self.chain_job:
            self.after_cancel(self.chain_job)
            
        self.best_score = max(self.best_score, self.score)
        self.result_score_label.config(text=f"Ваш счёт: {self.score}")
        self.result_best_label.config(text=f"Рекорд: {self.best_score}")
        
        self.hide_all()
        self.result_frame.pack(fill="both", expand=True)

    def start_chain(self):
        self.failing = False
        self.number = 1
        self.current = self.random_point()
        self.next_pos = self.point_near(self.current)
        self.show_circles()

    def show_circles(self):
        self.draw_targets()
        self.chain_job = self.after(CIRCLE_LIFETIME_MS, self.miss)

    def on_click(self, event):
        if self.failing:
            return
        
        x, y = self.current
        distance = math.dist((event.x, event.y), (x, y))
        
        if distance <= RADIUS:
            if self.chain_job:
                self.after_cancel(self.chain_job)
            
            self.score += POINTS_PER_HIT
            self.number += 1
            self.current = self.next_pos
            self.next_pos = self.point_near(self.current)
            
            self.draw_hud()
            self.show_circles()

    def miss(self):
        self.failing = True
        self.score = max(0, self.score - MISS_PENALTY)
        
        self.draw_hud()
        self.draw_targets()
        
        self.chain_job = self.after(RED_TIME_MS, self.start_chain)

    def random_point(self):
        return random.randint(MIN_X, MAX_X), random.randint(MIN_Y, MAX_Y)

    def point_near(self, point):
        while True:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.randint(MIN_STEP, MAX_STEP)
            x = int(point[0] + distance * math.cos(angle))
            y = int(point[1] + distance * math.sin(angle))
            
            if MIN_X <= x <= MAX_X and MIN_Y <= y <= MAX_Y:
                return x, y

    def draw_hud(self):
        self.canvas.delete("hud")
        self.canvas.create_text(WIDTH // 2, 22, text=f"Время: {self.time_left}",
                                font=(FONT, 18, "bold"), fill=TIMER_COLOR, tags="hud")
        self.canvas.create_text(WIDTH // 2, 52, text=f"Счёт: {self.score}",
                                font=(FONT, 14), fill=SCORE_COLOR, tags="hud")

    def draw_targets(self):
        self.canvas.delete("target")
        x, y = self.current

        if self.failing:
            self.draw_circle(x, y, self.number, FAIL_COLOR, FAIL_BORDER)
            return

        next_x, next_y = self.next_pos
        self.canvas.create_line(x, y, next_x, next_y, fill=LINE_COLOR, width=4, tags="target")
        
        self.draw_circle(next_x, next_y, self.number + 1, CIRCLE_COLOR, CIRCLE_BORDER)
        self.draw_circle(x, y, self.number, CIRCLE_COLOR, CIRCLE_BORDER)

    def draw_circle(self, x, y, number, fill_color, border_color):
        outer_radius = RADIUS + 8
        
        self.canvas.create_oval(x - outer_radius, y - outer_radius, x + outer_radius, y + outer_radius,
                                outline=LINE_COLOR if fill_color == CIRCLE_COLOR else FAIL_COLOR,
                                width=2, tags="target")
        
        self.canvas.create_oval(x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS,
                                fill=fill_color, outline=border_color, width=3, tags="target")
        
        self.canvas.create_text(x, y, text=number, fill="white",
                                font=(FONT, 20, "bold"), tags="target")


if __name__ == "__main__":
    OsuGame().mainloop()