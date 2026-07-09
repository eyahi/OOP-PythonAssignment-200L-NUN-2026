import tkinter as tk
import math
import random
import time

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
WIDTH, HEIGHT = 1530, 835
FPS           = 60
SHIP_SPEED    = 4
BULLET_SPEED  = 10
ASTEROID_MIN  = 18
ASTEROID_MAX  = 42
POWERUP_CHANCE = 0.003   # per-frame spawn probability

COLORS = {
    "bg":        "#05080f",
    "stars":     "#ffffff",
    "ship":      "#00e5ff",
    "engine":    "#ff6600",
    "bullet":    "#ffff00",
    "asteroid":  "#a0522d",
    "ast_hi":    "#cd853f",
    "lives":     "#ff4444",
    "score":     "#00e5ff",
    "hud_bg":    "#0d1117",
    "pw_health": "#00ff88",
    "pw_speed":  "#ff9900",
    "pw_multi":  "#cc44ff",
    "text_dim":  "#556677",
    
}

POWERUP_TYPES = {
    "health": {"color": COLORS["pw_health"], "label": "+LIFE",   "duration": 0},
    "speed":  {"color": COLORS["pw_speed"],  "label": "SPEED",   "duration": 8},
    "multi":  {"color": COLORS["pw_multi"],  "label": "x3 SHOT", "duration": 8},
}


# ─────────────────────────────────────────────
#  HELPER MATH
# ─────────────────────────────────────────────
def rotate_point(x, y, angle_deg):
    r = math.radians(angle_deg)
    return x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)

def distance(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)

def wrap(val, lo, hi):
    if val < lo: return hi
    if val > hi: return lo
    return val


# ─────────────────────────────────────────────
#  STAR FIELD (decorative background)
# ─────────────────────────────────────────────
class StarField:
    def __init__(self, canvas, n=180):
        self.canvas = canvas
        self.stars  = []
        for _ in range(n):
            x    = random.randint(0, WIDTH)
            y    = random.randint(0, HEIGHT)
            size = random.choice([1, 1, 1, 2])
            alpha_tag = random.choice(["#ffffff", "#aaccff", "#ffddaa", "#99aacc"])
            tag  = canvas.create_oval(x, y, x+size, y+size,
                                      fill=alpha_tag, outline="", tags="star")
            self.stars.append((tag, random.uniform(0.2, 1.0)))

    def twinkle(self):
        for tag, prob in self.stars:
            if random.random() < prob * 0.02:
                col = random.choice(["#ffffff", "#aaccff", "#334455"])
                self.canvas.itemconfig(tag, fill=col)


