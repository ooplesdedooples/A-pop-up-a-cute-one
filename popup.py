import tkinter as tk
import math, random, subprocess, threading

WIDTH, HEIGHT = 480, 320
BG = "#ffe4f0"
HONEY_COLORS = ["#FFC107","#FF8F00","#FFD54F","#FFCA28","#FFB300"]
FLOWERS = [
    (30,30,"🌸"),(220,20,"🌺"),(430,30,"🌼"),
    (10,150,"🌻"),(450,150,"🌸"),
    (30,280,"🌺"),(220,295,"🌼"),(430,280,"🌻"),
]


class HoneyDrop:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        a = random.uniform(0, 2*math.pi)
        s = random.uniform(3, 8)
        self.vx = math.cos(a)*s
        self.vy = math.sin(a)*s - random.uniform(1, 3)
        self.gravity = 0.4
        sz = random.randint(6, 14)
        self.id = canvas.create_oval(x-sz//2, y-sz//2, x+sz//2, y+sz//2,
                                     fill=random.choice(HONEY_COLORS), outline="")
        self.x, self.y, self.life = float(x), float(y), 22

    def update(self):
        self.vy += self.gravity
        self.x += self.vx; self.y += self.vy; self.life -= 1
        self.canvas.move(self.id, self.vx, self.vy)
        if self.life <= 0:
            self.canvas.delete(self.id); return False
        return True


class Bee:
    def __init__(self, canvas, drops):
        self.canvas = canvas; self.drops = drops
        self.x = random.uniform(60, WIDTH-60)
        self.y = random.uniform(60, HEIGHT-60)
        self.angle = random.uniform(0, 2*math.pi)
        self.speed = random.uniform(1.5, 3.0); self.wobble = 0.0
        self.id = canvas.create_text(int(self.x), int(self.y),
                                     text="🐝", font=("Helvetica", 20))
        canvas.tag_bind(self.id, "<Button-1>", self._boop)

    def _boop(self, _):
        threading.Thread(target=lambda: subprocess.run(
            ["afplay", "/System/Library/Sounds/Bottle.aiff"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
            daemon=True).start()
        for _ in range(12):
            self.drops.append(HoneyDrop(self.canvas, int(self.x), int(self.y)))

    def move(self):
        self.wobble += 0.18
        self.angle += random.uniform(-0.25, 0.25)
        dx = math.cos(self.angle)*self.speed
        dy = math.sin(self.angle)*self.speed + math.sin(self.wobble)*0.8
        self.x = max(40.0, min(WIDTH-40.0, self.x+dx))
        self.y = max(40.0, min(HEIGHT-40.0, self.y+dy))
        if self.x<=40 or self.x>=WIDTH-40: self.angle = math.pi - self.angle
        if self.y<=40 or self.y>=HEIGHT-40: self.angle = -self.angle
        self.canvas.coords(self.id, int(self.x), int(self.y))


def build(root, question, buttons):
    for w in root.winfo_children(): w.destroy()
    canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                       bg=BG, highlightthickness=0)
    canvas.pack()

    for fx, fy, fl in FLOWERS:
        canvas.create_text(fx, fy, text=fl, font=("Helvetica", 22))

    canvas.create_text(WIDTH//2, 80, text=question,
                       font=("Helvetica", 16, "bold"), fill="#880e4f",
                       width=360, justify="center")

    drops = []
    if buttons:
        frm = tk.Frame(root, bg=BG)
        canvas.create_window(WIDTH//2, 200, window=frm)
        bs = dict(font=("Helvetica", 13, "bold"), relief="flat",
                  cursor="hand2", padx=16, pady=10, bd=0, fg="black")
        for i, (label, color, hover, cmd) in enumerate(buttons):
            tk.Button(frm, text=label, bg=color, activebackground=hover,
                      command=cmd, **bs).grid(row=0, column=i, padx=12)

    bees = [Bee(canvas, drops) for _ in range(3)]

    def loop():
        for b in bees: b.move()
        drops[:] = [d for d in drops if d.update()]
        root.after(50, loop)
    loop()


def main():
    root = tk.Tk()
    root.title("💌")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.resizable(False, False)

    def yes(): build(root, "yay!! can't wait 😍🎉", [])
    def later(): build(root, "ok fine... but soon!! 🥺", [])

    build(root, "Do you wanna sleep 😉 with me tmr?", [
        ("yes!! 💖",              "#c2185b", "#880e4f", yes),
        ("yes at a later date 🗓️", "#7b1fa2", "#4a148c", later),
    ])
    root.mainloop()


if __name__ == "__main__":
    main()
