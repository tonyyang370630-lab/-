import tkinter as tk
import random
import time

# ----------------------------
# 視窗設定
# ----------------------------
WIDTH, HEIGHT = 800, 600
win = tk.Tk()
win.title("歷史人物忍者")
canvas = tk.Canvas(win, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

# ----------------------------
# 圖片縮小倍率
# ----------------------------
SCALE_FACTOR = 10  # 縮小 10 倍

# ----------------------------
# 載入圖片（a ~ e）
# ----------------------------
images = [
    tk.PhotoImage(file="Anne Boleyn.png").subsample(SCALE_FACTOR, SCALE_FACTOR),
    tk.PhotoImage(file="Charles I.png").subsample(SCALE_FACTOR, SCALE_FACTOR),
    tk.PhotoImage(file="Louis XVI.png").subsample(SCALE_FACTOR, SCALE_FACTOR),
    tk.PhotoImage(file="Marie Antoinette.png").subsample(SCALE_FACTOR, SCALE_FACTOR),
    tk.PhotoImage(file="Mary I of England.png").subsample(SCALE_FACTOR, SCALE_FACTOR)
]

# ----------------------------
# 遊戲參數
# ----------------------------
heads = []
score = 0
level = 1
game_active = False
game_over = False
spawn_timer = 0

# 關卡計時
level_time = 60
rest_time = 5
in_rest = False
level_start_tick = None

# 技能冷卻（分開設定）
skill_cooldowns = {
    "1": 5,
    "2": 5,
    "3": 5,
    "4": 30
}
skill_last_used = {k: -9999 for k in skill_cooldowns}

# ----------------------------
# 歷史人物頭類別
# ----------------------------
class PersonHead:
    def __init__(self, color="red", size=50, dx=0, dy=-1, speed=5, sudden_speedup=False):
        self.size = size
        self.color = color
        self.speed = speed
        self.sliced = False
        self.dx = dx
        self.dy = dy
        self.sudden_speedup = sudden_speedup
        self.frames = 0

        # 隨機選一張圖片
        self.image = random.choice(images)

        # 初始位置（依方向調整）
        if dx == 0 and dy == -1:  # 從下往上
            self.x = random.randint(50, WIDTH - 50)
            self.y = HEIGHT + 50
        elif dx == 0 and dy == 1:  # 從上往下
            self.x = random.randint(50, WIDTH - 50)
            self.y = -50
        elif dx == -1 and dy == 0:  # 從右往左
            self.x = WIDTH + 50
            self.y = random.randint(50, HEIGHT - 50)
        elif dx == 1 and dy == 0:  # 從左往右
            self.x = -50
            self.y = random.randint(50, HEIGHT - 50)

        # 建立圖片物件
        self.id = canvas.create_image(self.x, self.y, image=self.image)

    def move(self):
        self.frames += 1
        if self.sudden_speedup and self.frames > 40:
            self.speed *= 1.5
            self.sudden_speedup = False

        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        canvas.coords(self.id, self.x, self.y)

        # 超出邊界 → 消失
        if self.x < -100 or self.x > WIDTH + 100 or self.y < -100 or self.y > HEIGHT + 100:
            canvas.delete(self.id)
            if self in heads:
                heads.remove(self)

    def check_click(self, click_x, click_y):
        if not self.sliced:
            img_width = self.image.width()
            img_height = self.image.height()
            if (self.x - img_width//2 <= click_x <= self.x + img_width//2 and
                self.y - img_height//2 <= click_y <= self.y + img_height//2):
                self.sliced = True
                canvas.delete(self.id)
                return True
        return False

# ----------------------------
# 分數 & 關卡 & 時間 & 技能顯示
# ----------------------------
score_text = canvas.create_text(10, 10, anchor="nw", fill="white", font=("Arial", 24), text=f"Score: {score}")
level_text = canvas.create_text(10, 40, anchor="nw", fill="yellow", font=("Arial", 20), text=f"Level: {level}")
time_text = canvas.create_text(WIDTH - 10, 10, anchor="ne", fill="cyan", font=("Arial", 20), text=f"Time: {level_time}")
skill_text = canvas.create_text(WIDTH - 10, 40, anchor="ne", fill="orange", font=("Arial", 20), text="Skill: Ready")

def update_score():
    canvas.itemconfig(score_text, text=f"Score: {score}")

def update_level():
    canvas.itemconfig(level_text, text=f"Level: {level}")

def update_time(t):
    canvas.itemconfig(time_text, text=f"Time: {t}")

def update_skill():
    now = time.time()
    texts = []
    for key, cd in skill_cooldowns.items():
        remain = int(cd - (now - skill_last_used[key]))
        if remain > 0:
            texts.append(f"{key}:{remain}s")
        else:
            texts.append(f"{key}:Ready")
    canvas.itemconfig(skill_text, text="Skill " + " | ".join(texts))

# ----------------------------
# 生成新頭（依照關卡）
# ----------------------------
def spawn_head():
    global level
    color = random.choice(["red", "blue", "green", "yellow", "purple"])
    dx, dy = 0, -1
    speed = random.randint(3, 5)
    sudden_speedup = False

    if 1 <= level <= 3:
        speed = random.randint(2, 4)
        dx, dy = 0, -1
    elif 4 <= level <= 6:
        speed = random.randint(4, 6)
        dx, dy = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
    elif 7 <= level <= 8:
        speed = random.choice([2, 7])
        dx, dy = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
    elif 9 <= level <= 10:
        speed = 2
        dx, dy = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
        sudden_speedup = True

    heads.append(PersonHead(color=color, dx=dx, dy=dy, speed=speed, sudden_speedup=sudden_speedup))

# ----------------------------
# 進入休息狀態
# ----------------------------
def start_rest():
    global in_rest, rest_time, heads
    in_rest = True
    rest_time = 5
    heads.clear()
    canvas.delete("all")
    show_rest_text()

def show_rest_text():
    global rest_time, in_rest
    canvas.delete("all")
    if rest_time > 0:
        canvas.create_text(WIDTH//2, HEIGHT//2, fill="white", font=("Arial", 36),
                           text=f"第 {level+1} 關即將開始\n倒數 {rest_time} 秒")
        rest_time -= 1
        win.after(1000, show_rest_text)
    else:
        start_next_level()

def start_next_level():
    global in_rest, level, level_time, level_start_tick
    in_rest = False
    level += 1
    if level > 10:
        end_game()
        return
    level_time = 40 if level <= 3 else 60
    canvas.delete("all")
    global score_text, level_text, time_text, skill_text
    score_text = canvas.create_text(10, 10, anchor="nw", fill="white", font=("Arial", 24), text=f"Score: {score}")
    level_text = canvas.create_text(10, 40, anchor="nw", fill="yellow", font=("Arial", 20), text=f"Level: {level}")
    time_text = canvas.create_text(WIDTH - 10, 10, anchor="ne", fill="cyan", font=("Arial", 20), text=f"Time: {level_time}")
    skill_text = canvas.create_text(WIDTH - 10, 40, anchor="ne", fill="orange", font=("Arial", 20), text="Skill: Ready")
    level_start_tick = time.time()

# ----------------------------
# 遊戲結束
# ----------------------------
def end_game():
    global game_active, game_over
    game_over = True
    canvas.create_text(WIDTH//2, HEIGHT//2, fill="red", font=("Arial", 36),
                       text="遊戲結束！按空白鍵重新開始")
    canvas.create_text(WIDTH//2, HEIGHT//2 + 50, fill="white", font=("Arial", 24),
                       text=f"最後得分: {score}")
    game_active = False

# ----------------------------
# 遊戲主迴圈
# ----------------------------
def game_loop():
    global spawn_timer, score, game_active, game_over, level, level_time, level_start_tick

    if game_active and not game_over and not in_rest:
        if level_start_tick is None:
            level_start_tick = time.time()

        elapsed = int(time.time() - level_start_tick)
        remain = max(0, level_time - elapsed)
        update_time(remain)

        if remain <= 0:
            start_rest()
        else:
            spawn_timer += 1
            if spawn_timer > 30 - min(level*2, 20):
                spawn_head()
                spawn_timer = 0

            for head in heads[:]:
                head.move()

        update_score()
        update_level()
        update_skill()

    win.after(30, game_loop)

# ----------------------------
# 滑鼠點擊事件
# ----------------------------
def mouse_click(event):
    global score
    if in_rest:
        return
    for head in heads[:]:
        if head.check_click(event.x, event.y):
            score += 1
            heads.remove(head)

canvas.bind("<Button-1>", mouse_click)

# ----------------------------
# 鍵盤事件（含技能）
# ----------------------------
def key_press(event):
    global game_active, game_over, heads, score, level, level_time, in_rest, level_start_tick
    if event.keysym == "space" and not game_active:
        game_active = True
        game_over = False
        in_rest = False
        heads.clear()
        canvas.delete("all")
        global score_text, level_text, time_text, skill_text
        score_text = canvas.create_text(10, 10, anchor="nw", fill="white", font=("Arial", 24), text=f"Score: {score}")
        level_text = canvas.create_text(10, 40, anchor="nw", fill="yellow", font=("Arial", 20), text=f"Level: {level}")
        time_text = canvas.create_text(WIDTH - 10, 10, anchor="ne", fill="cyan", font=("Arial", 20), text=f"Time: {level_time}")
        skill_text = canvas.create_text(WIDTH - 10, 40, anchor="ne", fill="orange", font=("Arial", 20), text="Skill: Ready")
        score = 0
        level = 1
        level_time = 40
        level_start_tick = time.time()
        for k in skill_last_used:
            skill_last_used[k] = -9999

    # 技能鍵 1-4
    if game_active and not in_rest and not game_over:
        now = time.time()
        if event.keysym in skill_cooldowns:
            cd = skill_cooldowns[event.keysym]
            if now - skill_last_used[event.keysym] >= cd:
                if event.keysym == "1":
                    clear_heads("red")
                elif event.keysym == "2":
                    clear_heads("green")
                elif event.keysym == "3":
                    clear_heads("purple")
                elif event.keysym == "4":
                    clear_heads(None)
                skill_last_used[event.keysym] = now

win.bind("<Key>", key_press)

# ----------------------------
# 技能：刪除特定顏色的球
# ----------------------------
def clear_heads(color=None):
        global heads, score
        for head in heads[:]:
         if color is None or head.color == color:
            canvas.delete(head.id)
            heads.remove(head)
            score += 1

# ----------------------------
# 開始遊戲迴圈
# ----------------------------
game_loop()
win.mainloop()