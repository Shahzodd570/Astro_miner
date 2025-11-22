import pygame
import random
import math
import os
import urllib.request
from pygame import mixer

# ----------- Инициализация -----------
pygame.init()
try:
    mixer.init()
except Exception:
    print("Warning: mixer init failed (sound disabled).")

# ----------- Настройки окна -----------
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Astro Miner")

# ----------- Цвета и шрифты -----------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED   = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)
YELLOW= (255, 255, 0)

font_small  = pygame.font.SysFont('arial', 18)
font_medium = pygame.font.SysFont('arial', 24)
font_large  = pygame.font.SysFont('arial', 36)

# ----------- Папки ассетов и автозагрузка изображений -----------
BASE_DIR = os.path.dirname(__file__)
IMAGES_DIR = os.path.join(BASE_DIR, "assets", "images")
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(SOUNDS_DIR, exist_ok=True)

# Список картинок для автозагрузки (если URL недоступен — будет заглушка)

IMAGE_URLS = {
    "player_ship.png": "https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/playerShip1_blue.png",
    "enemy_ship.png":  "https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/enemyBlack1.png",
    "asteroid1.png":   "https://raw.githubusercontent.com/ojack/one-day-game-assets/master/asteroids/asteroid1.png",
    "asteroid2.png":   "https://raw.githubusercontent.com/ojack/one-day-game-assets/master/asteroids/asteroid2.png",
    "asteroid3.png":   "https://raw.githubusercontent.com/ojack/one-day-game-assets/master/asteroids/asteroid3.png",
    "resource1.png":   "https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/pow1_blue.png",
    "resource2.png":   "https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/pow2_blue.png",
    "resource3.png":   "https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/pow3_blue.png",
    "space_bg.png":    "https://upload.wikimedia.org/wikipedia/commons/9/99/Starfield.png",
    "space_station.png":"https://raw.githubusercontent.com/kenneyassets/space-shooter-redux/gh-pages/png/meteorBrown_big4.png"
}

def download_assets():
    for name, url in IMAGE_URLS.items():
        path = os.path.join(IMAGES_DIR, name)
        if os.path.exists(path):
            continue
        try:
            print(f"Downloading {name} ...")
            urllib.request.urlretrieve(url, path)
            print(f"Saved {path}")
        except Exception as e:
            print(f"Failed to download {name} from {url}: {e}")

download_assets()