# ─────────────────────────────────────────────
#  SHIP
# ─────────────────────────────────────────────
class Ship:
    def __init__(self, canvas):
        self.canvas  = canvas
        self.x       = WIDTH  // 2
        self.y       = HEIGHT // 2
        self.angle   = 0        # degrees, 0 = up
        self.vx      = 0.0
        self.vy      = 0.0
        self.lives   = 3
        self.speed_boost  = False
        self.speed_timer  = 0
        self.multi_shot   = False
        self.multi_timer  = 0
        self.invincible   = False
        self.inv_timer    = 0
        self.blink_state  = True
        self.body_tag     = None
        self.flame_tag    = None
        self.thrust_on    = False
        self._draw()

    def _ship_points(self):
        pts = [
            ( 0, -20),   # nose
            (-11,  14),  # left wing
            (  0,   8),  # center rear notch
            ( 11,  14),  # right wing
        ]
        rotated = [rotate_point(px, py, self.angle) for px, py in pts]
        flat    = []
        for rx, ry in rotated:
            flat += [self.x + rx, self.y + ry]
        return flat

    def _flame_points(self):
        size = 10 + random.randint(0, 6)
        pts  = [(-5, 10), (0, 10 + size), (5, 10)]
        rotated = [rotate_point(px, py, self.angle) for px, py in pts]
        flat = []
        for rx, ry in rotated:
            flat += [self.x + rx, self.y + ry]
        return flat

    def _draw(self):
        if self.body_tag:  self.canvas.delete(self.body_tag)
        if self.flame_tag: self.canvas.delete(self.flame_tag)

        if self.invincible and not self.blink_state:
            return

        if self.thrust_on:
            self.flame_tag = self.canvas.create_polygon(
                self._flame_points(),
                fill=COLORS["engine"], outline="", tags="ship_flame")

        self.body_tag = self.canvas.create_polygon(
            self._ship_points(),
            fill=COLORS["bg"], outline=COLORS["ship"],
            width=2, tags="ship_body")

    def thrust(self):
        self.thrust_on = True
        spd = SHIP_SPEED * (1.7 if self.speed_boost else 1.0)
        ax  = math.sin(math.radians(self.angle))
        ay  = -math.cos(math.radians(self.angle))
        self.vx += ax * spd * 0.18
        self.vy += ay * spd * 0.18
        max_spd = spd
        sp = math.hypot(self.vx, self.vy)
        if sp > max_spd:
            self.vx = self.vx / sp * max_spd
            self.vy = self.vy / sp * max_spd

    def stop_thrust(self):
        self.thrust_on = False

    def rotate_left(self):
        self.angle -= 5

    def rotate_right(self):
        self.angle += 5

    def update(self):
        self.x = wrap(self.x + self.vx, 0, WIDTH)
        self.y = wrap(self.y + self.vy, 0, HEIGHT)
        self.vx *= 0.97
        self.vy *= 0.97

        if self.speed_boost:
            self.speed_timer -= 1
            if self.speed_timer <= 0:
                self.speed_boost = False

        if self.multi_shot:
            self.multi_timer -= 1
            if self.multi_timer <= 0:
                self.multi_shot = False

        if self.invincible:
            self.inv_timer  -= 1
            self.blink_state = (self.inv_timer // 5) % 2 == 0
            if self.inv_timer <= 0:
                self.invincible  = False
                self.blink_state = True

        self._draw()

    def fire(self):
        bullets = []
        if self.multi_shot:
            for offset in [-18, 0, 18]:
                ang = self.angle + offset
                bx  = self.x + math.sin(math.radians(ang)) * 22
                by  = self.y - math.cos(math.radians(ang)) * 22
                bullets.append(Bullet(self.canvas, bx, by, ang))
        else:
            bx = self.x + math.sin(math.radians(self.angle)) * 22
            by = self.y - math.cos(math.radians(self.angle)) * 22
            bullets.append(Bullet(self.canvas, bx, by, self.angle))
        return bullets

    def hit(self):
        if self.invincible:
            return False
        self.lives     -= 1
        self.invincible  = True
        self.inv_timer   = FPS * 3   # 3 seconds invincible
        return True

    def heal(self):
        if self.lives < 5:
            self.lives += 1

    def destroy(self):
        if self.body_tag:  self.canvas.delete(self.body_tag)
        if self.flame_tag: self.canvas.delete(self.flame_tag)


# ─────────────────────────────────────────────
#  BULLET
# ─────────────────────────────────────────────
class Bullet:
    def __init__(self, canvas, x, y, angle):
        self.canvas = canvas
        self.x      = x
        self.y      = y
        self.vx     = math.sin(math.radians(angle)) * BULLET_SPEED
        self.vy     = -math.cos(math.radians(angle)) * BULLET_SPEED
        self.alive  = True
        self.age    = 0
        self.tag    = canvas.create_oval(
            x-3, y-3, x+3, y+3,
            fill=COLORS["bullet"], outline="", tags="bullet")

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.age += 1
        if (self.x < 0 or self.x > WIDTH or
                self.y < 0 or self.y > HEIGHT or self.age > 60):
            self.alive = False
        if self.alive:
            self.canvas.coords(self.tag,
                self.x-3, self.y-3, self.x+3, self.y+3)

    def destroy(self):
        self.canvas.delete(self.tag)


# ─────────────────────────────────────────────
#  ASTEROID
# ─────────────────────────────────────────────
class Asteroid:
    def __init__(self, canvas, x=None, y=None, radius=None, gen=0):
        self.canvas = canvas
        self.gen    = gen
        self.radius = radius if radius else random.randint(ASTEROID_MIN, ASTEROID_MAX)
        self.alive  = True

        if x is None:
            edge = random.randint(0, 3)
            if edge == 0: self.x, self.y = random.randint(0, WIDTH), -self.radius
            elif edge == 1: self.x, self.y = WIDTH + self.radius, random.randint(0, HEIGHT)
            elif edge == 2: self.x, self.y = random.randint(0, WIDTH), HEIGHT + self.radius
            else:           self.x, self.y = -self.radius, random.randint(0, HEIGHT)
        else:
            self.x, self.y = x, y

        angle     = random.uniform(0, 360)
        speed     = random.uniform(0.8, 2.5) * (1 + gen * 0.3)
        self.vx   = math.sin(math.radians(angle)) * speed
        self.vy   = -math.cos(math.radians(angle)) * speed
        self.rot  = 0
        self.drot = random.uniform(-2, 2)

        # Build irregular polygon shape
        n      = random.randint(8, 13)
        self.shape = []
        for i in range(n):
            a = (360 / n) * i + random.uniform(-15, 15)
            r = self.radius * random.uniform(0.7, 1.0)
            self.shape.append((r, a))
        self.tag = None
        self._draw()

    def _pts(self):
        flat = []
        for r, base_a in self.shape:
            a = base_a + self.rot
            flat += [self.x + r * math.sin(math.radians(a)),
                     self.y - r * math.cos(math.radians(a))]
        return flat

    def _draw(self):
        if self.tag: self.canvas.delete(self.tag)
        self.tag = self.canvas.create_polygon(
            self._pts(),
            fill=COLORS["asteroid"], outline=COLORS["ast_hi"],
            width=1, tags="asteroid")

    def update(self):
        self.x   = wrap(self.x + self.vx, -self.radius, WIDTH  + self.radius)
        self.y   = wrap(self.y + self.vy, -self.radius, HEIGHT + self.radius)
        self.rot += self.drot
        self._draw()

    def split(self):
        children = []
        if self.radius > 18:
            nr = int(self.radius * 0.52)
            for _ in range(2):
                children.append(Asteroid(self.canvas,
                    x=self.x + random.uniform(-12, 12),
                    y=self.y + random.uniform(-12, 12),
                    radius=nr, gen=self.gen + 1))
        return children

    def destroy(self):
        self.canvas.delete(self.tag)


# ─────────────────────────────────────────────
#  POWER-UP
# ─────────────────────────────────────────────
class PowerUp:
    def __init__(self, canvas, x, y, kind):
        self.canvas  = canvas
        self.x, self.y = x, y
        self.kind    = kind
        self.alive   = True
        self.age     = 0
        self.cfg     = POWERUP_TYPES[kind]
        self.pulse   = 0
        self.tag_bg  = None
        self.tag_txt = None
        self._draw()

    def _draw(self):
        if self.tag_bg:  self.canvas.delete(self.tag_bg)
        if self.tag_txt: self.canvas.delete(self.tag_txt)
        r = 14 + math.sin(self.pulse) * 3
        self.tag_bg = self.canvas.create_oval(
            self.x-r, self.y-r, self.x+r, self.y+r,
            fill=self.cfg["color"], outline="#ffffff", width=2, tags="powerup")
        self.tag_txt = self.canvas.create_text(
            self.x, self.y, text=self.cfg["label"],
            font=("Courier", 7, "bold"), fill="#000000", tags="powerup")

    def update(self):
        self.age   += 1
        self.pulse += 0.15
        if self.age > FPS * 7:   # disappear after 7 s
            self.alive = False
        self._draw()

    def destroy(self):
        if self.tag_bg:  self.canvas.delete(self.tag_bg)
        if self.tag_txt: self.canvas.delete(self.tag_txt)


# ─────────────────────────────────────────────
#  PARTICLE EXPLOSION
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, canvas, x, y, color):
        self.canvas = canvas
        angle       = random.uniform(0, 360)
        speed       = random.uniform(1.5, 5)
        self.vx     = math.sin(math.radians(angle)) * speed
        self.vy     = -math.cos(math.radians(angle)) * speed
        self.x, self.y = x, y
        self.life   = random.randint(15, 35)
        self.tag    = canvas.create_oval(
            x-2, y-2, x+2, y+2, fill=color, outline="", tags="particle")

    def update(self):
        self.life -= 1
        self.x    += self.vx
        self.y    += self.vy
        self.vx   *= 0.93
        self.vy   *= 0.93
        if self.life > 0:
            self.canvas.coords(self.tag,
                self.x-1.5, self.y-1.5, self.x+1.5, self.y+1.5)
        return self.life > 0

    def destroy(self):
        self.canvas.delete(self.tag)


