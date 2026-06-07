import pygame
import sys
import random
import json
import os
import math

# --- KONSTANTA GAME ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 650
UI_HEIGHT = 100
PLAY_HEIGHT = SCREEN_HEIGHT - UI_HEIGHT

CELL_SIZE = 25
GRID_WIDTH = SCREEN_WIDTH // CELL_SIZE
GRID_HEIGHT = PLAY_HEIGHT // CELL_SIZE

# --- WARNA (PALET NEON PREMIUM) ---
COLOR_BG_DARK = (15, 23, 42)      # Deep Slate (Latar belakang utama)
COLOR_GRID = (30, 41, 59)         # Lighter Slate (Garis grid halus)
COLOR_PANEL = (30, 41, 59, 200)   # Translucent Slate untuk panel UI
COLOR_TEXT_MUTED = (148, 163, 184) # Muted gray untuk subteks
COLOR_TEXT_LIGHT = (241, 245, 249) # Near white untuk teks utama

# Aksen Neon
COLOR_SNAKE_HEAD = (16, 185, 129)  # Mint Green Neon
COLOR_SNAKE_TAIL = (4, 120, 87)    # Deep Emerald
COLOR_FOOD_REGULAR = (236, 72, 153) # Pink/Magenta Neon
COLOR_FOOD_GOLD = (245, 158, 11)   # Gold Neon (Spesial)
COLOR_PARTICLE_GREEN = (52, 211, 153)
COLOR_PARTICLE_PINK = (244, 114, 182)
COLOR_PARTICLE_GOLD = (251, 191, 36)

# UI State & Difficulty
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAMEOVER = "gameover"

DIFFICULTY_EASY = {"name": "EASY", "speed": 8, "multiplier": 1, "color": (52, 211, 153)}
DIFFICULTY_MEDIUM = {"name": "NORMAL", "speed": 12, "multiplier": 2, "color": (56, 189, 248)}
DIFFICULTY_HARD = {"name": "HARD", "speed": 18, "multiplier": 4, "color": (244, 63, 94)}

# File Penyimpanan High Score
HIGH_SCORE_FILE = "highscores.json"

class Particle:
    """Sistem Partikel untuk efek visual yang memukau."""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        # Kecepatan acak menyebar ke segala arah
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
        self.size = random.uniform(4, 8)
        self.alpha = 255
        self.decay = random.uniform(8, 15)  # Seberapa cepat partikel memudar

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Gesekan udara ringan
        self.vx *= 0.95
        self.vy *= 0.95
        
        self.alpha = max(0, self.alpha - self.decay)
        self.size = max(0.5, self.size - 0.15)

    def draw(self, surface):
        if self.alpha <= 0 or self.size <= 0:
            return
        # Membuat surface transparan untuk partikel
        p_surf = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
        # Menggambar lingkaran dengan alpha gradasi
        color_with_alpha = (*self.color, int(self.alpha))
        pygame.draw.circle(p_surf, color_with_alpha, (int(self.size), int(self.size)), int(self.size))
        surface.blit(p_surf, (int(self.x - self.size), int(self.y - self.size)))

