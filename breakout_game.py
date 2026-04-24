import pygame
import random
import math
import sys
import json
import os

# 初始化Pygame
pygame.init()
pygame.mixer.init()

# 屏幕设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("太空打砖块 - 科幻版")

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)

# 游戏设置
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 20
BALL_RADIUS = 10
BRICK_ROWS = 8
BRICK_COLS = 12
BRICK_WIDTH = 60
BRICK_HEIGHT = 20
BRICK_PADDING = 3
BRICK_OFFSET_X = (SCREEN_WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING))) // 2
BRICK_OFFSET_Y = 60

# 关卡数据目录
LEVELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "levels")

# 确保关卡目录存在
if not os.path.exists(LEVELS_DIR):
    os.makedirs(LEVELS_DIR)

# 字体
try:
    font_large = pygame.font.SysFont("Microsoft YaHei", 36, bold=True)
    font_medium = pygame.font.SysFont("Microsoft YaHei", 24, bold=True)
    font_small = pygame.font.SysFont("Microsoft YaHei", 18)
    font_tiny = pygame.font.SysFont("Microsoft YaHei", 12)
except:
    font_large = pygame.font.SysFont("arial", 36, bold=True)
    font_medium = pygame.font.SysFont("arial", 24, bold=True)
    font_small = pygame.font.SysFont("arial", 18)
    font_tiny = pygame.font.SysFont("arial", 12)


class Star:
    """星空背景中的星星"""
    
    def __init__(self, nebula_color=None):
        self.nebula_color = nebula_color or (100, 100, 255)
        self.reset()
        
    def reset(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-SCREEN_HEIGHT, SCREEN_HEIGHT)
        self.size = random.uniform(0.5, 3)
        self.speed = random.uniform(0.1, 0.8)
        self.brightness = random.randint(100, 255)
        self.twinkle_speed = random.uniform(0.01, 0.05)
        self.twinkle_phase = random.uniform(0, 2 * math.pi)
        
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.reset()
        self.twinkle_phase += self.twinkle_speed
        
    def draw(self, screen):
        twinkle = int(self.brightness * (0.5 + 0.5 * math.sin(self.twinkle_phase)))
        color = (
            min(255, int(self.nebula_color[0] * 0.3 + twinkle * 0.7)),
            min(255, int(self.nebula_color[1] * 0.3 + twinkle * 0.7)),
            min(255, int(self.nebula_color[2] * 0.3 + twinkle * 0.7))
        )
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.size))