# ----------- Утилиты загрузки изображений -----------
def load_image(name, scale=1.0):
    """
    Загружает картинку из IMAGES_DIR, применяет масштаб.
    Возвращает pygame.Surface или None.
    """
    path = os.path.join(IMAGES_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
    except Exception as e:
        print(f"Error loading image {path}: {e}")
        return None
    if scale != 1.0:
        w, h = img.get_size()
        img = pygame.transform.smoothscale(img, (int(w * scale), int(h * scale)))
    return img

# Создаём "голубой светящийся шар" для пули программно (будет использоваться для игрока)
def create_glow_surface(diameter, color):
    """
    Создаёт Surface с радиальным градиентом (светящийся шар).
    color: (r,g,b)
    """
    surf = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    center = diameter // 2
    max_r = center
    for r in range(max_r, 0, -1):
        alpha = int(255 * (r / max_r) ** 2)  # квадратичная затухаемость
        pygame.draw.circle(surf, (color[0], color[1], color[2], alpha), (center, center), r)
    return surf

# Аналогично — красные пули для врагов
def create_solid_ball(diameter, color):
    surf = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    pygame.draw.circle(surf, color + (255,), (diameter//2, diameter//2), diameter//2)
    return surf

# ----------- Загрузка/создание изображений -----------
player_img = load_image("player_ship.png", 0.6)
if player_img is None:
    player_img = pygame.Surface((60, 40), pygame.SRCALPHA)
    pygame.draw.polygon(player_img, GREEN, [(0, 20), (60, 0), (60, 40)])

enemy_img = load_image("enemy_ship.png", 0.6)
if enemy_img is None:
    enemy_img = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.polygon(enemy_img, RED, [(24,0),(48,48),(0,48)])

asteroid_imgs = []
for fname in ("asteroid1.png", "asteroid2.png", "asteroid3.png"):
    img = load_image(fname, 0.6)
    if img is None:
        s = pygame.Surface((50,50), pygame.SRCALPHA)
        pygame.draw.circle(s, (150,150,150), (25,25), 25)
        img = s
    asteroid_imgs.append(img)

resource_imgs = []
for i, fname in enumerate(("resource1.png","resource2.png","resource3.png")):
    img = load_image(fname, 0.6)
    if img is None:
        s = pygame.Surface((22,22), pygame.SRCALPHA)
        color = (0,150,255) if i == 0 else (255,200,0) if i==1 else (0,200,0)
        pygame.draw.circle(s, color, (11,11), 10)
        img = s
    resource_imgs.append(img)

background_img = load_image("space_bg.png")
if background_img is None:
    background_img = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    background_img.fill(BLACK)
    for _ in range(120):
        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)
        pygame.draw.circle(background_img, WHITE, (x,y), random.choice([1,1,1,2]))
else:
    background_img = pygame.transform.scale(background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))

station_img = load_image("space_station.png", 0.6)
if station_img is None:
    station_img = pygame.Surface((80,80), pygame.SRCALPHA)
    pygame.draw.circle(station_img, (100,100,255), (40,40), 40)
    pygame.draw.rect(station_img, (100,100,255), (30,20,20,40))

# p.s. пули: создаём светящийся голубой шар для игрока и красный шар для врага
bullet_img_player = create_glow_surface(18, (50,200,255))
bullet_img_enemy  = create_solid_ball(12, (200,40,40))

# ----------- Звуки (попытка загрузки, но не критично) -----------
def load_sound(name):
    path = os.path.join(SOUNDS_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        return mixer.Sound(path)
    except Exception:
        return None

shoot_sound = load_sound("shoot.wav")
explosion_sound = load_sound("explosion.wav")
collect_sound = load_sound("collect.wav")
engine_sound = load_sound("engine.wav")
try:
    bg_music_path = os.path.join(SOUNDS_DIR, "background.mp3")
    if os.path.exists(bg_music_path):
        mixer.music.load(bg_music_path)
        mixer.music.set_volume(0.5)
        mixer.music.play(-1)
except Exception:
    pass

# ----------- Классы игры -----------
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.original_image = player_img
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.speed = 5
        self.angle = 0
        self.health = 100
        self.max_health = 100
        self.resources = 0
        self.resources_collected = 0
        self.score = 0
        self.upgrades = {
            "engine": {"level": 1, "cost": 50, "value": 5},
            "weapon": {"level": 1, "cost": 50, "value": 1},
            "shield": {"level": 1, "cost": 50, "value": 100}
        }
        self.last_shot = 0
        self.shot_delay = 250  # ms
        self.engine_particles = []
        self.invincible = False
        self.invincible_time = 0

    def update(self):
        dx, dy = 0, 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.angle += 5
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.angle -= 5

        # Поворот изображения с центрированием
        self.image = pygame.transform.rotate(self.original_image, self.angle)
        self.rect = self.image.get_rect(center=self.rect.center)

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            angle_rad = math.radians(self.angle)
            dx = self.speed * math.cos(angle_rad)
            dy = -self.speed * math.sin(angle_rad)
            if random.random() < 0.3:
                angle_rad2 = math.radians(self.angle + 180)
                offset_x = math.cos(angle_rad2) * 30
                offset_y = -math.sin(angle_rad2) * 30
                self.engine_particles.append({
                    "x": self.rect.centerx + offset_x,
                    "y": self.rect.centery + offset_y,
                    "size": random.randint(3,8),
                    "life": 20
                })

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            angle_rad = math.radians(self.angle)
            dx = -self.speed * 0.5 * math.cos(angle_rad)
            dy = self.speed * 0.5 * math.sin(angle_rad)

        self.rect.x += dx
        self.rect.y += dy

        # Границы экрана
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

        # Частицы двигателя
        for p in self.engine_particles[:]:
            p["life"] -= 1
            if p["life"] <= 0:
                self.engine_particles.remove(p)

        # Инвulnerability timeout
        if self.invincible:
            if pygame.time.get_ticks() - self.invincible_time > 2000:
                self.invincible = False

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shot_delay:
            self.last_shot = now
            if shoot_sound:
                shoot_sound.play()
            bullets = []
            angle_rad = math.radians(self.angle)
            for i in range(self.upgrades["weapon"]["value"]):
                offset = (i - (self.upgrades["weapon"]["value"] - 1) / 2) * 12
                offset_x = math.cos(angle_rad + math.pi/2) * offset
                offset_y = -math.sin(angle_rad + math.pi/2) * offset
                start_x = self.rect.centerx + math.cos(angle_rad) * 36 + offset_x
                start_y = self.rect.centery - math.sin(angle_rad) * 36 + offset_y
                b = Bullet(start_x, start_y, self.angle, owner="player")
                bullets.append(b)
            return bullets
        return []

    def take_damage(self, amount):
        if not self.invincible:
            self.health -= amount
            self.invincible = True
            self.invincible_time = pygame.time.get_ticks()
            if explosion_sound:
                explosion_sound.play()
            if self.health <= 0:
                self.health = 0
                return True
        return False

    def draw_health_bar(self, surface):
        bar_width = 50
        bar_height = 10
        fill = (self.health / self.max_health) * bar_width
        outline_rect = pygame.Rect(self.rect.x, self.rect.y - 15, bar_width, bar_height)
        fill_rect = pygame.Rect(self.rect.x, self.rect.y - 15, fill, bar_height)
        pygame.draw.rect(surface, RED, fill_rect)
        pygame.draw.rect(surface, WHITE, outline_rect, 2)

    def draw_engine_particles(self, surface):
        for p in self.engine_particles:
            pygame.draw.circle(surface, YELLOW, (int(p["x"]), int(p["y"])), p["size"])

class Asteroid(pygame.sprite.Sprite):
    def __init__(self, x=None, y=None, size=None):
        super().__init__()
        self.size = size if size else random.choice([1,1,1,2,2,3])
        self.image = asteroid_imgs[self.size - 1]
        # Сохраняем оригинал для вращения
        self.original_image = self.image.copy() if isinstance(self.image, pygame.Surface) else self.image

        # Общая инициализация (не только в else!)
        self.health = self.size * 20
        self.max_health = self.health
        self.damage = self.size * 10
        self.resources = self.size * 5
        self.speed = random.uniform(1, max(0.5, 3 - self.size * 0.5))

        # Движение и вращение по умолчанию
        angle = random.uniform(0, math.pi * 2)
        self.dx = math.cos(angle) * self.speed
        self.dy = -math.sin(angle) * self.speed
        self.rotation = 0
        self.rotation_speed = random.uniform(-2, 2)

        # Расстояние появления
        if x is not None and y is not None:
            self.rect = self.image.get_rect(center=(x,y))
        else:
            side = random.randint(0, 3)
            if side == 0:  # сверху
                self.rect = self.image.get_rect(center=(random.randint(0, SCREEN_WIDTH), -50))
            elif side == 1:  # справа
                self.rect = self.image.get_rect(center=(SCREEN_WIDTH + 50, random.randint(0, SCREEN_HEIGHT)))
            elif side == 2:  # снизу
                self.rect = self.image.get_rect(center=(random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 50))
            else:  # слева
                self.rect = self.image.get_rect(center=(-50, random.randint(0, SCREEN_HEIGHT)))

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy

        # Вращение
        self.rotation = (self.rotation + self.rotation_speed) % 360
        if isinstance(self.original_image, pygame.Surface):
            self.image = pygame.transform.rotate(self.original_image, self.rotation)
            self.rect = self.image.get_rect(center=self.rect.center)

        # Удаление вне экрана (с запасом)
        if (self.rect.right < -150 or self.rect.left > SCREEN_WIDTH + 150 or
                self.rect.bottom < -150 or self.rect.top > SCREEN_HEIGHT + 150):
            self.kill()

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            if explosion_sound:
                explosion_sound.play()
            return True
        return False

    def draw_health_bar(self, surface):
        if self.health < self.max_health:
            bar_width = 30 * self.size
            bar_height = 5
            fill = (self.health / self.max_health) * bar_width
            outline_rect = pygame.Rect(self.rect.centerx - bar_width // 2, self.rect.y - 10, bar_width, bar_height)
            fill_rect = pygame.Rect(self.rect.centerx - bar_width // 2, self.rect.y - 10, fill, bar_height)
            pygame.draw.rect(surface, RED, fill_rect)
            pygame.draw.rect(surface, WHITE, outline_rect, 1)

class Resource(pygame.sprite.Sprite):
    def __init__(self, x, y, resource_type=None):
        super().__init__()
        self.type = resource_type if resource_type is not None else random.randint(0, 2)
        # сохраним оригинал, чтобы при вращении не деградировать картинку
        self.original_image = resource_imgs[self.type].copy() if isinstance(resource_imgs[self.type], pygame.Surface) else resource_imgs[self.type]
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.value = (self.type + 1) * 5
        self.rotation = 0
        self.rotation_speed = random.uniform(-1, 1)

    def update(self):
        self.rotation = (self.rotation + self.rotation_speed) % 360
        if isinstance(self.original_image, pygame.Surface):
            self.image = pygame.transform.rotate(self.original_image, self.rotation)
            self.rect = self.image.get_rect(center=self.rect.center)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, owner="player"):
        super().__init__()
        self.owner = owner
        if owner == "player":
            self.original_image = bullet_img_player
        else:
            self.original_image = bullet_img_enemy
        self.image = self.original_image  # шару вращение не нужно
        self.rect = self.image.get_rect(center=(x,y))
        self.angle = angle
        self.speed = 12 if owner == "player" else 6
        angle_rad = math.radians(angle)
        self.dx = math.cos(angle_rad) * self.speed
        self.dy = -math.sin(angle_rad) * self.speed
        self.damage = 12 if owner == "player" else 15

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
                self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, player):
        super().__init__()
        self.original_image = enemy_img
        self.image = self.original_image
        self.rect = self.image.get_rect()

        side = random.randint(0, 3)
        if side == 0:
            self.rect.centerx = random.randint(0, SCREEN_WIDTH)
            self.rect.centery = -50
        elif side == 1:
            self.rect.centerx = SCREEN_WIDTH + 50
            self.rect.centery = random.randint(0, SCREEN_HEIGHT)
        elif side == 2:
            self.rect.centerx = random.randint(0, SCREEN_WIDTH)
            self.rect.centery = SCREEN_HEIGHT + 50
        else:
            self.rect.centerx = -50
            self.rect.centery = random.randint(0, SCREEN_HEIGHT)

        self.speed = random.uniform(1, 3)
        self.health = 50
        self.max_health = 50
        self.damage = 15
        self.player = player
        self.last_shot = 0
        self.shot_delay = 1500  # ms

    def update(self):
        dx = self.player.rect.centerx - self.rect.centerx
        dy = self.player.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist != 0:
            mvx = dx / dist * self.speed
            mvy = dy / dist * self.speed
            self.rect.x += mvx
            self.rect.y += mvy

        angle = math.degrees(math.atan2(-(self.player.rect.centery - self.rect.centery),
                                        (self.player.rect.centerx - self.rect.centerx))) - 90
        self.image = pygame.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shot_delay:
            self.last_shot = now
            if shoot_sound:
                shoot_sound.play()
            dx = self.player.rect.centerx - self.rect.centerx
            dy = self.player.rect.centery - self.rect.centery
            angle = math.degrees(math.atan2(-dy, dx)) - 90
            bullet = Bullet(self.rect.centerx, self.rect.centery, angle, owner="enemy")
            return bullet
        return None

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            if explosion_sound:
                explosion_sound.play()
            return True
        return False

    def draw_health_bar(self, surface):
        bar_width = 40
        bar_height = 5
        fill = (self.health / self.max_health) * bar_width
        outline_rect = pygame.Rect(self.rect.centerx - bar_width // 2, self.rect.y - 10, bar_width, bar_height)
        fill_rect = pygame.Rect(self.rect.centerx - bar_width // 2, self.rect.y - 10, fill, bar_height)
        pygame.draw.rect(surface, RED, fill_rect)
        pygame.draw.rect(surface, WHITE, outline_rect, 1)

class SpaceStation(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = station_img
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 4
        self.rect.centery = SCREEN_HEIGHT // 4
        self.radius = 60
        self.rotation = 0
        self.rotation_speed = 0.2

    def update(self):
        self.rotation = (self.rotation + self.rotation_speed) % 360
        self.image = pygame.transform.rotate(station_img, self.rotation)
        self.rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery))

    def can_dock(self, player):
        distance = math.hypot(self.rect.centerx - player.rect.centerx, self.rect.centery - player.rect.centery)
        return distance < self.radius

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, size):
        super().__init__()
        self.size = size
        self.images = []
        for i in range(8):
            img = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            alpha = max(0, 255 - i*32)
            pygame.draw.circle(img, (255, 165 + i*10, 0, alpha), (size, size), max(1, size - i*(size//8)))
            self.images.append(img)
        self.index = 0
        self.image = self.images[self.index]
        self.rect = self.image.get_rect(center=(x,y))
        self.counter = 0

    def update(self):
        explosion_speed = 4
        self.counter += 1
        if self.counter >= explosion_speed:
            self.counter = 0
            self.index += 1
            if self.index >= len(self.images):
                self.kill()
            else:
                self.image = self.images[self.index]
                self.rect = self.image.get_rect(center=self.rect.center)

# ----------- Класс игры (упрощённо, но рабочо) -----------
class Game:
    def __init__(self):
        self.player = Player()
        self.all_sprites = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.resources = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.station = SpaceStation()

        self.all_sprites.add(self.player)
        self.all_sprites.add(self.station)

        self.level = 1
        self.enemy_spawn_timer = pygame.time.get_ticks()
        self.enemy_spawn_delay = 10000
        self.asteroid_spawn_timer = pygame.time.get_ticks()
        self.asteroid_spawn_delay = 3000
        self.game_over = False
        self.docked = False
        self.show_upgrade_menu = False
        self.clock = pygame.time.Clock()
        self.running = True

        for _ in range(5):
            self.spawn_asteroid()

    def spawn_asteroid(self):
        a = Asteroid()
        self.asteroids.add(a)
        self.all_sprites.add(a)

    def spawn_enemy(self):
        e = Enemy(self.player)
        self.enemies.add(e)
        self.all_sprites.add(e)

    def process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_SPACE:
                    bullets = self.player.shoot()
                    for b in bullets:
                        self.bullets.add(b)
                        self.all_sprites.add(b)
                if event.key == pygame.K_e and self.station.can_dock(self.player):
                    if not self.docked:
                        self.docked = True
                        self.show_upgrade_menu = True
                    else:
                        self.docked = False
                        self.show_upgrade_menu = False
                        self.player.resources = 0
                if event.key == pygame.K_r and self.game_over:
                    self.__init__()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.show_upgrade_menu:
                    self.handle_upgrade_click(event.pos)

    def handle_upgrade_click(self, mouse_pos):
        base_x = SCREEN_WIDTH // 4 + 50
        width = SCREEN_WIDTH // 2 - 100
        # Engine
        y = SCREEN_HEIGHT // 4 + 120
        rect = pygame.Rect(base_x, y, width, 40)
        if rect.collidepoint(mouse_pos):
            upgrade = self.player.upgrades["engine"]
            if self.player.resources >= upgrade["cost"]:
                self.player.resources -= upgrade["cost"]
                upgrade["level"] += 1
                upgrade["cost"] = upgrade["level"] * 50
                self.player.speed = 5 + upgrade["level"]
                if collect_sound: collect_sound.play()
                return
        # Weapon
        y2 = SCREEN_HEIGHT // 4 + 170
        rect2 = pygame.Rect(base_x, y2, width, 40)
        if rect2.collidepoint(mouse_pos):
            upgrade = self.player.upgrades["weapon"]
            if self.player.resources >= upgrade["cost"]:
                self.player.resources -= upgrade["cost"]
                upgrade["level"] += 1
                upgrade["cost"] = upgrade["level"] * 50
                self.player.upgrades["weapon"]["value"] = 1 + upgrade["level"] // 2
                if collect_sound: collect_sound.play()
                return
        # Shield
        y3 = SCREEN_HEIGHT // 4 + 220
        rect3 = pygame.Rect(base_x, y3, width, 40)
        if rect3.collidepoint(mouse_pos):
            upgrade = self.player.upgrades["shield"]
            if self.player.resources >= upgrade["cost"]:
                self.player.resources -= upgrade["cost"]
                upgrade["level"] += 1
                upgrade["cost"] = upgrade["level"] * 50
                self.player.max_health = 100 + upgrade["level"] * 20
                self.player.health = self.player.max_health
                if collect_sound: collect_sound.play()
                return

    def update(self):
        if not self.game_over:
            # Обновление всех спрайтов
            self.all_sprites.update()

            # Пули игрока по астероидам
            for bullet in list(self.bullets):
                if bullet.owner == "player":
                    hits = pygame.sprite.spritecollide(bullet, self.asteroids, False)
                    for asteroid in hits:
                        if asteroid.take_damage(bullet.damage):
                            # ресурсы
                            for _ in range(max(1, asteroid.resources // 5)):
                                r = Resource(asteroid.rect.centerx + random.randint(-10,10),
                                             asteroid.rect.centery + random.randint(-10,10),
                                             random.randint(0,2))
                                self.resources.add(r)
                                self.all_sprites.add(r)
                            ex = Explosion(asteroid.rect.centerx, asteroid.rect.centery, asteroid.size * 10)
                            self.explosions.add(ex); self.all_sprites.add(ex)
                            self.player.score += asteroid.size * 10
                            asteroid.kill()
                        bullet.kill()

                elif bullet.owner == "enemy":
                    # пули врага не взаимодействуют с астероидами обычно
                    if bullet.rect.colliderect(self.player.rect):
                        if self.player.take_damage(bullet.damage):
                            ex = Explosion(self.player.rect.centerx, self.player.rect.centery, 60)
                            self.explosions.add(ex); self.all_sprites.add(ex)
                            self.game_over = True
                        bullet.kill()

            # Пули по врагам
            for bullet in list(self.bullets):
                if bullet.owner == "player":
                    hits = pygame.sprite.spritecollide(bullet, self.enemies, False)
                    for enemy in hits:
                        if enemy.take_damage(bullet.damage):
                            for _ in range(3):
                                r = Resource(enemy.rect.centerx + random.randint(-8,8),
                                             enemy.rect.centery + random.randint(-8,8),
                                             random.randint(0,2))
                                self.resources.add(r); self.all_sprites.add(r)
                            ex = Explosion(enemy.rect.centerx, enemy.rect.centery, 40)
                            self.explosions.add(ex); self.all_sprites.add(ex)
                            self.player.score += 50
                            enemy.kill()
                        bullet.kill()

            # Игрок собирает ресурсы
            hits = pygame.sprite.spritecollide(self.player, self.resources, True)
            for resource in hits:
                if collect_sound:
                    collect_sound.play()
                self.player.resources += resource.value
                self.player.resources_collected += resource.value

            # Игрок столкнулся с астероидами
            hits = pygame.sprite.spritecollide(self.player, self.asteroids, False)
            for asteroid in hits:
                if self.player.take_damage(asteroid.damage):
                    ex = Explosion(self.player.rect.centerx, self.player.rect.centery, 60)
                    self.explosions.add(ex); self.all_sprites.add(ex)
                    self.game_over = True

            # Игрок столкнулся с врагами
            hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
            for enemy in hits:
                if self.player.take_damage(enemy.damage):
                    ex = Explosion(self.player.rect.centerx, self.player.rect.centery, 60)
                    self.explosions.add(ex); self.all_sprites.add(ex)
                    self.game_over = True

            # Враги стреляют
            for enemy in list(self.enemies):
                bullet = enemy.shoot()
                if bullet:
                    self.bullets.add(bullet)
                    self.all_sprites.add(bullet)

            # Спавн астероидов
            now = pygame.time.get_ticks()
            if now - self.asteroid_spawn_timer > self.asteroid_spawn_delay:
                self.asteroid_spawn_timer = now
                self.spawn_asteroid()
                if random.random() < 0.3:
                    self.spawn_asteroid()

            # Спавн врагов
            if now - self.enemy_spawn_timer > self.enemy_spawn_delay:
                self.enemy_spawn_timer = now
                self.spawn_enemy()
                if random.random() < 0.2 * self.level:
                    self.spawn_enemy()
                self.enemy_spawn_delay = max(3000, self.enemy_spawn_delay - 500)
                self.level += 1

    def draw(self):
        screen.blit(background_img, (0, 0))

        # Отрисовка всех спрайтов (они уже в self.all_sprites)
        for sprite in self.all_sprites:
            screen.blit(sprite.image, sprite.rect)
            if isinstance(sprite, Player):
                sprite.draw_health_bar(screen)
                sprite.draw_engine_particles(screen)
            elif isinstance(sprite, Asteroid):
                sprite.draw_health_bar(screen)
            elif isinstance(sprite, Enemy):
                sprite.draw_health_bar(screen)

        # Отдельно интерактивные слои (необязательно, но оставим)
        # взрывы и ресурсы уже в all_sprites, нет дублирования

        # HUD
        self.draw_hud()

        # Меню улучшений
        if self.show_upgrade_menu:
            self.draw_upgrade_menu()

        # Game over
        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def draw_hud(self):
        hud_surf = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
        hud_surf.fill((0,0,0,150))
        screen.blit(hud_surf, (0,0))

        health_text = font_medium.render(f"Health: {self.player.health}/{self.player.max_health}", True, WHITE)
        screen.blit(health_text, (10,10))
        resources_text = font_medium.render(f"Resources: {self.player.resources}", True, YELLOW)
        screen.blit(resources_text, (200,10))
        score_text = font_medium.render(f"Score: {self.player.score}", True, WHITE)
        screen.blit(score_text, (400,10))
        level_text = font_medium.render(f"Level: {self.level}", True, WHITE)
        screen.blit(level_text, (600,10))
        hints = font_small.render("WASD: Move | SPACE: Shoot | E: Dock/Undock | ESC: Quit", True, WHITE)
        screen.blit(hints, (SCREEN_WIDTH - hints.get_width() - 10, 10))

        if self.station.can_dock(self.player) and not self.docked:
            dock_text = font_medium.render("Press E to dock with station", True, GREEN)
            screen.blit(dock_text, (SCREEN_WIDTH//2 - dock_text.get_width()//2, 50))

    def draw_upgrade_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        screen.blit(overlay, (0,0))

        menu_rect = pygame.Rect(SCREEN_WIDTH//4, SCREEN_HEIGHT//4, SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
        pygame.draw.rect(screen, (30,30,50), menu_rect)
        pygame.draw.rect(screen, WHITE, menu_rect, 2)

        title_text = font_large.render("UPGRADE STATION", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, SCREEN_HEIGHT//4 + 20))

        resources_text = font_medium.render(f"Available Resources: {self.player.resources}", True, YELLOW)
        screen.blit(resources_text, (SCREEN_WIDTH//2 - resources_text.get_width()//2, SCREEN_HEIGHT//4 + 70))

        self.draw_upgrade_button("Engine", self.player.upgrades["engine"], SCREEN_HEIGHT//4 + 120)
        self.draw_upgrade_button("Weapon", self.player.upgrades["weapon"], SCREEN_HEIGHT//4 + 170)
        self.draw_upgrade_button("Shield", self.player.upgrades["shield"], SCREEN_HEIGHT//4 + 220)

        exit_text = font_medium.render("Press E to undock", True, WHITE)
        screen.blit(exit_text, (SCREEN_WIDTH//2 - exit_text.get_width()//2, SCREEN_HEIGHT//4 + 280))

    def draw_upgrade_button(self, name, upgrade, y_pos):
        button_rect = pygame.Rect(SCREEN_WIDTH//4 + 50, y_pos, SCREEN_WIDTH//2 - 100, 40)
        if self.player.resources >= upgrade["cost"]:
            color = (0,100,0)
            hover_color = (0,150,0)
            text_color = WHITE
        else:
            color = (100,0,0)
            hover_color = (100,0,0)
            text_color = (150,150,150)

        mouse_pos = pygame.mouse.get_pos()
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, hover_color, button_rect)
        else:
            pygame.draw.rect(screen, color, button_rect)

        pygame.draw.rect(screen, WHITE, button_rect, 1)
        button_text = font_medium.render(f"{name} (Level {upgrade['level']}) - Cost: {upgrade['cost']}", True, text_color)
        screen.blit(button_text, (button_rect.x + 10, button_rect.y + button_rect.height//2 - button_text.get_height()//2))

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        screen.blit(overlay, (0,0))
        game_over_text = font_large.render("GAME OVER", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2 - 100))

        stats = [
            f"Score: {self.player.score}",
            f"Resources Collected: {self.player.resources_collected}",
            f"Level Reached: {self.level}",
            f"Enemies Destroyed: {self.player.score // 50}",
            f"Asteroids Mined: {self.player.resources_collected // 5}"
        ]
        for i, s in enumerate(stats):
            st = font_medium.render(s, True, WHITE)
            screen.blit(st, (SCREEN_WIDTH//2 - st.get_width()//2, SCREEN_HEIGHT//2 - 30 + i*30))

        restart_text = font_medium.render("Press R to restart or ESC to quit", True, WHITE)
        screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 150))

    def run(self):
        while self.running:
            self.clock.tick(60)
            self.process_events()
            self.update()
            self.draw()
        pygame.quit()

# ----------- Запуск игры -----------
if __name__ == "__main__":
    game = Game()
    game.run()