# ─────────────────────────────────────────────
#  MAIN GAME
# ─────────────────────────────────────────────
class AsteroidBlaster:
    def __init__(self, root):
        self.root = root
        root.title("Jayy's ASTEROID BLASTER")
        root.configure(bg=COLORS["hud_bg"])
        root.resizable(False, False)

        # ── Top HUD bar ──────────────────────────────
        self.hud = tk.Frame(root, bg=COLORS["hud_bg"], height=50)
        self.hud.pack(fill="x", side="top")

        lbl_style = dict(bg=COLORS["hud_bg"], fg=COLORS["text_dim"],
                         font=("Courier", 10))
        val_style  = dict(bg=COLORS["hud_bg"], font=("Courier", 16, "bold"))

        tk.Label(self.hud, text="SCORE", **lbl_style).grid(row=0, column=0, padx=(20,2), pady=(4,0))
        self.score_lbl = tk.Label(self.hud, text="0",
                                  fg=COLORS["score"], **val_style)
        self.score_lbl.grid(row=1, column=0, padx=(20,2))

        tk.Label(self.hud, text="LIVES", **lbl_style).grid(row=0, column=1, padx=30, pady=(4,0))
        self.lives_lbl = tk.Label(self.hud, text="[*] [*] [*]",
                                  fg=COLORS["lives"], **val_style)
        self.lives_lbl.grid(row=1, column=1, padx=30)

        tk.Label(self.hud, text="LEVEL", **lbl_style).grid(row=0, column=2, padx=2, pady=(4,0))
        self.level_lbl = tk.Label(self.hud, text="1",
                                  fg="#aaffaa", **val_style)
        self.level_lbl.grid(row=1, column=2, padx=2)

        self.power_lbl = tk.Label(self.hud, text="",
                                  fg=COLORS["pw_multi"],
                                  bg=COLORS["hud_bg"],
                                  font=("Courier", 12, "bold"))
        self.power_lbl.grid(row=0, column=3, rowspan=2, padx=40)

        # ── Button bar ───────────────────────────────
        self.btn_bar = tk.Frame(root, bg=COLORS["hud_bg"])
        self.btn_bar.pack(fill="x", side="bottom")

        btn_cfg = dict(
            bg="#1a2233", fg="#00e5ff",
            activebackground="#00e5ff", activeforeground="#000000",
            font=("Courier", 11, "bold"),
            relief="flat", bd=0,
            padx=22, pady=8,
            cursor="hand2"
        )

        self.start_btn  = tk.Button(self.btn_bar, text="[ START ]",
                                    command=self.start_game, **btn_cfg)
        self.start_btn.pack(side="left", padx=8, pady=6)

        self.pause_btn  = tk.Button(self.btn_bar, text="[ PAUSE ]",
                                    command=self.toggle_pause, **btn_cfg,
                                    state="disabled")
        self.pause_btn.pack(side="left", padx=4, pady=6)

        self.restart_btn = tk.Button(self.btn_bar, text="[ RESTART ]",
                                     command=self.start_game, **btn_cfg)
        self.restart_btn.pack(side="left", padx=4, pady=6)

        tk.Label(self.btn_bar,
                 text="WASD / ARROWS  |  SPACE: fire",
                 bg=COLORS["hud_bg"], fg=COLORS["text_dim"],
                 font=("Courier", 9)).pack(side="right", padx=18)

        # ── Canvas ───────────────────────────────────
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg=COLORS["bg"], highlightthickness=0)
        self.canvas.pack()

        # ── Stars ────────────────────────────────────
        self.starfield = StarField(self.canvas)

        # ── State ────────────────────────────────────
        self.running    = False
        self.paused     = False
        self.score      = 0
        self.level      = 1
        self.ship       = None
        self.bullets    = []
        self.asteroids  = []
        self.powerups   = []
        self.particles  = []
        self.keys       = set()
        self.last_shot  = 0
        self.overlay_id = None
        self.frame_id   = None

        self._bind_keys()
        self._show_title()

    # ─── Key Bindings ───────────────────────────────
    def _bind_keys(self):
        self.root.bind("<KeyPress>",   self._key_down)
        self.root.bind("<KeyRelease>", self._key_up)

    def _key_down(self, e):
        self.keys.add(e.keysym.lower())
        if e.keysym == "space" and self.running and not self.paused:
            self._try_fire()

    def _key_up(self, e):
        self.keys.discard(e.keysym.lower())

    def _try_fire(self):
        now = time.time()
        if now - self.last_shot > 0.18:
            self.last_shot = now
            if self.ship:
                self.bullets.extend(self.ship.fire())

    # ─── Overlays ───────────────────────────────────
    def _clear_overlay(self):
        if self.overlay_id:
            for oid in self.overlay_id:
                self.canvas.delete(oid)
            self.overlay_id = None

    def _show_title(self):
        ids = []
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 - 60,
            text="ASTEROID BLASTER",
            font=("Courier", 42, "bold"), fill=COLORS["ship"]))
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 + 10,
            text="Survive the asteroid field",
            font=("Courier", 16), fill=COLORS["text_dim"]))
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 + 55,
            text="Press [ START ] or ENTER to begin",
            font=("Courier", 13), fill="#aaaaaa"))
        self.overlay_id = ids
        self.root.bind("<Return>", lambda e: self.start_game())

    def _show_game_over(self):
        ids = []
        ids.append(self.canvas.create_rectangle(
            WIDTH//2-240, HEIGHT//2-80, WIDTH//2+240, HEIGHT//2+90,
            fill="#0a0f1a", outline=COLORS["lives"], width=2))
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 - 40,
            text="GAME  OVER",
            font=("Courier", 36, "bold"), fill=COLORS["lives"]))
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 + 15,
            text=f"FINAL SCORE:  {self.score}",
            font=("Courier", 18), fill=COLORS["score"]))
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2 + 55,
            text="Press [ RESTART ] or ENTER",
            font=("Courier", 12), fill="#aaaaaa"))
        self.overlay_id = ids
        self.root.bind("<Return>", lambda e: self.start_game())

    def _show_level_up(self, lvl):
        ids = []
        ids.append(self.canvas.create_text(
            WIDTH//2, HEIGHT//2,
            text=f"LEVEL  {lvl}",
            font=("Courier", 44, "bold"), fill="#aaffaa",
            tags="lvlup"))
        self.overlay_id = ids
        self.root.after(1200, self._clear_overlay)

    # ─── Game Control ───────────────────────────────
    def start_game(self):
        self._clear_overlay()
        self._clean_all()

        self.score   = 0
        self.level   = 1
        self.running = True
        self.paused  = False
        self.bullets   = []
        self.asteroids = []
        self.powerups  = []
        self.particles = []
        self.last_shot = 0

        self.pause_btn.config(state="normal")
        self.start_btn.config(state="disabled")
        self._update_hud()

        self.ship = Ship(self.canvas)
        self._spawn_asteroids(4)
        self._loop()

    def _clean_all(self):
        if self.frame_id:
            self.root.after_cancel(self.frame_id)
            self.frame_id = None
        for b in getattr(self, "bullets",   []): b.destroy()
        for a in getattr(self, "asteroids", []): a.destroy()
        for p in getattr(self, "powerups",  []): p.destroy()
        for pt in getattr(self, "particles", []): pt.destroy()
        if getattr(self, "ship", None):
            self.ship.destroy()
            self.ship = None

    def toggle_pause(self):
        if not self.running: return
        self.paused = not self.paused
        self.pause_btn.config(text="[ RESUME ]" if self.paused else "[ PAUSE ]")
        if not self.paused:
            self._loop()

    def _spawn_asteroids(self, n):
        for _ in range(n):
            self.asteroids.append(Asteroid(self.canvas))

    def _update_hud(self):
        self.score_lbl.config(text=str(self.score))
        lives = self.ship.lives if self.ship else 0
        self.lives_lbl.config(text="  ".join(["[*]"] * max(lives, 0)))
        self.level_lbl.config(text=str(self.level))

        powers = []
        if self.ship:
            if self.ship.speed_boost:
                powers.append(f"SPEED {self.ship.speed_timer//FPS+1}s")
            if self.ship.multi_shot:
                powers.append(f"x3 SHOT {self.ship.multi_timer//FPS+1}s")
        self.power_lbl.config(text="  ".join(powers))

    # ─── Main Loop ──────────────────────────────────
    def _loop(self):
        if not self.running or self.paused:
            return
        self._update()
        self._update_hud()
        delay = max(1, 1000 // FPS)
        self.frame_id = self.root.after(delay, self._loop)

    def _update(self):
        self.starfield.twinkle()

        # Input
        if "w" in self.keys or "up" in self.keys:
            self.ship.thrust()
        else:
            self.ship.stop_thrust()
        if "a" in self.keys or "left" in self.keys:
            self.ship.rotate_left()
        if "d" in self.keys or "right" in self.keys:
            self.ship.rotate_right()
       
             

        self.ship.update()

        # Bullets
        for b in self.bullets[:]:
            b.update()
            if not b.alive:
                b.destroy()
                self.bullets.remove(b)

        # Asteroids
        for a in self.asteroids[:]:
            a.update()

        # Powerup spawn
        if random.random() < POWERUP_CHANCE:
            kind = random.choice(list(POWERUP_TYPES.keys()))
            px   = random.randint(60, WIDTH-60)
            py   = random.randint(60, HEIGHT-60)
            self.powerups.append(PowerUp(self.canvas, px, py, kind))

        for pw in self.powerups[:]:
            pw.update()
            if not pw.alive:
                pw.destroy()
                self.powerups.remove(pw)

        # Particles
        for pt in self.particles[:]:
            if not pt.update():
                pt.destroy()
                self.particles.remove(pt)

        self._check_collisions()
        self._check_level()

    # ─── Collisions ─────────────────────────────────
    def _check_collisions(self):
        # Bullet <-> Asteroid
        for b in self.bullets[:]:
            for a in self.asteroids[:]:
                if distance(b.x, b.y, a.x, a.y) < a.radius:
                    self._explode(a.x, a.y, COLORS["ast_hi"])
                    children = a.split()
                    a.destroy()
                    self.asteroids.remove(a)
                    self.asteroids.extend(children)
                    b.alive = False
                    self.score += 10 * (self.level + a.gen)
                    break

        # Ship <-> Asteroid
        for a in self.asteroids[:]:
            if distance(self.ship.x, self.ship.y, a.x, a.y) < a.radius + 10:
                if self.ship.hit():
                    self._explode(self.ship.x, self.ship.y, COLORS["ship"])
                    if self.ship.lives <= 0:
                        self._game_over()
                        return

        # Ship <-> Power-up
        for pw in self.powerups[:]:
            if distance(self.ship.x, self.ship.y, pw.x, pw.y) < 22:
                self._apply_powerup(pw.kind)
                pw.destroy()
                self.powerups.remove(pw)

    def _explode(self, x, y, color, n=18):
        for _ in range(n):
            self.particles.append(Particle(self.canvas, x, y, color))

    def _apply_powerup(self, kind):
        cfg = POWERUP_TYPES[kind]
        if kind == "health":
            self.ship.heal()
        elif kind == "speed":
            self.ship.speed_boost = True
            self.ship.speed_timer = FPS * cfg["duration"]
        elif kind == "multi":
            self.ship.multi_shot  = True
            self.ship.multi_timer = FPS * cfg["duration"]
        # flash label
        self.power_lbl.config(
            text=f"  {cfg['label']} ACTIVATED!  ",
            fg=cfg["color"])

    # ─── Level Progression ──────────────────────────
    def _check_level(self):
        if len(self.asteroids) == 0:
            self.level += 1
            self._show_level_up(self.level)
            self._spawn_asteroids(3 + self.level)

    # ─── Game Over ──────────────────────────────────
    def _game_over(self):
        self.running = False
        self.pause_btn.config(state="disabled", text="[ PAUSE ]")
        self.start_btn.config(state="normal")
        self._explode(self.ship.x, self.ship.y, COLORS["lives"], 40)
        self.ship.destroy()
        self.ship = None
        self.root.after(600, self._show_game_over)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = AsteroidBlaster(root)
    root.mainloop()