class Nebula:
    """星云效果"""
    
    def __init__(self, color):
        self.color = color
        self.particles = []
        for _ in range(20):
            self.particles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'size': random.randint(100, 300),
                'speed_x': random.uniform(-0.1, 0.1),
                'speed_y': random.uniform(-0.05, 0.05),
                'alpha': random.randint(10, 30)
            })
    
    def update(self):
        for p in self.particles:
            p['x'] += p['speed_x']
            p['y'] += p['speed_y']
            if p['x'] < -p['size']:
                p['x'] = SCREEN_WIDTH + p['size']
            if p['x'] > SCREEN_WIDTH + p['size']:
                p['x'] = -p['size']
            if p['y'] < -p['size']:
                p['y'] = SCREEN_HEIGHT + p['size']
            if p['y'] > SCREEN_HEIGHT + p['size']:
                p['y'] = -p['size']
    
    def draw(self, screen):
        for p in self.particles:
            temp_surface = pygame.Surface((p['size'], p['size']), pygame.SRCALPHA)
            pygame.draw.ellipse(temp_surface, (*self.color, p['alpha']), 
                               (0, 0, p['size'], p['size']))
            screen.blit(temp_surface, (int(p['x'] - p['size']//2), 
                                       int(p['y'] - p['size']//2)))


class Particle:
    """粒子系统"""
    
    def __init__(self, x, y, color, speed_range=(1, 5), size_range=(1, 5), life_range=(20, 60)):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(*speed_range)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.size = random.uniform(*size_range)
        self.life = random.randint(*life_range)
        self.max_life = self.life
        self.gravity = 0
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life -= 1
        
    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        temp_surface = pygame.Surface((int(self.size * 2) + 2, int(self.size * 2) + 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surface, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
        screen.blit(temp_surface, (int(self.x - self.size), int(self.y - self.size)))
        
    def is_alive(self):
        return self.life > 0


class Paddle:
    """科幻飞船挡板"""
    
    def __init__(self):
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.x = (SCREEN_WIDTH - self.width) // 2
        self.y = SCREEN_HEIGHT - 60
        self.speed = 8
        self.direction = 0
        self.flame_particles = []
        self.original_width = self.width
        self.is_widened = False
        
    def update(self, keys, mouse_x):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
            self.direction = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
            self.direction = 1
        else:
            self.direction = 0
            
        if pygame.mouse.get_focused():
            target_x = mouse_x - self.width // 2
            diff = target_x - self.x
            if abs(diff) > 2:
                self.x += diff * 0.15
                self.direction = 1 if diff > 0 else (-1 if diff < 0 else 0)
                
        if self.x < 0:
            self.x = 0
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
            
        self._update_flame()
        
    def widen(self, duration=600):
        if not self.is_widened:
            old_width = self.width
            self.width = self.original_width * 1.8
            width_diff = self.width - old_width
            self.x -= width_diff / 2
            self.is_widened = True
            self.widen_timer = duration
            
    def update_widen_timer(self):
        if self.is_widened and hasattr(self, 'widen_timer'):
            self.widen_timer -= 1
            if self.widen_timer <= 0:
                self.reset_width()
                
    def reset_width(self):
        if self.is_widened:
            old_width = self.width
            self.width = self.original_width
            width_diff = self.width - old_width
            self.x -= width_diff / 2
            self.is_widened = False
            if hasattr(self, 'widen_timer'):
                del self.widen_timer
        
    def _update_flame(self):
        if random.random() < 0.6:
            base_x = self.x + self.width // 2
            base_y = self.y + self.height
            
            for offset_x in [-15, 15]:
                px = base_x + offset_x + random.randint(-5, 5)
                py = base_y + random.randint(0, 5)
                
                vx = random.uniform(-1, 1)
                if self.direction != 0:
                    vx += self.direction * random.uniform(-2, 0)
                vy = random.uniform(2, 5)
                
                color = random.choice([
                    (255, 100, 0), (255, 150, 0), (255, 200, 50),
                    (255, 255, 100), (200, 50, 0)
                ])
                
                particle = Particle(px, py, color)
                particle.vx = vx
                particle.vy = vy
                particle.size = random.uniform(2, 6)
                particle.life = random.randint(15, 35)
                particle.max_life = particle.life
                self.flame_particles.append(particle)
                
        for p in self.flame_particles[:]:
            p.update()
            if not p.is_alive():
                self.flame_particles.remove(p)
                
    def draw(self, screen):
        for p in self.flame_particles:
            p.draw(screen)
            
        self._draw_spaceship(screen)
        
    def _draw_spaceship(self, screen):
        x = int(self.x)
        y = int(self.y)
        w = int(self.width)
        h = int(self.height)
        
        glow_surface = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surface, (100, 200, 255, 30), (10, 10, w, h + 10))
        screen.blit(glow_surface, (x - 10, y - 10))
        
        body_color = (50, 80, 120)
        highlight_color = (80, 150, 200)
        dark_color = (30, 50, 80)
        
        pygame.draw.rect(screen, body_color, (x, y + 5, w, h - 5), border_radius=3)
        pygame.draw.rect(screen, highlight_color, (x + 2, y + 6, w - 4, 3))
        
        cockpit_x = x + w // 2 - 20
        cockpit_y = y - 8
        pygame.draw.ellipse(screen, highlight_color, (cockpit_x, cockpit_y, 40, 15))
        pygame.draw.ellipse(screen, (150, 220, 255), (cockpit_x + 5, cockpit_y + 3, 30, 9))
        pygame.draw.ellipse(screen, (200, 240, 255), (cockpit_x + 8, cockpit_y + 5, 10, 5))
        
        wing_width = 15
        pygame.draw.polygon(screen, dark_color, [
            (x, y + 5),
            (x - wing_width, y + h),
            (x, y + h)
        ])
        pygame.draw.polygon(screen, highlight_color, [
            (x, y + 8),
            (x - wing_width + 5, y + h - 2),
            (x, y + h - 2)
        ])
        
        pygame.draw.polygon(screen, dark_color, [
            (x + w, y + 5),
            (x + w + wing_width, y + h),
            (x + w, y + h)
        ])
        pygame.draw.polygon(screen, highlight_color, [
            (x + w, y + 8),
            (x + w + wing_width - 5, y + h - 2),
            (x + w, y + h - 2)
        ])
        
        pygame.draw.line(screen, highlight_color, (x + 10, y + 12), (x + w - 10, y + 12), 2)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Ball:
    """篮球（带发光和拖尾）"""
    
    def __init__(self):
        self.radius = BALL_RADIUS
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 80
        self.vx = random.choice([-3, 3])
        self.vy = -5
        self.speed = 5.0
        self.trail_particles = []
        self.attached = True
        self.is_bullet = False
        
    def update(self, paddle):
        if self.attached:
            self.x = paddle.x + paddle.width // 2
            self.y = paddle.y - self.radius - 5
        else:
            self.x += self.vx
            self.y += self.vy
            
            if self.x - self.radius < 0:
                self.x = self.radius
                self.vx = abs(self.vx)
            if self.x + self.radius > SCREEN_WIDTH:
                self.x = SCREEN_WIDTH - self.radius
                self.vx = -abs(self.vx)
            if self.y - self.radius < 0:
                self.y = self.radius
                self.vy = abs(self.vy)
                
        self._update_trail()
        
    def _update_trail(self):
        if not self.attached:
            if random.random() < 0.8:
                offset_x = random.randint(-self.radius // 2, self.radius // 2)
                offset_y = random.randint(-self.radius // 2, self.radius // 2)
                px = self.x + offset_x
                py = self.y + offset_y
                
                color = random.choice([
                    (255, 140, 0), (255, 100, 0), (255, 200, 50),
                    (255, 255, 100), (255, 80, 0)
                ])
                
                particle = Particle(px, py, color)
                particle.vx = -self.vx * 0.1 + random.uniform(-0.5, 0.5)
                particle.vy = -self.vy * 0.1 + random.uniform(-0.5, 0.5)
                particle.size = random.uniform(2, 5)
                particle.life = random.randint(10, 25)
                particle.max_life = particle.life
                self.trail_particles.append(particle)
                
        for p in self.trail_particles[:]:
            p.update()
            if not p.is_alive():
                self.trail_particles.remove(p)
                
    def launch(self):
        if self.attached:
            self.attached = False
            angle = random.uniform(-math.pi / 4, -3 * math.pi / 4)
            self.vx = self.speed * math.cos(angle)
            self.vy = self.speed * math.sin(angle)
            if random.random() < 0.5:
                self.vx = -self.vx
                
    def draw(self, screen):
        for p in self.trail_particles:
            p.draw(screen)
            
        self._draw_basketball(screen)
        
    def _draw_basketball(self, screen):
        x = int(self.x)
        y = int(self.y)
        r = self.radius
        
        for i in range(3, 0, -1):
            glow_r = r + i * 4
            alpha = 60 // i
            glow_surface = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (255, 150, 50, alpha), (glow_r, glow_r), glow_r)
            screen.blit(glow_surface, (x - glow_r, y - glow_r))
            
        temp_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        
        basketball_orange = (255, 120, 0)
        basketball_dark = (200, 80, 0)
        basketball_light = (255, 180, 50)
        
        pygame.draw.circle(temp_surface, basketball_orange, (r, r), r)
        
        pygame.draw.circle(temp_surface, basketball_light, (r - r//3, r - r//3), r//4)
        
        line_color = (180, 60, 0)
        line_width = max(1, r // 8)
        
        pygame.draw.line(temp_surface, line_color, (r, 0), (r, r * 2), line_width)
        pygame.draw.line(temp_surface, line_color, (0, r), (r * 2, r), line_width)
        
        pygame.draw.arc(temp_surface, line_color, (r//3, 0, r*4//3, r*2), -math.pi/2, math.pi/2, line_width)
        pygame.draw.arc(temp_surface, line_color, (r//3, 0, r*4//3, r*2), math.pi/2, -math.pi/2, line_width)
        
        screen.blit(temp_surface, (x - r, y - r))
        
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)


class BrickType:
    NORMAL = 'normal'
    MULTI_HIT = 'multi_hit'
    STEEL = 'steel'
    MOVING = 'moving'
    EXPLOSIVE = 'explosive'
    REWARD = 'reward'


class Brick:
    """外星陨石/能量晶体砖块"""
    
    COLORS = [
        [(255, 50, 100), (200, 0, 50), (255, 100, 150)],
        [(255, 150, 50), (200, 100, 0), (255, 200, 100)],
        [(255, 255, 50), (200, 200, 0), (255, 255, 150)],
        [(50, 255, 100), (0, 200, 50), (150, 255, 180)],
        [(50, 200, 255), (0, 150, 200), (150, 230, 255)],
        [(200, 100, 255), (150, 50, 200), (230, 180, 255)],
    ]
    
    STEEL_COLOR = [(150, 150, 150), (100, 100, 100), (200, 200, 200)]
    EXPLOSIVE_COLOR = [(255, 100, 0), (200, 50, 0), (255, 200, 50)]
    REWARD_COLOR = [(255, 215, 0), (200, 170, 0), (255, 240, 100)]
    
    SCORES = {
        BrickType.NORMAL: 10,
        BrickType.MULTI_HIT: 30,
        BrickType.STEEL: 0,
        BrickType.MOVING: 20,
        BrickType.EXPLOSIVE: 50,
        BrickType.REWARD: 40
    }
    
    def __init__(self, row, col, brick_type=BrickType.NORMAL, hits_needed=1):
        self.row = row
        self.col = col
        self.base_x = BRICK_OFFSET_X + col * (BRICK_WIDTH + BRICK_PADDING)
        self.base_y = BRICK_OFFSET_Y + row * (BRICK_HEIGHT + BRICK_PADDING)
        self.x = self.base_x
        self.y = self.base_y
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT
        self.type = brick_type
        self.alive = True
        self.hit_animation = 0
        self.crystal_phase = random.uniform(0, 2 * math.pi)
        
        if self.type == BrickType.MULTI_HIT:
            self.hits_needed = hits_needed if hits_needed > 1 else random.randint(2, 3)
            self.current_hits = 0
        else:
            self.hits_needed = 1
            self.current_hits = 0
            
        if self.type == BrickType.MOVING:
            self.move_direction = random.choice([-1, 1])
            self.move_speed = random.uniform(0.5, 1.5)
            self.move_range = random.randint(20, 60)
            self.move_horizontal = random.choice([True, False])
            self.original_x = self.x
            self.original_y = self.y
            
        self._set_color()
        
    def _set_color(self):
        if self.type == BrickType.STEEL:
            self.color_set = self.STEEL_COLOR
        elif self.type == BrickType.EXPLOSIVE:
            self.color_set = self.EXPLOSIVE_COLOR
        elif self.type == BrickType.REWARD:
            self.color_set = self.REWARD_COLOR
        elif self.type == BrickType.MULTI_HIT:
            idx = min(self.hits_needed - 1, len(self.COLORS) - 1)
            self.color_set = self.COLORS[idx]
        else:
            self.color_set = self.COLORS[self.row % len(self.COLORS)]
            
    @property
    def score(self):
        return self.SCORES.get(self.type, 10)
        
    def update(self):
        self.crystal_phase += 0.03
        if self.hit_animation > 0:
            self.hit_animation -= 1
            
        if self.type == BrickType.MOVING and self.alive:
            if self.move_horizontal:
                self.x += self.move_speed * self.move_direction
                if abs(self.x - self.original_x) > self.move_range:
                    self.move_direction *= -1
            else:
                self.y += self.move_speed * self.move_direction
                if abs(self.y - self.original_y) > self.move_range:
                    self.move_direction *= -1
        
    def hit(self):
        self.hit_animation = 10
        if self.type == BrickType.MULTI_HIT:
            self.current_hits += 1
            if self.current_hits >= self.hits_needed:
                self.alive = False
                return True
            return False
        elif self.type == BrickType.STEEL:
            return False
        else:
            self.alive = False
            return True
        
    def draw(self, screen):
        if not self.alive:
            return
            
        x = int(self.x)
        y = int(self.y)
        w = self.width
        h = self.height
        
        if self.hit_animation > 0:
            shake = random.randint(-2, 2)
            x += shake
            y += shake
            
        glow_intensity = int(100 * (0.5 + 0.5 * math.sin(self.crystal_phase)))
        glow_surface = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color_set[0], glow_intensity), 
                        (5, 5, w, h), border_radius=4)
        screen.blit(glow_surface, (x - 5, y - 5))
        
        temp_surface = pygame.Surface((w, h), pygame.SRCALPHA)
        
        pygame.draw.rect(temp_surface, self.color_set[1], (0, 0, w, h), border_radius=3)
        pygame.draw.rect(temp_surface, self.color_set[0], (0, 0, w, h), 2, border_radius=3)
        
        if self.type == BrickType.STEEL:
            for i in range(3):
                pygame.draw.line(temp_surface, self.color_set[2], 
                               (5, h//4 + i*h//4), (w-5, h//4 + i*h//4), 2)
        elif self.type == BrickType.EXPLOSIVE:
            pygame.draw.polygon(temp_surface, self.color_set[2], [
                (w//2, 3), (w-5, h//2), (w//2, h-3), (5, h//2)
            ])
        elif self.type == BrickType.REWARD:
            pygame.draw.circle(temp_surface, self.color_set[2], (w//2, h//2), min(w, h)//3)
        elif self.type == BrickType.MULTI_HIT:
            remaining = self.hits_needed - self.current_hits
            text = font_tiny.render(str(remaining), True, WHITE)
            text_rect = text.get_rect(center=(w//2, h//2))
            temp_surface.blit(text, text_rect)
        elif self.type == BrickType.MOVING:
            if self.move_horizontal:
                arrow = "→" if self.move_direction > 0 else "←"
            else:
                arrow = "↓" if self.move_direction > 0 else "↑"
            text = font_tiny.render(arrow, True, WHITE)
            text_rect = text.get_rect(center=(w//2, h//2))
            temp_surface.blit(text, text_rect)
        else:
            points = [
                (w//2, 3),
                (w - 5, h//2),
                (w//2, h - 3),
                (5, h//2)
            ]
            pygame.draw.polygon(temp_surface, self.color_set[2], points)
        
        center_brightness = int(255 * (0.7 + 0.3 * math.sin(self.crystal_phase)))
        pygame.draw.circle(temp_surface, (*self.color_set[2][:3], center_brightness), (w//2, h//2), 3)
        
        screen.blit(temp_surface, (x, y))
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class PowerUp:
    """道具"""
    
    TYPES = ['widen', 'multiball', 'bullet', 'life', 'shield']
    COLORS = {
        'widen': (0, 255, 100),
        'multiball': (255, 200, 0),
        'bullet': (255, 50, 50),
        'life': (255, 100, 200),
        'shield': (100, 200, 255)
    }
    NAMES = {
        'widen': '宽',
        'multiball': '球',
        'bullet': '弹',
        'life': '命',
        'shield': '盾'
    }
    
    def __init__(self, x, y, p_type=None):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.type = p_type if p_type else random.choice(self.TYPES)
        self.color = self.COLORS[self.type]
        self.speed = 3
        self.alive = True
        self.rotation = 0
        
    def update(self):
        self.y += self.speed
        self.rotation += 3
        if self.y > SCREEN_HEIGHT:
            self.alive = False
            
    def draw(self, screen):
        if not self.alive:
            return
            
        x = int(self.x)
        y = int(self.y)
        
        glow_surface = pygame.Surface((self.width + 10, self.height + 10), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color, 80), (5, 5, self.width, self.height), border_radius=8)
        screen.blit(glow_surface, (x - 5, y - 5))
        
        temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(temp_surface, self.color, (0, 0, self.width, self.height), border_radius=6)
        pygame.draw.rect(temp_surface, WHITE, (2, 2, self.width - 4, self.height - 4), 2, border_radius=4)
        
        text = font_small.render(self.NAMES[self.type], True, BLACK)
        text_rect = text.get_rect(center=(self.width//2, self.height//2))
        temp_surface.blit(text, text_rect)
        
        rotated = pygame.transform.rotate(temp_surface, self.rotation)
        new_rect = rotated.get_rect(center=(x + self.width//2, y + self.height//2))
        screen.blit(rotated, new_rect.topleft)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Bullet:
    """子弹"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 15
        self.speed = 8
        self.alive = True
        
    def update(self):
        self.y -= self.speed
        if self.y < -20:
            self.alive = False
            
    def draw(self, screen):
        glow_surface = pygame.Surface((self.width + 8, self.height + 15), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (255, 200, 0, 100), 
                        (4, 8, self.width, self.height + 10), border_radius=2)
        screen.blit(glow_surface, (self.x - 4, self.y - 8))
        
        pygame.draw.rect(screen, (255, 255, 200), 
                        (self.x, self.y, self.width, self.height), border_radius=2)
        pygame.draw.rect(screen, (255, 100, 0), 
                        (self.x, self.y, self.width, self.height), 1, border_radius=2)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class LevelTransition:
    """关卡过渡动画"""
    
    def __init__(self, from_level, to_level, nebula_color):
        self.from_level = from_level
        self.to_level = to_level
        self.nebula_color = nebula_color
        self.progress = 0
        self.planets = []
        self.text_alpha = 0
        
        for _ in range(5):
            self.planets.append({
                'x': random.randint(-100, SCREEN_WIDTH + 100),
                'y': random.randint(-100, SCREEN_HEIGHT + 100),
                'size': random.randint(30, 100),
                'speed_x': random.uniform(-3, 3),
                'speed_y': random.uniform(-3, 3),
                'color': self._random_planet_color()
            })
            
    def _random_planet_color(self):
        colors = [
            (200, 100, 50), (100, 150, 200), (150, 100, 200),
            (200, 150, 100), (100, 200, 150), (200, 200, 100)
        ]
        return random.choice(colors)
        
    def update(self):
        self.progress += 1
        
        if self.progress < 60:
            self.text_alpha = min(255, self.progress * 4)
        elif self.progress < 120:
            self.text_alpha = 255
        else:
            self.text_alpha = max(0, 255 - (self.progress - 120) * 4)
            
        for planet in self.planets:
            planet['x'] += planet['speed_x']
            planet['y'] += planet['speed_y']
            
    def draw(self, screen):
        temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        temp_surface.fill((0, 0, 0, min(200, self.progress * 3)))
        screen.blit(temp_surface, (0, 0))
        
        for planet in self.planets:
            self._draw_planet(screen, planet)
            
        if self.text_alpha > 0:
            text = font_large.render(f"关卡 {self.to_level}", True, (100, 200, 255))
            text_surface = pygame.Surface((text.get_width() + 20, text.get_height() + 20), pygame.SRCALPHA)
            text_surface.blit(text, (10, 10))
            text_surface.fill((255, 255, 255, self.text_alpha), special_flags=pygame.BLEND_RGBA_MULT)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            screen.blit(text_surface, text_rect)
            
            sub_text = font_medium.render("准备开始!", True, WHITE)
            sub_surface = pygame.Surface((sub_text.get_width() + 20, sub_text.get_height() + 20), pygame.SRCALPHA)
            sub_surface.blit(sub_text, (10, 10))
            sub_surface.fill((255, 255, 255, self.text_alpha), special_flags=pygame.BLEND_RGBA_MULT)
            sub_rect = sub_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            screen.blit(sub_surface, sub_rect)
            
    def _draw_planet(self, screen, planet):
        x = int(planet['x'])
        y = int(planet['y'])
        size = planet['size']
        
        temp_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surface, planet['color'], (size, size), size)
        
        for _ in range(3):
            dx = random.randint(-size // 2, size // 2)
            dy = random.randint(-size // 2, size // 2)
            s = random.randint(size // 6, size // 3)
            darker = tuple(max(0, c - 50) for c in planet['color'])
            pygame.draw.circle(temp_surface, darker, (size + dx, size + dy), s)
            
        screen.blit(temp_surface, (x - size, y - size))
        
    def is_finished(self):
        return self.progress >= 180


class LevelEditor:
    """关卡编辑器"""
    
    def __init__(self):
        self.active = False
        self.current_level = 1
        self.bricks = []
        self.selected_brick_type = BrickType.NORMAL
        self.selected_hits = 2
        self.grid = []
        self._init_grid()
        
    def _init_grid(self):
        self.grid = []
        for row in range(BRICK_ROWS):
            row_data = []
            for col in range(BRICK_COLS):
                row_data.append(None)
            self.grid.append(row_data)
            
    def toggle(self):
        self.active = not self.active
        if self.active:
            self._init_grid()
            
    def get_grid_pos(self, mouse_x, mouse_y):
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = BRICK_OFFSET_X + col * (BRICK_WIDTH + BRICK_PADDING)
                y = BRICK_OFFSET_Y + row * (BRICK_HEIGHT + BRICK_PADDING)
                if x <= mouse_x <= x + BRICK_WIDTH and y <= mouse_y <= y + BRICK_HEIGHT:
                    return row, col
        return None, None
        
    def place_brick(self, row, col):
        if self.grid[row][col] is None:
            brick_data = {
                'type': self.selected_brick_type,
                'hits': self.selected_hits if self.selected_brick_type == BrickType.MULTI_HIT else 1
            }
            self.grid[row][col] = brick_data
        else:
            self.grid[row][col] = None
            
    def cycle_brick_type(self):
        types = [
            BrickType.NORMAL,
            BrickType.MULTI_HIT,
            BrickType.STEEL,
            BrickType.MOVING,
            BrickType.EXPLOSIVE,
            BrickType.REWARD
        ]
        idx = types.index(self.selected_brick_type)
        self.selected_brick_type = types[(idx + 1) % len(types)]
        
    def save_level(self, level_num=None):
        level_data = {
            'level_num': level_num if level_num else self.current_level,
            'nebula_color': (100, 100, 255),
            'bricks': []
        }
        
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                if self.grid[row][col] is not None:
                    brick_data = self.grid[row][col]
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_data['type'],
                        'hits': brick_data.get('hits', 1)
                    })
                    
        filepath = os.path.join(LEVELS_DIR, f"level_{level_data['level_num']}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(level_data, f, indent=2, ensure_ascii=False)
            
        return filepath
        
    def load_level(self, level_num):
        filepath = os.path.join(LEVELS_DIR, f"level_{level_num}.json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                level_data = json.load(f)
                
            self._init_grid()
            for brick_data in level_data.get('bricks', []):
                row = brick_data['row']
                col = brick_data['col']
                self.grid[row][col] = {
                    'type': brick_data.get('type', BrickType.NORMAL),
                    'hits': brick_data.get('hits', 1)
                }
            return True
        return False
        
    def draw(self, screen):
        if not self.active:
            return
            
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))
        
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = BRICK_OFFSET_X + col * (BRICK_WIDTH + BRICK_PADDING)
                y = BRICK_OFFSET_Y + row * (BRICK_HEIGHT + BRICK_PADDING)
                
                if self.grid[row][col] is not None:
                    brick_type = self.grid[row][col]['type']
                    temp_brick = Brick(row, col, brick_type, self.grid[row][col].get('hits', 2))
                    temp_brick.x = x
                    temp_brick.y = y
                    temp_brick.draw(screen)
                else:
                    pygame.draw.rect(screen, (50, 50, 80), 
                                   (x, y, BRICK_WIDTH, BRICK_HEIGHT), 1)
                    
        info_text = font_small.render(f"编辑模式 | 当前砖块: {self.selected_brick_type} | 按S保存 | 按L加载 | 按E退出", 
                                     True, WHITE)
        screen.blit(info_text, (10, 10))
        
        if self.selected_brick_type == BrickType.MULTI_HIT:
            hits_text = font_small.render(f"多层砖击打次数: {self.selected_hits} (按1-3切换)", True, (255, 200, 100))
            screen.blit(hits_text, (10, 35))


class Game:
    """游戏主类"""
    
    NEBULA_COLORS = [
        (100, 100, 255),
        (255, 100, 100),
        (100, 255, 100),
        (255, 200, 100),
        (200, 100, 255),
        (100, 200, 255),
        (255, 150, 200),
        (150, 255, 200),
        (255, 255, 100),
        (200, 150, 255),
    ]
    
    def __init__(self):
        self.current_nebula_color = self.NEBULA_COLORS[0]
        self.stars = [Star(self.current_nebula_color) for _ in range(150)]
        self.nebula = Nebula(self.current_nebula_color)
        self.paddle = Paddle()
        self.balls = [Ball()]
        self.bricks = []
        self.powerups = []
        self.bullets = []
        self.explosion_particles = []
        
        self.score = 0
        self.lives = 3
        self.level = 1
        self.max_level = 10
        self.game_state = 'menu'
        
        self.can_shoot = False
        self.shoot_cooldown = 15
        self.shoot_cooldown_timer = 0
        self.shoot_duration_timer = 0
        
        self.has_shield = False
        self.shield_timer = 0
        
        self.editor = LevelEditor()
        self.transition = None
        
        self._ensure_levels_exist()
        self._load_level(1)
        
    def _ensure_levels_exist(self):
        for i in range(1, self.max_level + 1):
            filepath = os.path.join(LEVELS_DIR, f"level_{i}.json")
            if not os.path.exists(filepath):
                self._generate_level(i)
                
    def _generate_level(self, level_num):
        level_data = {
            'level_num': level_num,
            'nebula_color': list(self.NEBULA_COLORS[(level_num - 1) % len(self.NEBULA_COLORS)]),
            'bricks': []
        }
        
        if level_num == 1:
            for row in range(4):
                for col in range(4, 8):
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': BrickType.NORMAL,
                        'hits': 1
                    })
                    
        elif level_num == 2:
            for row in range(3):
                for col in range(2, 10):
                    if row == 0 or col in [2, 9]:
                        level_data['bricks'].append({
                            'row': row,
                            'col': col,
                            'type': BrickType.NORMAL,
                            'hits': 1
                        })
                        
        elif level_num == 3:
            pattern = [
                [0,0,1,1,0,0,0,0,1,1,0,0],
                [0,1,1,1,1,0,0,1,1,1,1,0],
                [1,1,0,0,1,1,1,1,0,0,1,1],
                [1,1,1,1,1,1,1,1,1,1,1,1],
                [1,1,1,1,1,1,1,1,1,1,1,1],
                [0,1,1,1,1,1,1,1,1,1,1,0],
                [0,0,1,1,1,1,1,1,1,1,0,0],
                [0,0,0,0,1,1,1,1,0,0,0,0],
            ]
            for row in range(len(pattern)):
                for col in range(len(pattern[row])):
                    if pattern[row][col] == 1:
                        brick_type = BrickType.NORMAL
                        if random.random() < 0.1:
                            brick_type = BrickType.MULTI_HIT
                        level_data['bricks'].append({
                            'row': row,
                            'col': col,
                            'type': brick_type,
                            'hits': random.randint(2, 3)
                        })
                        
        elif level_num == 4:
            letters = {
                'B': [(0,0),(0,1),(0,2),(0,3),(1,0),(1,3),(2,0),(2,1),(2,2),(2,3),
                      (3,0),(3,3),(4,0),(4,1),(4,2),(4,3),(5,0),(5,3),(6,0),(6,1),(6,2),(6,3)],
                'R': [(0,0),(0,1),(0,2),(0,3),(1,0),(1,3),(2,0),(2,1),(2,2),(2,3),
                      (3,0),(3,2),(3,3),(4,0),(4,1),(5,0),(5,2),(6,0),(6,3)],
                'I': [(0,1),(0,2),(1,1),(1,2),(2,1),(2,2),(3,1),(3,2),(4,1),(4,2),
                      (5,1),(5,2),(6,1),(6,2)],
                'C': [(0,1),(0,2),(0,3),(1,0),(2,0),(3,0),(4,0),(5,0),(6,1),(6,2),(6,3)],
                'K': [(0,0),(0,3),(1,0),(1,2),(2,0),(2,1),(3,0),(3,1),(4,0),(4,2),(5,0),(5,3),(6,0),(6,3)],
            }
            
            letter_order = ['B', 'R', 'I', 'C', 'K']
            start_col = 1
            
            for letter_idx, letter in enumerate(letter_order):
                positions = letters[letter]
                for (row, col) in positions:
                    actual_col = start_col + col + letter_idx * 2
                    if actual_col < BRICK_COLS:
                        brick_type = BrickType.NORMAL
                        if row < 2:
                            brick_type = BrickType.MULTI_HIT
                        level_data['bricks'].append({
                            'row': row,
                            'col': actual_col,
                            'type': brick_type,
                            'hits': 2
                        })
                        
        elif level_num == 5:
            for row in range(5):
                for col in range(BRICK_COLS):
                    if random.random() < 0.7:
                        brick_type = random.choice([
                            BrickType.NORMAL, BrickType.NORMAL, BrickType.NORMAL,
                            BrickType.MULTI_HIT, BrickType.REWARD
                        ])
                        level_data['bricks'].append({
                            'row': row,
                            'col': col,
                            'type': brick_type,
                            'hits': random.randint(2, 3) if brick_type == BrickType.MULTI_HIT else 1
                        })
                        
        elif level_num == 6:
            for row in range(4):
                for col in range(2, 10):
                    brick_type = BrickType.STEEL if row == 2 else BrickType.NORMAL
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_type,
                        'hits': 1
                    })
                    
        elif level_num == 7:
            for row in range(4):
                for col in range(3, 9):
                    brick_type = BrickType.MOVING if col in [4, 5, 6, 7] else BrickType.NORMAL
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_type,
                        'hits': 1
                    })
                    
        elif level_num == 8:
            for row in range(5):
                for col in range(2, 10):
                    if (row + col) % 3 == 0:
                        brick_type = BrickType.EXPLOSIVE
                    else:
                        brick_type = BrickType.NORMAL
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_type,
                        'hits': 1
                    })
                    
        elif level_num == 9:
            for row in range(6):
                for col in range(1, 11):
                    brick_type = BrickType.NORMAL
                    if row == 0:
                        brick_type = BrickType.MULTI_HIT
                    elif col in [3, 8]:
                        brick_type = BrickType.STEEL
                    elif row == 3 and col in [5, 6]:
                        brick_type = BrickType.EXPLOSIVE
                    elif row == 2 and col in [4, 7]:
                        brick_type = BrickType.MOVING
                    elif row == 5 and col in [5, 6]:
                        brick_type = BrickType.REWARD
                        
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_type,
                        'hits': 2 if brick_type == BrickType.MULTI_HIT else 1
                    })
                    
        else:
            for row in range(BRICK_ROWS):
                for col in range(BRICK_COLS):
                    brick_type = random.choice([
                        BrickType.NORMAL, BrickType.NORMAL,
                        BrickType.MULTI_HIT, BrickType.MOVING,
                        BrickType.EXPLOSIVE, BrickType.REWARD
                    ])
                    if row < 2 and random.random() < 0.3:
                        brick_type = BrickType.STEEL
                        
                    level_data['bricks'].append({
                        'row': row,
                        'col': col,
                        'type': brick_type,
                        'hits': random.randint(2, 3) if brick_type == BrickType.MULTI_HIT else 1
                    })
                    
        filepath = os.path.join(LEVELS_DIR, f"level_{level_num}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(level_data, f, indent=2, ensure_ascii=False)
            
    def _load_level(self, level_num):
        self.level = level_num
        self.bricks = []
        
        color_idx = (level_num - 1) % len(self.NEBULA_COLORS)
        self.current_nebula_color = self.NEBULA_COLORS[color_idx]
        
        for star in self.stars:
            star.nebula_color = self.current_nebula_color
            
        self.nebula = Nebula(self.current_nebula_color)
        
        filepath = os.path.join(LEVELS_DIR, f"level_{level_num}.json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                level_data = json.load(f)
                
            for brick_data in level_data.get('bricks', []):
                row = brick_data['row']
                col = brick_data['col']
                brick_type = brick_data.get('type', BrickType.NORMAL)
                hits = brick_data.get('hits', 1)
                self.bricks.append(Brick(row, col, brick_type, hits))
                
    def reset_balls(self):
        self.balls = [Ball()]
        
    def next_level(self):
        if self.level < self.max_level:
            next_level = self.level + 1
            self.transition = LevelTransition(self.level, next_level, 
                                              self.NEBULA_COLORS[(next_level - 1) % len(self.NEBULA_COLORS)])
            self.game_state = 'transition'
        else:
            self.game_state = 'win'
            
    def _start_next_level(self):
        self._load_level(self.level + 1)
        self.reset_balls()
        self.paddle.x = (SCREEN_WIDTH - self.paddle.width) // 2
        
        base_speed = 5.0 + self.level * 0.3
        for ball in self.balls:
            ball.speed = base_speed
            
        self.game_state = 'playing'
        
    def create_explosion(self, x, y, color, count=15):
        for _ in range(count):
            particle = Particle(x, y, color)
            particle.vx = random.uniform(-4, 4)
            particle.vy = random.uniform(-4, 4)
            particle.size = random.uniform(2, 6)
            particle.life = random.randint(20, 40)
            particle.max_life = particle.life
            particle.gravity = 0.1
            self.explosion_particles.append(particle)
            
    def _create_explosive_chain(self, center_brick):
        center_x = center_brick.x + center_brick.width // 2
        center_y = center_brick.y + center_brick.height // 2
        
        for brick in self.bricks[:]:
            if not brick.alive or brick.type == BrickType.STEEL:
                continue
                
            brick_rect = brick.get_rect()
            brick_center_x = brick.x + brick.width // 2
            brick_center_y = brick.y + brick.height // 2
            
            distance = math.sqrt((brick_center_x - center_x) ** 2 + 
                                (brick_center_y - center_y) ** 2)
            
            if distance < BRICK_WIDTH * 2.5:
                brick.alive = False
                self.score += brick.score
                self.create_explosion(brick_center_x, brick_center_y, brick.color_set[0], 10)
                
                if brick.type == BrickType.REWARD:
                    self.powerups.append(PowerUp(
                        brick.x + (brick.width - 30) // 2,
                        brick.y,
                        random.choice(PowerUp.TYPES)
                    ))
                    
    def update(self):
        for star in self.stars:
            star.update()
        self.nebula.update()
        
        if self.game_state == 'transition':
            self.transition.update()
            if self.transition.is_finished():
                self._start_next_level()
            return
            
        if self.game_state != 'playing':
            return
            
        keys = pygame.key.get_pressed()
        mouse_x, _ = pygame.mouse.get_pos()
        
        self.paddle.update(keys, mouse_x)
        self.paddle.update_widen_timer()
        
        if self.has_shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.has_shield = False
        
        if self.can_shoot:
            self.shoot_duration_timer -= 1
            if self.shoot_duration_timer <= 0:
                self.can_shoot = False
        
        if self.can_shoot:
            self.shoot_cooldown_timer -= 1
            if self.shoot_cooldown_timer <= 0:
                if keys[pygame.K_SPACE]:
                    self.bullets.append(Bullet(
                        self.paddle.x + self.paddle.width // 2 - 2,
                        self.paddle.y
                    ))
                    self.shoot_cooldown_timer = self.shoot_cooldown
                    
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.alive:
                self.bullets.remove(bullet)
                
        for ball in self.balls[:]:
            ball.update(self.paddle)
            
        for brick in self.bricks:
            brick.update()
            
        for powerup in self.powerups[:]:
            powerup.update()
            if not powerup.alive:
                self.powerups.remove(powerup)
                
        for p in self.explosion_particles[:]:
            p.update()
            if not p.is_alive():
                self.explosion_particles.remove(p)
                
        self._check_collisions()
        self._check_game_state()
        
    def _check_collisions(self):
        paddle_rect = self.paddle.get_rect()
        
        for ball in self.balls[:]:
            if ball.attached:
                continue
                
            ball_rect = ball.get_rect()
            
            if ball_rect.colliderect(paddle_rect):
                hit_x = ball.x - self.paddle.x
                ratio = hit_x / self.paddle.width
                angle = (ratio - 0.5) * math.pi * 0.7
                angle = -math.pi / 2 + angle
                
                ball.vx = ball.speed * math.cos(angle)
                ball.vy = ball.speed * math.sin(angle)
                ball.y = self.paddle.y - ball.radius - 1
                
        for ball in self.balls[:]:
            if ball.attached:
                continue
                
            ball_rect = ball.get_rect()
            
            for brick in self.bricks[:]:
                if not brick.alive:
                    continue
                    
                if ball_rect.colliderect(brick.get_rect()):
                    was_destroyed = brick.hit()
                    
                    if brick.type == BrickType.EXPLOSIVE and was_destroyed:
                        self._create_explosive_chain(brick)
                        
                    if was_destroyed:
                        self.score += brick.score
                        self.create_explosion(
                            brick.x + brick.width//2,
                            brick.y + brick.height//2,
                            brick.color_set[0]
                        )
                        
                        if brick.type == BrickType.REWARD:
                            self.powerups.append(PowerUp(
                                brick.x + (brick.width - 30) // 2,
                                brick.y,
                                random.choice(PowerUp.TYPES)
                            ))
                        elif random.random() < 0.1:
                            self.powerups.append(PowerUp(
                                brick.x + (brick.width - 30) // 2,
                                brick.y
                            ))
                            
                    if brick.type != BrickType.STEEL:
                        overlap_left = ball_rect.right - brick.x
                        overlap_right = brick.x + brick.width - ball_rect.left
                        overlap_top = ball_rect.bottom - brick.y
                        overlap_bottom = brick.y + brick.height - ball_rect.top
                        
                        min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
                        
                        if min_overlap == overlap_top or min_overlap == overlap_bottom:
                            ball.vy = -ball.vy
                        else:
                            ball.vx = -ball.vx
                            
        for bullet in self.bullets[:]:
            if not bullet.alive:
                continue
                
            bullet_rect = bullet.get_rect()
            
            for brick in self.bricks[:]:
                if not brick.alive:
                    continue
                    
                if bullet_rect.colliderect(brick.get_rect()):
                    was_destroyed = brick.hit()
                    bullet.alive = False
                    
                    if brick.type == BrickType.EXPLOSIVE and was_destroyed:
                        self._create_explosive_chain(brick)
                        
                    if was_destroyed:
                        self.score += brick.score
                        self.create_explosion(
                            brick.x + brick.width//2,
                            brick.y + brick.height//2,
                            brick.color_set[0]
                        )
                        
                        if brick.type == BrickType.REWARD:
                            self.powerups.append(PowerUp(
                                brick.x + (brick.width - 30) // 2,
                                brick.y,
                                random.choice(PowerUp.TYPES)
                            ))
                        elif random.random() < 0.1:
                            self.powerups.append(PowerUp(
                                brick.x + (brick.width - 30) // 2,
                                brick.y
                            ))
                            
        for powerup in self.powerups[:]:
            if not powerup.alive:
                continue
                
            if powerup.get_rect().colliderect(paddle_rect):
                powerup.alive = False
                self._apply_powerup(powerup.type)
                
    def _apply_powerup(self, p_type):
        paddle_center_x = self.paddle.x + self.paddle.width // 2
        paddle_center_y = self.paddle.y + self.paddle.height // 2
        
        if p_type == 'widen':
            self.paddle.widen(duration=600)
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (0, 255, 100))
            
        elif p_type == 'multiball':
            active_balls = [b for b in self.balls if not b.attached]
            
            if active_balls:
                new_balls = []
                for ball in active_balls:
                    for i in range(2):
                        new_ball = Ball()
                        new_ball.x = ball.x
                        new_ball.y = ball.y
                        angle_offset = random.uniform(-math.pi / 6, math.pi / 6)
                        current_angle = math.atan2(ball.vy, ball.vx)
                        new_angle = current_angle + angle_offset
                        new_ball.vx = ball.speed * math.cos(new_angle)
                        new_ball.vy = ball.speed * math.sin(new_angle)
                        new_ball.speed = ball.speed
                        new_ball.attached = False
                        new_balls.append(new_ball)
                self.balls.extend(new_balls)
            else:
                if not self.balls:
                    self.balls = [Ball()]
                    self.balls[0].x = self.paddle.x + self.paddle.width // 2
                    self.balls[0].y = self.paddle.y - self.balls[0].radius - 5
                
                base_x = self.paddle.x + self.paddle.width // 2
                base_y = self.paddle.y - BALL_RADIUS - 5
                base_speed = 5.0
                
                self.balls = []
                
                angles = [-math.pi / 3, -math.pi / 2, -2 * math.pi / 3]
                for angle in angles:
                    new_ball = Ball()
                    new_ball.x = base_x
                    new_ball.y = base_y
                    new_ball.vx = base_speed * math.cos(angle)
                    new_ball.vy = base_speed * math.sin(angle)
                    new_ball.speed = base_speed
                    new_ball.attached = False
                    self.balls.append(new_ball)
            
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (255, 200, 0))
            
        elif p_type == 'bullet':
            self.can_shoot = True
            self.shoot_duration_timer = 600
            self.shoot_cooldown_timer = 0
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (255, 50, 50))
            
        elif p_type == 'life':
            self.lives = min(5, self.lives + 1)
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (255, 100, 200))
            
        elif p_type == 'shield':
            self.has_shield = True
            self.shield_timer = 600
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (100, 200, 255))
            
    def _create_powerup_effect(self, x, y, color):
        for _ in range(20):
            particle = Particle(x, y, color)
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            particle.vx = math.cos(angle) * speed
            particle.vy = math.sin(angle) * speed
            particle.size = random.uniform(3, 8)
            particle.life = random.randint(30, 60)
            particle.max_life = particle.life
            particle.gravity = 0.05
            self.explosion_particles.append(particle)
            
    def _check_game_state(self):
        for ball in self.balls[:]:
            if ball.y > SCREEN_HEIGHT + 50 and not ball.attached:
                if self.has_shield:
                    self.has_shield = False
                    new_ball = Ball()
                    new_ball.attached = True
                    self.balls.append(new_ball)
                self.balls.remove(ball)
                
        if len(self.balls) == 0 or all(b.attached for b in self.balls):
            if len(self.balls) == 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_state = 'game_over'
                else:
                    self.reset_balls()
                    self.paddle.x = (SCREEN_WIDTH - self.paddle.width) // 2
                    
        if all(not brick.alive for brick in self.bricks):
            self.next_level()
            
    def draw(self, screen):
        screen.fill((5, 5, 20))
        
        self.nebula.draw(screen)
        
        for star in self.stars:
            star.draw(screen)
            
        if self.game_state == 'transition':
            self.transition.draw(screen)
            pygame.display.flip()
            return
            
        for p in self.explosion_particles:
            p.draw(screen)
            
        for brick in self.bricks:
            brick.draw(screen)
            
        for powerup in self.powerups:
            powerup.draw(screen)
            
        for bullet in self.bullets:
            bullet.draw(screen)
            
        if self.has_shield:
            shield_surface = pygame.Surface((SCREEN_WIDTH, 100), pygame.SRCALPHA)
            pygame.draw.rect(shield_surface, (100, 200, 255, 50), 
                           (0, 0, SCREEN_WIDTH, 100))
            screen.blit(shield_surface, (0, SCREEN_HEIGHT - 100))
            
        self.paddle.draw(screen)
        
        for ball in self.balls:
            ball.draw(screen)
            
        self._draw_ui(screen)
        self.editor.draw(screen)
        
        if self.game_state == 'menu':
            self._draw_menu(screen)
        elif self.game_state == 'paused':
            self._draw_paused(screen)
        elif self.game_state == 'game_over':
            self._draw_game_over(screen)
        elif self.game_state == 'win':
            self._draw_win(screen)
            
    def _draw_ui(self, screen):
        score_text = font_medium.render(f"得分: {self.score}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH - 150, 20))
        
        level_text = font_medium.render(f"关卡: {self.level}", True, WHITE)
        screen.blit(level_text, (SCREEN_WIDTH - 150, 50))
        
        for i in range(self.lives):
            life_x = 30 + i * 35
            life_y = 25
            pygame.draw.polygon(screen, (100, 200, 255), [
                (life_x, life_y + 10),
                (life_x + 15, life_y),
                (life_x + 15, life_y + 10),
                (life_x + 15, life_y + 10),
            ])
            pygame.draw.rect(screen, (80, 150, 200), (life_x, life_y + 10, 15, 8))
            pygame.draw.circle(screen, (255, 150, 0), (life_x + 7, life_y + 20), 3)
            
    def _draw_menu(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        title = font_large.render("🚀 太空打砖块 🚀", True, (100, 200, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(title, title_rect)
        
        subtitle = font_medium.render("按 空格键 或 点击 开始游戏", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(subtitle, subtitle_rect)
        
        controls = font_small.render("控制: 鼠标/方向键 移动 | 空格 发射球", True, GRAY)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 - 30))
        screen.blit(controls, controls_rect)
        
        editor_info = font_small.render("按 E 进入关卡编辑器", True, (150, 200, 255))
        editor_info_rect = editor_info.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 20))
        screen.blit(editor_info, editor_info_rect)
        
    def _draw_paused(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        text = font_large.render("游戏暂停", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(text, text_rect)
        
        text2 = font_medium.render("按 P 继续", True, GRAY)
        text2_rect = text2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(text2, text2_rect)
        
    def _draw_game_over(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        text = font_large.render("游戏结束", True, (255, 100, 100))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(text, text_rect)
        
        score_text = font_medium.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(score_text, score_rect)
        
        level_text = font_medium.render(f"到达关卡: {self.level}", True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
        screen.blit(level_text, level_rect)
        
        restart = font_medium.render("按 空格键 重新开始", True, GRAY)
        restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        screen.blit(restart, restart_rect)
        
    def _draw_win(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        text = font_large.render("🎉 恭喜通关! 🎉", True, (100, 255, 150))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(text, text_rect)
        
        score_text = font_medium.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(score_text, score_rect)
        
        restart = font_medium.render("按 空格键 重新开始", True, GRAY)
        restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        screen.blit(restart, restart_rect)
        
    def handle_event(self, event):
        if self.editor.active:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    self.editor.toggle()
                elif event.key == pygame.K_TAB:
                    self.editor.cycle_brick_type()
                elif event.key == pygame.K_1:
                    self.editor.selected_hits = 1
                elif event.key == pygame.K_2:
                    self.editor.selected_hits = 2
                elif event.key == pygame.K_3:
                    self.editor.selected_hits = 3
                elif event.key == pygame.K_s:
                    filepath = self.editor.save_level()
                    print(f"关卡已保存到: {filepath}")
                elif event.key == pygame.K_l:
                    if self.editor.load_level(self.editor.current_level):
                        print(f"关卡 {self.editor.current_level} 已加载")
                elif event.key == pygame.K_PAGEUP:
                    self.editor.current_level = min(99, self.editor.current_level + 1)
                elif event.key == pygame.K_PAGEDOWN:
                    self.editor.current_level = max(1, self.editor.current_level - 1)
                elif event.key == pygame.K_ESCAPE:
                    return False
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    row, col = self.editor.get_grid_pos(event.pos[0], event.pos[1])
                    if row is not None and col is not None:
                        self.editor.place_brick(row, col)
                        
            elif event.type == pygame.QUIT:
                return False
                
            return True
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.game_state == 'menu':
                    self.game_state = 'playing'
                elif self.game_state == 'game_over':
                    self.__init__()
                    self.game_state = 'playing'
                elif self.game_state == 'win':
                    self.__init__()
                    self.game_state = 'playing'
                elif self.game_state == 'playing':
                    for ball in self.balls:
                        ball.launch()
                        
            elif event.key == pygame.K_p:
                if self.game_state == 'playing':
                    self.game_state = 'paused'
                elif self.game_state == 'paused':
                    self.game_state = 'playing'
                    
            elif event.key == pygame.K_e:
                self.editor.toggle()
                
            elif event.key == pygame.K_ESCAPE:
                return False
                
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.game_state == 'menu':
                self.game_state = 'playing'
            elif self.game_state == 'playing':
                for ball in self.balls:
                    ball.launch()
                    
        elif event.type == pygame.QUIT:
            return False
            
        return True


def main():
    clock = pygame.time.Clock()
    game = Game()
    
    running = True
    while running:
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False
                
        game.update()
        game.draw(screen)
        pygame.display.flip()
        
        clock.tick(60)
        
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()