class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Premium Neon Snake")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        
        # Menggunakan buffer surface untuk efek guncangan layar (Screen Shake)
        self.game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Load Fonts dengan fallback yang elegan
        self.fonts = {}
        self.load_fonts()
        
        # Inisialisasi State Game
        self.state = STATE_MENU
        self.difficulties = [DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD]
        self.selected_diff_idx = 1  # Default: NORMAL
        
        # Memuat Skor Tertinggi
        self.high_scores = self.load_high_scores()
        
        # Inisialisasi Variabel Game
        self.reset_game()
        
        # Efek Visual
        self.particles = []
        self.shake_duration = 0
        self.shake_intensity = 0
        
        # Floating Particles di Background Menu
        self.bg_particles = []
        self.init_bg_particles()

    def load_fonts(self):
        """Memuat font sistem Windows/Mac/Linux dengan aman."""
        font_names = ["segoe ui", "arial", "helvetica", "sans-serif"]
        self.fonts["title"] = pygame.font.SysFont(font_names, 48, bold=True)
        self.fonts["header"] = pygame.font.SysFont(font_names, 32, bold=True)
        self.fonts["sub"] = pygame.font.SysFont(font_names, 22, bold=True)
        self.fonts["body"] = pygame.font.SysFont(font_names, 18, bold=False)
        self.fonts["score"] = pygame.font.SysFont(font_names, 26, bold=True)

    def init_bg_particles(self):
        """Membuat partikel mengambang statis/dinamis di latar belakang menu."""
        self.bg_particles = []
        for _ in range(30):
            self.bg_particles.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT),
                "speed": random.uniform(0.2, 0.8),
                "size": random.uniform(1, 4),
                "alpha": random.randint(50, 150)
            })

    def update_bg_particles(self):
        """Menggerakkan partikel latar belakang dengan perlahan."""
        for p in self.bg_particles:
            p["y"] -= p["speed"]
            if p["y"] < -10:
                p["y"] = SCREEN_HEIGHT + 10
                p["x"] = random.randint(0, SCREEN_WIDTH)

    def draw_bg_particles(self, surface):
        """Menggambar partikel latar belakang untuk visual kedalaman (depth)."""
        for p in self.bg_particles:
            p_surf = pygame.Surface((int(p["size"] * 2), int(p["size"] * 2)), pygame.SRCALPHA)
            color = (148, 163, 184, p["alpha"])  # Slate gray transparan
            pygame.draw.circle(p_surf, color, (int(p["size"]), int(p["size"])), int(p["size"]))
            surface.blit(p_surf, (int(p["x"]), int(p["y"])))

    def load_high_scores(self):
        """Memuat skor tertinggi dari file eksternal JSON."""
        if os.path.exists(HIGH_SCORE_FILE):
            try:
                with open(HIGH_SCORE_FILE, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        # Default jika file tidak ada atau rusak
        return {"EASY": 0, "NORMAL": 0, "HARD": 0}

    def save_high_scores(self):
        """Menyimpan skor tertinggi ke file JSON."""
        try:
            with open(HIGH_SCORE_FILE, "w") as f:
                json.dump(self.high_scores, f)
        except Exception:
            pass

    def trigger_shake(self, duration, intensity):
        """Memicu efek guncangan layar."""
        self.shake_duration = duration
        self.shake_intensity = intensity

    def reset_game(self):
        """Mengatur ulang seluruh variabel gameplay ke kondisi awal."""
        # Menentukan tingkat kesulitan aktif
        self.current_diff = self.difficulties[self.selected_diff_idx]
        self.speed = self.current_diff["speed"]
        
        # Posisi awal ular (di tengah area permainan grid)
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        
        # Ular diwakili oleh list koordinat grid (x, y)
        self.snake = [
            [start_x, start_y],
            [start_x - 1, start_y],
            [start_x - 2, start_y]
        ]
        
        # Arah awal ular
        self.direction = "RIGHT"
        
        # Input Queue untuk anti-bug kontrol beruntun
        self.input_queue = []
        
        # Inisialisasi Makanan
        self.food_pos = None
        self.is_gold_food = False
        self.gold_food_timer = 0
        self.gold_food_duration = 150 # 150 frame tick (~15 detik pada 10 TPS)
        self.spawn_food()
        
        # Data Skor
        self.score = 0
        self.score_multiplier = self.current_diff["multiplier"]
        self.new_high_score = False
        
        # Pewaktuan game grid tick
        self.last_tick_time = pygame.time.get_ticks()
        self.game_over_timer = 0
        
        # AI Mode (Auto Pilot)
        self.ai_mode = False

    def spawn_food(self):
        """Membuat makanan baru di lokasi acak yang aman (tidak menindih ular)."""
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            
            # Cek agar makanan tidak muncul di tubuh ular
            if [x, y] not in self.snake:
                self.food_pos = [x, y]
                break
        
        # Peluang kemunculan Golden Food (makanan emas spesial) 15%
        if random.random() < 0.15:
            self.is_gold_food = True
            self.gold_food_timer = self.gold_food_duration
        else:
            self.is_gold_food = False
            self.gold_food_timer = 0

    def create_particles(self, x_grid, y_grid, is_gold, count=15):
        """Membuat partikel ledakan saat makanan dimakan atau game over."""
        pixel_x = x_grid * CELL_SIZE + CELL_SIZE // 2
        pixel_y = y_grid * CELL_SIZE + UI_HEIGHT + CELL_SIZE // 2
        
        color = COLOR_PARTICLE_GOLD if is_gold else COLOR_PARTICLE_PINK
        for _ in range(count):
            self.particles.append(Particle(pixel_x, pixel_y, color))

    def handle_events(self):
        """Menangani seluruh event keyboard dan mouse."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_high_scores()
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.KEYDOWN:
                if self.state == STATE_MENU:
                    if event.key == pygame.K_UP:
                        self.selected_diff_idx = (self.selected_diff_idx - 1) % len(self.difficulties)
                    elif event.key == pygame.K_DOWN:
                        self.selected_diff_idx = (self.selected_diff_idx + 1) % len(self.difficulties)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self.reset_game()
                        self.state = STATE_PLAYING
                        
                elif self.state == STATE_PLAYING:
                    # Menambahkan input arah ke Queue dengan perlindungan anti-bug arah berlawanan
                    if event.key == pygame.K_UP:
                        self.ai_mode = False
                        self.queue_direction("UP")
                    elif event.key == pygame.K_DOWN:
                        self.ai_mode = False
                        self.queue_direction("DOWN")
                    elif event.key == pygame.K_LEFT:
                        self.ai_mode = False
                        self.queue_direction("LEFT")
                    elif event.key == pygame.K_RIGHT:
                        self.ai_mode = False
                        self.queue_direction("RIGHT")
                    elif event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                    elif event.key == pygame.K_a:
                        self.ai_mode = not self.ai_mode
                        self.input_queue = [] # Kosongkan antrean input saat mengaktifkan AI
                        
                elif self.state == STATE_PAUSED:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_p or event.key == pygame.K_SPACE:
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_m:
                        self.state = STATE_MENU
                        
                elif self.state == STATE_GAMEOVER:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.reset_game()
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_m:
                        self.state = STATE_MENU

    def queue_direction(self, new_dir):
        """Mengevaluasi input arah baru dan memasukkannya ke antrean kontrol."""
        # Tentukan arah pembanding terakhir: antrean paling belakang ATAU arah ular saat ini
        last_dir = self.input_queue[-1] if self.input_queue else self.direction
        
        # Validasi agar input tidak berlawanan arah langsung yang dapat memicu self-collision
        opposites = {
            "UP": "DOWN",
            "DOWN": "UP",
            "LEFT": "RIGHT",
            "RIGHT": "LEFT"
        }
        
        if new_dir != opposites.get(last_dir) and new_dir != last_dir:
            # Batasi panjang antrean agar input tetap terasa instan (tidak delay)
            if len(self.input_queue) < 3:
                self.input_queue.append(new_dir)

    def game_tick(self):
        """Menjalankan satu langkah logika permainan (Snake Grid Update)."""
        # 1. Ambil arah dari AI atau Input Queue jika ada
        if self.ai_mode:
            ai_dir = self.calculate_ai_direction()
            if ai_dir:
                self.direction = ai_dir
            self.input_queue = [] # Kosongkan antrean input saat AI berjalan
        elif self.input_queue:
            self.direction = self.input_queue.pop(0)
            
        # 2. Hitung posisi kepala ular berikutnya
        head = self.snake[0].copy()
        if self.direction == "UP":
            head[1] -= 1
        elif self.direction == "DOWN":
            head[1] += 1
        elif self.direction == "LEFT":
            head[0] -= 1
        elif self.direction == "RIGHT":
            head[0] += 1
            
        # 3. Cek Tabrakan Dinding
        if head[0] < 0 or head[0] >= GRID_WIDTH or head[1] < 0 or head[1] >= GRID_HEIGHT:
            self.trigger_game_over()
            return
            
        # 4. Cek Tabrakan Diri Sendiri
        if head in self.snake:
            self.trigger_game_over()
            return
            
        # 5. Sisipkan kepala baru ke posisi terdepan ular
        self.snake.insert(0, head)
        
        # 6. Cek Makan Makanan
        if head == self.food_pos:
            # Hitung skor
            points = 10 if not self.is_gold_food else 35
            self.score += points * self.score_multiplier
            
            # Cek Rekor Baru
            diff_name = self.current_diff["name"]
            if self.score > self.high_scores[diff_name]:
                self.high_scores[diff_name] = self.score
                self.new_high_score = True
                
            # Efek Visual (Partikel & Getaran Kamera)
            self.create_particles(self.food_pos[0], self.food_pos[1], self.is_gold_food)
            if self.is_gold_food:
                self.trigger_shake(8, 6)  # Shake lebih kuat untuk golden food
            else:
                self.trigger_shake(4, 3)
                
            # Regenerasi Makanan
            self.spawn_food()
        else:
            # Jika tidak makan, hilangkan ekor ular agar panjang tetap terjaga
            self.snake.pop()
            
        # 7. Update Timer Makanan Spesial (Golden Food)
        if self.is_gold_food:
            self.gold_food_timer -= 1
            if self.gold_food_timer <= 0:
                self.is_gold_food = False
                self.spawn_food()

    def trigger_game_over(self):
        """Memproses kejadian game over, menyimpan skor, dan meluncurkan partikel ledakan."""
        self.state = STATE_GAMEOVER
        self.save_high_scores()
        
        # Ledakan partikel besar di kepala ular
        head_x, head_y = self.snake[0]
        self.create_particles(head_x, head_y, is_gold=False, count=40)
        # Menambahkan partikel hijau (warna ular)
        pixel_x = head_x * CELL_SIZE + CELL_SIZE // 2
        pixel_y = head_y * CELL_SIZE + UI_HEIGHT + CELL_SIZE // 2
        for _ in range(25):
            self.particles.append(Particle(pixel_x, pixel_y, COLOR_PARTICLE_GREEN))
            
        self.trigger_shake(20, 10)  # Guncangan layar dramatis saat tabrakan

    def update(self):
        """Meng-update seluruh komponen animasi dan partikel di setiap frame (60 FPS)."""
        # Update partikel latar belakang perlahan
        self.update_bg_particles()
        
        # Update partikel permainan
        for p in self.particles[:]:
            p.update()
            if p.alpha <= 0 or p.size <= 0:
                self.particles.remove(p)
                
        # Update status gameplay (Grid Ticks)
        if self.state == STATE_PLAYING:
            current_time = pygame.time.get_ticks()
            # Interval antar grid step dalam milidetik
            tick_interval = 1000 // self.speed
            if current_time - self.last_tick_time >= tick_interval:
                self.game_tick()
                self.last_tick_time = current_time

    def draw_grid(self, surface):
        """Menggambar grid latar belakang halus di area game."""
        # Isi latar belakang game area
        game_area_rect = pygame.Rect(0, UI_HEIGHT, SCREEN_WIDTH, PLAY_HEIGHT)
        pygame.draw.rect(surface, COLOR_BG_DARK, game_area_rect)
        
        # Gambar garis vertikal
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(
                surface, 
                COLOR_GRID, 
                (x * CELL_SIZE, UI_HEIGHT), 
                (x * CELL_SIZE, SCREEN_HEIGHT), 
                1
            )
        # Gambar garis horizontal
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(
                surface, 
                COLOR_GRID, 
                (0, UI_HEIGHT + y * CELL_SIZE), 
                (SCREEN_WIDTH, UI_HEIGHT + y * CELL_SIZE), 
                1
            )

    def draw_ui(self, surface):
        """Menggambar Header UI modern berisi skor, tingkat kesulitan, dan highscore."""
        # Gambar panel atas dengan sedikit transparansi
        ui_panel = pygame.Surface((SCREEN_WIDTH, UI_HEIGHT), pygame.SRCALPHA)
        ui_panel.fill(COLOR_PANEL)
        surface.blit(ui_panel, (0, 0))
        
        # Border pemisah neon tipis di bawah UI bar
        pygame.draw.line(surface, COLOR_GRID, (0, UI_HEIGHT - 1), (SCREEN_WIDTH, UI_HEIGHT - 1), 2)
        
        # Gambar Skor Aktif
        score_lbl = self.fonts["body"].render("SCORE", True, COLOR_TEXT_MUTED)
        score_val = self.fonts["score"].render(f"{self.score:04d}", True, COLOR_TEXT_LIGHT)
        surface.blit(score_lbl, (30, 20))
        surface.blit(score_val, (30, 45))
        
        # Gambar Tingkat Kesulitan
        diff_lbl = self.fonts["body"].render("DIFFICULTY", True, COLOR_TEXT_MUTED)
        diff_name = self.current_diff["name"]
        diff_val = self.fonts["score"].render(diff_name, True, self.current_diff["color"])
        surface.blit(diff_lbl, (170, 20))
        surface.blit(diff_val, (170, 45))
        
        # Gambar Skor Tertinggi (High Score)
        hs_lbl = self.fonts["body"].render("HIGH SCORE", True, COLOR_TEXT_MUTED)
        hs_val_str = f"{self.high_scores.get(diff_name, 0):04d}"
        
        # Jika rekor pecah, gunakan warna kuning emas berkedip halus
        if self.new_high_score and self.state == STATE_PLAYING:
            blink = int((pygame.time.get_ticks() // 250) % 2)
            hs_color = COLOR_FOOD_GOLD if blink == 1 else COLOR_TEXT_LIGHT
        else:
            hs_color = COLOR_TEXT_LIGHT
            
        hs_val = self.fonts["score"].render(hs_val_str, True, hs_color)
        surface.blit(hs_lbl, (320, 20))
        surface.blit(hs_val, (320, 45))
        
        # Gambar Status AI Mode
        ai_lbl = self.fonts["body"].render("AUTO PILOT", True, COLOR_TEXT_MUTED)
        if self.ai_mode:
            ai_color = COLOR_SNAKE_HEAD  # Mint Green Neon
            ai_text = "ENABLED"
        else:
            ai_color = (244, 63, 94)    # Pink/Red Neon
            ai_text = "DISABLED"
        ai_val = self.fonts["score"].render(ai_text, True, ai_color)
        surface.blit(ai_lbl, (480, 20))
        surface.blit(ai_val, (480, 45))

        # Tip Tombol Jeda & Auto Pilot (Pause & AI)
        if self.state == STATE_PLAYING:
            ctrl_lbl = self.fonts["body"].render("CONTROLS", True, COLOR_TEXT_MUTED)
            pause_tip = self.fonts["body"].render("ESC/P : Pause", True, COLOR_TEXT_LIGHT)
            auto_tip = self.fonts["body"].render("A : Auto Pilot", True, COLOR_TEXT_LIGHT)
            surface.blit(ctrl_lbl, (640, 20))
            surface.blit(pause_tip, (640, 45))
            surface.blit(auto_tip, (640, 65))

    def draw_snake(self, surface):
        """Menggambar tubuh ular yang halus bergradasi lengkap dengan mata dinamis."""
        if not self.snake:
            return
            
        # 1. Menggambar Tubuh Gradasi (dari Kepala ke Ekor)
        for i, segment in enumerate(self.snake[1:], start=1):
            factor = i / max(1, len(self.snake) - 1)
            
            # Interpolasi warna dari Hijau Neon (kepala) -> Hijau Gelap (ekor)
            r = int(COLOR_SNAKE_HEAD[0] + (COLOR_SNAKE_TAIL[0] - COLOR_SNAKE_HEAD[0]) * factor)
            g = int(COLOR_SNAKE_HEAD[1] + (COLOR_SNAKE_TAIL[1] - COLOR_SNAKE_HEAD[1]) * factor)
            b = int(COLOR_SNAKE_HEAD[2] + (COLOR_SNAKE_TAIL[2] - COLOR_SNAKE_HEAD[2]) * factor)
            color = (r, g, b)
            
            # Menghitung koordinat pixel tengah segmen
            seg_x = segment[0] * CELL_SIZE
            seg_y = segment[1] * CELL_SIZE + UI_HEIGHT
            
            # Menggambar lingkaran segmen tubuh membulat
            rect = pygame.Rect(seg_x + 1, seg_y + 1, CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(surface, color, rect, border_radius=6)
            
        # 2. Menggambar Kepala Ular dengan rounded khusus
        head = self.snake[0]
        hx = head[0] * CELL_SIZE
        hy = head[1] * CELL_SIZE + UI_HEIGHT
        
        # Tentukan border radius khusus agar kepala terlihat membulat di bagian depan
        radii = {"border_top_left_radius": 4, "border_top_right_radius": 4, 
                 "border_bottom_left_radius": 4, "border_bottom_right_radius": 4}
        if self.direction == "UP":
            radii["border_top_left_radius"] = 12
            radii["border_top_right_radius"] = 12
        elif self.direction == "DOWN":
            radii["border_bottom_left_radius"] = 12
            radii["border_bottom_right_radius"] = 12
        elif self.direction == "LEFT":
            radii["border_top_left_radius"] = 12
            radii["border_bottom_left_radius"] = 12
        elif self.direction == "RIGHT":
            radii["border_top_right_radius"] = 12
            radii["border_bottom_right_radius"] = 12
            
        head_rect = pygame.Rect(hx, hy, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(surface, COLOR_SNAKE_HEAD, head_rect, **radii)
        
        # 3. Menggambar Mata Dinamis
        # Titik pusat mata bergantung arah hadap kepala ular
        eye_radius = 3
        pupil_radius = 1.5
        
        eye_offset_x1, eye_offset_y1 = 0, 0
        eye_offset_x2, eye_offset_y2 = 0, 0
        pupil_dx, pupil_dy = 0, 0  # Arah pandang pupil
        
        if self.direction == "RIGHT":
            eye_offset_x1, eye_offset_y1 = 17, 7
            eye_offset_x2, eye_offset_y2 = 17, 18
            pupil_dx, pupil_dy = 1, 0
        elif self.direction == "LEFT":
            eye_offset_x1, eye_offset_y1 = 8, 7
            eye_offset_x2, eye_offset_y2 = 8, 18
            pupil_dx, pupil_dy = -1, 0
        elif self.direction == "UP":
            eye_offset_x1, eye_offset_y1 = 7, 8
            eye_offset_x2, eye_offset_y2 = 18, 8
            pupil_dx, pupil_dy = 0, -1
        elif self.direction == "DOWN":
            eye_offset_x1, eye_offset_y1 = 7, 17
            eye_offset_x2, eye_offset_y2 = 18, 17
            pupil_dx, pupil_dy = 0, 1
            
        # Menggambar Mata Putih
        pygame.draw.circle(surface, (255, 255, 255), (hx + eye_offset_x1, hy + eye_offset_y1), eye_radius)
        pygame.draw.circle(surface, (255, 255, 255), (hx + eye_offset_x2, hy + eye_offset_y2), eye_radius)
        
        # Menggambar Pupil Hitam (sedikit melirik)
        pygame.draw.circle(surface, (0, 0, 0), (hx + eye_offset_x1 + pupil_dx, hy + eye_offset_y1 + pupil_dy), pupil_radius)
        pygame.draw.circle(surface, (0, 0, 0), (hx + eye_offset_x2 + pupil_dx, hy + eye_offset_y2 + pupil_dy), pupil_radius)

    def draw_food(self, surface):
        """Menggambar makanan dengan denyut cahaya (pulsing neon glow)."""
        if not self.food_pos:
            return
            
        fx = self.food_pos[0] * CELL_SIZE + CELL_SIZE // 2
        fy = self.food_pos[1] * CELL_SIZE + UI_HEIGHT + CELL_SIZE // 2
        
        # Desain warna makanan biasa vs emas
        core_color = COLOR_FOOD_GOLD if self.is_gold_food else COLOR_FOOD_REGULAR
        glow_color = (*core_color, 45) # opacity rendah untuk glow
        
        # 1. Menggambar Efek Cahaya Neon Berdenyut (Pulsing Glow)
        time_ms = pygame.time.get_ticks()
        pulse = math.sin(time_ms * 0.008) * 3  # Kecepatan denyut
        glow_radius = int(14 + pulse)
        
        # Membuat surface transparan terpisah untuk efek glow
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, glow_color, (glow_radius, glow_radius), glow_radius)
        surface.blit(glow_surf, (fx - glow_radius, fy - glow_radius))
        
        # 2. Menggambar Inti Makanan (Core)
        pygame.draw.circle(surface, core_color, (fx, fy), 8)
        
        # 3. Indikator Sisa Waktu Makanan Emas
        if self.is_gold_food:
            ratio = self.gold_food_timer / self.gold_food_duration
            ring_radius = 12
            ring_rect = pygame.Rect(fx - ring_radius, fy - ring_radius, ring_radius * 2, ring_radius * 2)
            # Menggambar busur lingkaran tipis indikator waktu habis
            start_angle = -math.pi / 2
            end_angle = start_angle + (2 * math.pi * ratio)
            # pygame.draw.arc menggunakan radian
            if ratio > 0.05:
                pygame.draw.arc(surface, COLOR_FOOD_GOLD, ring_rect, -end_angle, -start_angle, 2)

    def draw_menu(self, surface):
        """Menggambar menu utama premium dengan panel kaca blur (glassmorphism)."""
        # Gelapkan sedikit latar belakang game grid
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 24, 210))  # Slate super dark solid
        surface.blit(overlay, (0, 0))
        
        # Gambar partikel mengambang di menu
        self.draw_bg_particles(surface)
        
        # Desain panel tengah kartu kaca (Glass Card)
        card_w, card_h = 500, 420
        card_x = (SCREEN_WIDTH - card_w) // 2
        card_y = (SCREEN_HEIGHT - card_h) // 2 + 30
        
        # Menggambar Background Panel Kartu
        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card_surf, (30, 41, 59, 140), (0, 0, card_w, card_h), border_radius=16)
        # Tambahkan border neon halus di sekeliling kartu
        pygame.draw.rect(card_surf, (71, 85, 105, 180), (0, 0, card_w, card_h), width=2, border_radius=16)
        surface.blit(card_surf, (card_x, card_y))
        
        # 1. Judul Game Menyala (Glowing Title)
        pulse = math.sin(pygame.time.get_ticks() * 0.005) * 2
        
        # Bayangan neon belakang (glowing effect)
        title_glow_surf = self.fonts["title"].render("NEON SNAKE", True, (16, 185, 129, 100))
        surface.blit(title_glow_surf, (SCREEN_WIDTH // 2 - title_glow_surf.get_width() // 2 + int(pulse), card_y - 80 + int(pulse)))
        
        title_surf = self.fonts["title"].render("NEON SNAKE", True, COLOR_TEXT_LIGHT)
        surface.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, card_y - 80))
        
        # 2. Judul Opsi Menu Kesulitan
        menu_title = self.fonts["header"].render("SELECT DIFFICULTY", True, COLOR_TEXT_LIGHT)
        surface.blit(menu_title, (SCREEN_WIDTH // 2 - menu_title.get_width() // 2, card_y + 40))
        
        # 3. Render Pilihan Kesulitan
        start_y_opts = card_y + 110
        for i, diff in enumerate(self.difficulties):
            is_selected = (i == self.selected_diff_idx)
            
            # Format teks tombol kesulitan
            text_color = diff["color"] if is_selected else COLOR_TEXT_MUTED
            diff_text = f">  {diff['name']}  <" if is_selected else diff["name"]
            
            diff_surf = self.fonts["sub"].render(diff_text, True, text_color)
            diff_x = SCREEN_WIDTH // 2 - diff_surf.get_width() // 2
            diff_y = start_y_opts + (i * 50)
            
            # Animasi melayang sedikit jika dipilih
            if is_selected:
                hover_offset = math.sin(pygame.time.get_ticks() * 0.01) * 3
                surface.blit(diff_surf, (diff_x, diff_y + int(hover_offset)))
            else:
                surface.blit(diff_surf, (diff_x, diff_y))
                
            # Menampilkan skor tertinggi tiap level kesulitan di bawah tombol
            hs_score = self.high_scores.get(diff["name"], 0)
            if is_selected:
                hs_surf = self.fonts["body"].render(f"High Score: {hs_score}", True, COLOR_TEXT_LIGHT)
                surface.blit(hs_surf, (SCREEN_WIDTH // 2 - hs_surf.get_width() // 2, diff_y + 30))
                
        # 4. Teks Instruksi Bawah
        blink = int((pygame.time.get_ticks() // 400) % 2)
        inst_color = COLOR_TEXT_LIGHT if blink == 1 else COLOR_TEXT_MUTED
        inst_surf = self.fonts["body"].render("Press ENTER or SPACE to Start", True, inst_color)
        surface.blit(inst_surf, (SCREEN_WIDTH // 2 - inst_surf.get_width() // 2, card_y + card_h - 55))
        
        ai_tip_surf = self.fonts["body"].render("Press 'A' during game to toggle Auto Pilot", True, COLOR_TEXT_MUTED)
        surface.blit(ai_tip_surf, (SCREEN_WIDTH // 2 - ai_tip_surf.get_width() // 2, card_y + card_h - 25))

    def draw_paused(self, surface):
        """Menggambar overlay jeda (Pause Screen) transparan yang modern."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 23, 42, 180))  # Overlay gelap transparan
        surface.blit(overlay, (0, 0))
        
        # Frame tengah info pause
        panel_w, panel_h = 350, 180
        panel_x = (SCREEN_WIDTH - panel_w) // 2
        panel_y = (SCREEN_HEIGHT - panel_h) // 2
        
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (30, 41, 59, 220), (0, 0, panel_w, panel_h), border_radius=12)
        pygame.draw.rect(panel, COLOR_GRID, (0, 0, panel_w, panel_h), width=2, border_radius=12)
        surface.blit(panel, (panel_x, panel_y))
        
        # Teks utama
        paused_surf = self.fonts["header"].render("GAME PAUSED", True, COLOR_TEXT_LIGHT)
        surface.blit(paused_surf, (SCREEN_WIDTH // 2 - paused_surf.get_width() // 2, panel_y + 30))
        
        # Instruksi
        resume_surf = self.fonts["body"].render("Press ESC / SPACE to Resume", True, COLOR_TEXT_LIGHT)
        menu_surf = self.fonts["body"].render("Press M to Return to Menu", True, COLOR_TEXT_MUTED)
        
        surface.blit(resume_surf, (SCREEN_WIDTH // 2 - resume_surf.get_width() // 2, panel_y + 90))
        surface.blit(menu_surf, (SCREEN_WIDTH // 2 - menu_surf.get_width() // 2, panel_y + 120))

    def draw_game_over(self, surface):
        """Menggambar tampilan game over mewah lengkap dengan statistik skor akhir."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 10, 18, 225))  # Gelap premium pekat
        surface.blit(overlay, (0, 0))
        
        card_w, card_h = 450, 350
        card_x = (SCREEN_WIDTH - card_w) // 2
        card_y = (SCREEN_HEIGHT - card_h) // 2 + 20
        
        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(card, (30, 41, 59, 180), (0, 0, card_w, card_h), border_radius=16)
        pygame.draw.rect(card, (244, 63, 94, 100), (0, 0, card_w, card_h), width=2, border_radius=16) # Merah neon border tipis
        surface.blit(card, (card_x, card_y))
        
        # 1. Judul Game Over Guncang
        go_surf = self.fonts["title"].render("GAME OVER", True, (244, 63, 94))
        surface.blit(go_surf, (SCREEN_WIDTH // 2 - go_surf.get_width() // 2, card_y - 70))
        
        # 2. Statistik Skor
        score_lbl = self.fonts["sub"].render(f"YOUR SCORE: {self.score}", True, COLOR_TEXT_LIGHT)
        surface.blit(score_lbl, (SCREEN_WIDTH // 2 - score_lbl.get_width() // 2, card_y + 50))
        
        # Menampilkan pesan Rekor Baru
        if self.new_high_score:
            blink = int((pygame.time.get_ticks() // 200) % 2)
            nh_color = COLOR_FOOD_GOLD if blink == 1 else COLOR_TEXT_LIGHT
            nh_surf = self.fonts["sub"].render("NEW HIGH SCORE BRACKET! ★", True, nh_color)
            surface.blit(nh_surf, (SCREEN_WIDTH // 2 - nh_surf.get_width() // 2, card_y + 100))
        else:
            diff_name = self.current_diff["name"]
            hs_val = self.high_scores.get(diff_name, 0)
            hs_surf = self.fonts["body"].render(f"Best Score in {diff_name}: {hs_val}", True, COLOR_TEXT_MUTED)
            surface.blit(hs_surf, (SCREEN_WIDTH // 2 - hs_surf.get_width() // 2, card_y + 100))
            
        # 3. Teks Info Tingkat Kesulitan Terpakai
        diff_text = f"Difficulty Played: {self.current_diff['name']}"
        diff_surf = self.fonts["body"].render(diff_text, True, COLOR_TEXT_MUTED)
        surface.blit(diff_surf, (SCREEN_WIDTH // 2 - diff_surf.get_width() // 2, card_y + 160))
        
        # 4. Panduan Tombol Lanjutan
        blink_fast = int((pygame.time.get_ticks() // 350) % 2)
        play_again_color = COLOR_TEXT_LIGHT if blink_fast == 1 else COLOR_TEXT_MUTED
        
        play_again_surf = self.fonts["sub"].render("Press ENTER to Play Again", True, play_again_color)
        menu_surf = self.fonts["body"].render("Press M to Return to Menu", True, COLOR_TEXT_MUTED)
        
        surface.blit(play_again_surf, (SCREEN_WIDTH // 2 - play_again_surf.get_width() // 2, card_y + 230))
        surface.blit(menu_surf, (SCREEN_WIDTH // 2 - menu_surf.get_width() // 2, card_y + 280))

    def run(self):
        """Game loop utama berjalan di 60 FPS stabil."""
        running = True
        while running:
            # 1. Tangani input pengguna
            self.handle_events()
            
            # 2. Update status game
            self.update()
            
            # 3. Bersihkan layar dasar
            self.game_surface.fill(COLOR_BG_DARK)
            
            # 4. Gambar komponen sesuai state aktif
            if self.state == STATE_MENU:
                self.draw_grid(self.game_surface)
                self.draw_menu(self.game_surface)
            else:
                self.draw_grid(self.game_surface)
                self.draw_food(self.game_surface)
                self.draw_ai_path(self.game_surface)
                self.draw_snake(self.game_surface)
                
                # Menggambar partikel permainan di atas ular/makanan
                for p in self.particles:
                    p.draw(self.game_surface)
                    
                self.draw_ui(self.game_surface)
                
                # Menggambar overlay UI state sekunder
                if self.state == STATE_PAUSED:
                    self.draw_paused(self.game_surface)
                elif self.state == STATE_GAMEOVER:
                    self.draw_game_over(self.game_surface)
                    
            # 5. Terapkan efek Guncangan Layar (Screen Shake) ke layar utama
            if self.shake_duration > 0:
                # Dapatkan pergeseran posisi acak
                offset_x = random.randint(-self.shake_intensity, self.shake_intensity)
                offset_y = random.randint(-self.shake_intensity, self.shake_intensity)
                self.shake_duration -= 1
            else:
                offset_x = 0
                offset_y = 0
                
            # Salin isi game surface ke layar monitor dengan offset getaran
            self.screen.blit(self.game_surface, (offset_x, offset_y))
            
            # 6. Perbarui layar monitor
            pygame.display.flip()
            
            # 7. Batasi kinerja ke 60 frame per detik (FPS) stabil
            self.clock.tick(60)

    def find_path_bfs(self, start, target):
        """Mencari jalur terpendek dari start ke target menggunakan BFS."""
        queue = [[start]]
        visited = {tuple(start)}
        
        # Tubuh ular (kecuali ujung ekor karena akan bergeser saat ular melangkah)
        # dihitung sebagai rintangan.
        obstacles = set(tuple(p) for p in self.snake[:-1])
        
        while queue:
            path = queue.pop(0)
            current = path[-1]
            
            if current == target:
                return path
                
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = [current[0] + dx, current[1] + dy]
                neighbor_tuple = tuple(neighbor)
                
                # Pastikan berada di dalam batas grid permainan
                if 0 <= neighbor[0] < GRID_WIDTH and 0 <= neighbor[1] < GRID_HEIGHT:
                    if neighbor_tuple not in visited and neighbor_tuple not in obstacles:
                        visited.add(neighbor_tuple)
                        new_path = list(path)
                        new_path.append(neighbor)
                        queue.append(new_path)
        return None

    def get_reachable_space_size(self, start):
        """Menghitung total grid kosong yang dapat dijangkau dari titik start menggunakan BFS."""
        queue = [start]
        visited = {tuple(start)}
        obstacles = set(tuple(p) for p in self.snake[:-1])
        
        count = 0
        while queue:
            current = queue.pop(0)
            count += 1
            
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = [current[0] + dx, current[1] + dy]
                neighbor_tuple = tuple(neighbor)
                
                if 0 <= neighbor[0] < GRID_WIDTH and 0 <= neighbor[1] < GRID_HEIGHT:
                    if neighbor_tuple not in visited and neighbor_tuple not in obstacles:
                        visited.add(neighbor_tuple)
                        queue.append(neighbor)
        return count

    def get_fallback_direction(self):
        """Mencari arah aman alternatif dengan sisa ruang gerak terbesar saat jalur ke makanan terhalang."""
        head = self.snake[0]
        best_direction = None
        max_space = -1
        
        directions = {
            "UP": [0, -1],
            "DOWN": [0, 1],
            "LEFT": [-1, 0],
            "RIGHT": [1, 0]
        }
        
        obstacles = set(tuple(p) for p in self.snake[:-1])
        
        for dir_name, offset in directions.items():
            neighbor = [head[0] + offset[0], head[1] + offset[1]]
            neighbor_tuple = tuple(neighbor)
            
            if 0 <= neighbor[0] < GRID_WIDTH and 0 <= neighbor[1] < GRID_HEIGHT:
                if neighbor_tuple not in obstacles:
                    space_size = self.get_reachable_space_size(neighbor)
                    if space_size > max_space:
                        max_space = space_size
                        best_direction = dir_name
                        
        return best_direction

    def calculate_ai_direction(self):
        """Menentukan arah terbaik bagi ular otomatis (Auto Pilot) menggunakan BFS & fallback."""
        if not self.snake or not self.food_pos:
            return None
            
        head = self.snake[0]
        path = self.find_path_bfs(head, self.food_pos)
        
        if path and len(path) > 1:
            next_step = path[1]
            dx = next_step[0] - head[0]
            dy = next_step[1] - head[1]
            
            if dx == 1: return "RIGHT"
            elif dx == -1: return "LEFT"
            elif dy == 1: return "DOWN"
            elif dy == -1: return "UP"
            
        # Jika tidak ada jalur ke makanan, gunakan fallback untuk bertahan hidup di ruang paling luas
        return self.get_fallback_direction()

    def draw_ai_path(self, surface):
        """Menggambar visualisasi petunjuk jalur otomatis (proyeksi neon)."""
        if not self.ai_mode or not self.snake or not self.food_pos:
            return
            
        path = self.find_path_bfs(self.snake[0], self.food_pos)
        if not path or len(path) <= 2:
            return
            
        # Gambar titik-titik neon cyan di tengah setiap grid pada jalur (kecuali kepala dan makanan)
        for segment in path[1:-1]:
            cx = segment[0] * CELL_SIZE + CELL_SIZE // 2
            cy = segment[1] * CELL_SIZE + UI_HEIGHT + CELL_SIZE // 2
            
            # Pulse intensitas cahaya berdasarkan waktu
            time_ms = pygame.time.get_ticks()
            alpha = int(120 + math.sin(time_ms * 0.01) * 60)
            
            # Surface transparan untuk efek neon glow
            dot_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            color = (56, 189, 248, alpha) # Cyan/Blue Neon dengan alpha
            pygame.draw.circle(dot_surf, color, (4, 4), 3)
            surface.blit(dot_surf, (cx - 4, cy - 4))

if __name__ == "__main__":
    game = SnakeGame()
    game.run()
