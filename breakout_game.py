import pygame
import random
import math
import sys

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
BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_PADDING = 5
BRICK_OFFSET_X = (SCREEN_WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING))) // 2
BRICK_OFFSET_Y = 80

# 字体
try:
    font_large = pygame.font.SysFont("Microsoft YaHei", 36, bold=True)
    font_medium = pygame.font.SysFont("Microsoft YaHei", 24, bold=True)
    font_small = pygame.font.SysFont("Microsoft YaHei", 18)
except:
    font_large = pygame.font.SysFont("arial", 36, bold=True)
    font_medium = pygame.font.SysFont("arial", 24, bold=True)
    font_small = pygame.font.SysFont("arial", 18)


class Star:
    """星空背景中的星星"""
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-SCREEN_HEIGHT, SCREEN_HEIGHT)
        self.size = random.uniform(0.5, 2.5)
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
        pygame.draw.circle(screen, (twinkle, twinkle, twinkle), (int(self.x), int(self.y)), int(self.size))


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
        # 键盘控制
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
            self.direction = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
            self.direction = 1
        else:
            self.direction = 0
            
        # 鼠标控制
        if pygame.mouse.get_focused():
            target_x = mouse_x - self.width // 2
            diff = target_x - self.x
            if abs(diff) > 2:
                self.x += diff * 0.15
                self.direction = 1 if diff > 0 else (-1 if diff < 0 else 0)
                
        # 边界检查
        if self.x < 0:
            self.x = 0
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
            
        # 更新尾焰粒子
        self._update_flame()
        
    def widen(self, duration=600):
        if not self.is_widened:
            old_width = self.width
            self.width = self.original_width * 1.8
            # 调整位置以保持中心不变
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
            # 调整位置以保持中心不变
            width_diff = self.width - old_width
            self.x -= width_diff / 2
            self.is_widened = False
            if hasattr(self, 'widen_timer'):
                del self.widen_timer
        
    def _update_flame(self):
        # 生成尾焰粒子
        if random.random() < 0.6:
            base_x = self.x + self.width // 2
            base_y = self.y + self.height
            
            # 左右两个引擎
            for offset_x in [-15, 15]:
                px = base_x + offset_x + random.randint(-5, 5)
                py = base_y + random.randint(0, 5)
                
                # 尾焰方向根据移动方向调整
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
                
        # 更新粒子
        for p in self.flame_particles[:]:
            p.update()
            if not p.is_alive():
                self.flame_particles.remove(p)
                
    def draw(self, screen):
        # 绘制尾焰粒子
        for p in self.flame_particles:
            p.draw(screen)
            
        # 绘制飞船主体
        self._draw_spaceship(screen)
        
    def _draw_spaceship(self, screen):
        x = int(self.x)
        y = int(self.y)
        w = int(self.width)
        h = int(self.height)
        
        # 发光效果
        glow_surface = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surface, (100, 200, 255, 30), (10, 10, w, h + 10))
        screen.blit(glow_surface, (x - 10, y - 10))
        
        # 主体 - 科幻飞船造型
        body_color = (50, 80, 120)
        highlight_color = (80, 150, 200)
        dark_color = (30, 50, 80)
        
        # 底部机身
        pygame.draw.rect(screen, body_color, (x, y + 5, w, h - 5), border_radius=3)
        pygame.draw.rect(screen, highlight_color, (x + 2, y + 6, w - 4, 3))
        
        # 顶部驾驶舱
        cockpit_x = x + w // 2 - 20
        cockpit_y = y - 8
        pygame.draw.ellipse(screen, highlight_color, (cockpit_x, cockpit_y, 40, 15))
        pygame.draw.ellipse(screen, (150, 220, 255), (cockpit_x + 5, cockpit_y + 3, 30, 9))
        pygame.draw.ellipse(screen, (200, 240, 255), (cockpit_x + 8, cockpit_y + 5, 10, 5))
        
        # 左右机翼
        wing_width = 15
        # 左翼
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
        
        # 右翼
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
        
        # 装饰线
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
            
            # 边界碰撞
            if self.x - self.radius < 0:
                self.x = self.radius
                self.vx = abs(self.vx)
            if self.x + self.radius > SCREEN_WIDTH:
                self.x = SCREEN_WIDTH - self.radius
                self.vx = -abs(self.vx)
            if self.y - self.radius < 0:
                self.y = self.radius
                self.vy = abs(self.vy)
                
        # 更新拖尾粒子
        self._update_trail()
        
    def _update_trail(self):
        # 生成拖尾粒子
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
                
        # 更新粒子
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
        # 绘制拖尾粒子
        for p in self.trail_particles:
            p.draw(screen)
            
        # 绘制篮球
        self._draw_basketball(screen)
        
    def _draw_basketball(self, screen):
        x = int(self.x)
        y = int(self.y)
        r = self.radius
        
        # 外层发光效果
        for i in range(3, 0, -1):
            glow_r = r + i * 4
            alpha = 60 // i
            glow_surface = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (255, 150, 50, alpha), (glow_r, glow_r), glow_r)
            screen.blit(glow_surface, (x - glow_r, y - glow_r))
            
        # 篮球主体 - 橙色渐变
        temp_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        
        # 主体颜色
        basketball_orange = (255, 120, 0)
        basketball_dark = (200, 80, 0)
        basketball_light = (255, 180, 50)
        
        # 绘制圆形主体
        pygame.draw.circle(temp_surface, basketball_orange, (r, r), r)
        
        # 高光
        pygame.draw.circle(temp_surface, basketball_light, (r - r//3, r - r//3), r//4)
        
        # 篮球线条
        line_color = (180, 60, 0)
        line_width = max(1, r // 8)
        
        # 中心线
        pygame.draw.line(temp_surface, line_color, (r, 0), (r, r * 2), line_width)
        pygame.draw.line(temp_surface, line_color, (0, r), (r * 2, r), line_width)
        
        # 曲线（简化）
        pygame.draw.arc(temp_surface, line_color, (r//3, 0, r*4//3, r*2), -math.pi/2, math.pi/2, line_width)
        pygame.draw.arc(temp_surface, line_color, (r//3, 0, r*4//3, r*2), math.pi/2, -math.pi/2, line_width)
        
        screen.blit(temp_surface, (x - r, y - r))
        
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)


class Brick:
    """外星陨石/能量晶体砖块"""
    
    COLORS = [
        [(255, 50, 100), (200, 0, 50), (255, 100, 150)],    # 红色
        [(255, 150, 50), (200, 100, 0), (255, 200, 100)],    # 橙色
        [(255, 255, 50), (200, 200, 0), (255, 255, 150)],    # 黄色
        [(50, 255, 100), (0, 200, 50), (150, 255, 180)],     # 绿色
        [(50, 200, 255), (0, 150, 200), (150, 230, 255)],    # 青色
        [(200, 100, 255), (150, 50, 200), (230, 180, 255)],  # 紫色
    ]
    
    SCORES = [50, 40, 30, 20, 10, 5]
    
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = BRICK_OFFSET_X + col * (BRICK_WIDTH + BRICK_PADDING)
        self.y = BRICK_OFFSET_Y + row * (BRICK_HEIGHT + BRICK_PADDING)
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT
        self.color_set = self.COLORS[row % len(self.COLORS)]
        self.score = self.SCORES[row % len(self.SCORES)]
        self.alive = True
        self.hit_animation = 0
        self.crystal_phase = random.uniform(0, 2 * math.pi)
        
    def update(self):
        self.crystal_phase += 0.03
        if self.hit_animation > 0:
            self.hit_animation -= 1
            
    def hit(self):
        self.hit_animation = 10
        
    def draw(self, screen):
        if not self.alive:
            return
            
        x = int(self.x)
        y = int(self.y)
        w = self.width
        h = self.height
        
        # 击中动画
        if self.hit_animation > 0:
            shake = random.randint(-2, 2)
            x += shake
            y += shake
            
        # 发光效果
        glow_intensity = int(100 * (0.5 + 0.5 * math.sin(self.crystal_phase)))
        glow_surface = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color_set[0], glow_intensity), 
                        (5, 5, w, h), border_radius=8)
        screen.blit(glow_surface, (x - 5, y - 5))
        
        # 能量晶体/陨石主体
        temp_surface = pygame.Surface((w, h), pygame.SRCALPHA)
        
        # 主体
        pygame.draw.rect(temp_surface, self.color_set[1], (0, 0, w, h), border_radius=6)
        
        # 高光边框
        pygame.draw.rect(temp_surface, self.color_set[0], (0, 0, w, h), 2, border_radius=6)
        
        # 内部晶体结构
        points = [
            (w//2, 3),
            (w - 5, h//2),
            (w//2, h - 3),
            (5, h//2)
        ]
        pygame.draw.polygon(temp_surface, self.color_set[2], points)
        
        # 中心亮点
        center_brightness = int(255 * (0.7 + 0.3 * math.sin(self.crystal_phase)))
        pygame.draw.circle(temp_surface, (*self.color_set[2][:3], center_brightness), (w//2, h//2), 4)
        
        screen.blit(temp_surface, (x, y))
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class PowerUp:
    """道具"""
    
    TYPES = ['widen', 'multiball', 'bullet']
    COLORS = {
        'widen': (0, 255, 100),
        'multiball': (255, 200, 0),
        'bullet': (255, 50, 50)
    }
    NAMES = {
        'widen': '宽',
        'multiball': '球',
        'bullet': '弹'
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
        
        # 发光效果
        glow_surface = pygame.Surface((self.width + 10, self.height + 10), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color, 80), (5, 5, self.width, self.height), border_radius=8)
        screen.blit(glow_surface, (x - 5, y - 5))
        
        # 主体
        temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(temp_surface, self.color, (0, 0, self.width, self.height), border_radius=6)
        pygame.draw.rect(temp_surface, WHITE, (2, 2, self.width - 4, self.height - 4), 2, border_radius=4)
        
        # 文字
        text = font_small.render(self.NAMES[self.type], True, BLACK)
        text_rect = text.get_rect(center=(self.width//2, self.height//2))
        temp_surface.blit(text, text_rect)
        
        # 旋转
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
        # 发光尾焰
        glow_surface = pygame.Surface((self.width + 8, self.height + 15), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (255, 200, 0, 100), 
                        (4, 8, self.width, self.height + 10), border_radius=2)
        screen.blit(glow_surface, (self.x - 4, self.y - 8))
        
        # 子弹主体
        pygame.draw.rect(screen, (255, 255, 200), 
                        (self.x, self.y, self.width, self.height), border_radius=2)
        pygame.draw.rect(screen, (255, 100, 0), 
                        (self.x, self.y, self.width, self.height), 1, border_radius=2)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Game:
    """游戏主类"""
    
    def __init__(self):
        self.stars = [Star() for _ in range(150)]
        self.paddle = Paddle()
        self.balls = [Ball()]
        self.bricks = []
        self.powerups = []
        self.bullets = []
        self.explosion_particles = []
        
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_state = 'menu'  # menu, playing, paused, game_over, win
        
        self.can_shoot = False
        self.shoot_cooldown = 15
        self.shoot_cooldown_timer = 0
        self.shoot_duration_timer = 0
        
        self._create_bricks()
        
    def _create_bricks(self):
        self.bricks = []
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                self.bricks.append(Brick(row, col))
                
    def reset_balls(self):
        self.balls = [Ball()]
        
    def next_level(self):
        self.level += 1
        self._create_bricks()
        self.reset_balls()
        self.paddle.x = (SCREEN_WIDTH - self.paddle.width) // 2
        
        # 增加球速
        base_speed = 5.0 + self.level * 0.5
        for ball in self.balls:
            ball.speed = base_speed
            
        # 显示关卡提示
        self.game_state = 'playing'
        
    def create_explosion(self, x, y, color):
        for _ in range(15):
            particle = Particle(x, y, color)
            particle.vx = random.uniform(-4, 4)
            particle.vy = random.uniform(-4, 4)
            particle.size = random.uniform(2, 6)
            particle.life = random.randint(20, 40)
            particle.max_life = particle.life
            particle.gravity = 0.1
            self.explosion_particles.append(particle)
            
    def update(self):
        if self.game_state != 'playing':
            # 更新星星背景
            for star in self.stars:
                star.update()
            return
            
        keys = pygame.key.get_pressed()
        mouse_x, _ = pygame.mouse.get_pos()
        
        # 更新星星
        for star in self.stars:
            star.update()
            
        # 更新挡板
        self.paddle.update(keys, mouse_x)
        
        # 更新加宽计时器
        self.paddle.update_widen_timer()
        
        # 更新射击模式计时器
        if self.can_shoot:
            self.shoot_duration_timer -= 1
            if self.shoot_duration_timer <= 0:
                self.can_shoot = False
        
        # 射击
        if self.can_shoot:
            self.shoot_cooldown_timer -= 1
            if self.shoot_cooldown_timer <= 0:
                if keys[pygame.K_SPACE]:
                    self.bullets.append(Bullet(
                        self.paddle.x + self.paddle.width // 2 - 2,
                        self.paddle.y
                    ))
                    self.shoot_cooldown_timer = self.shoot_cooldown
                    
        # 更新子弹
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.alive:
                self.bullets.remove(bullet)
                
        # 更新球
        for ball in self.balls[:]:
            ball.update(self.paddle)
            
        # 更新砖块
        for brick in self.bricks:
            brick.update()
            
        # 更新道具
        for powerup in self.powerups[:]:
            powerup.update()
            if not powerup.alive:
                self.powerups.remove(powerup)
                
        # 更新爆炸粒子
        for p in self.explosion_particles[:]:
            p.update()
            if not p.is_alive():
                self.explosion_particles.remove(p)
                
        # 碰撞检测
        self._check_collisions()
        
        # 检查游戏状态
        self._check_game_state()
        
    def _check_collisions(self):
        paddle_rect = self.paddle.get_rect()
        
        # 球与挡板碰撞
        for ball in self.balls[:]:
            if ball.attached:
                continue
                
            ball_rect = ball.get_rect()
            
            if ball_rect.colliderect(paddle_rect):
                # 计算反弹角度
                hit_x = ball.x - self.paddle.x
                ratio = hit_x / self.paddle.width
                angle = (ratio - 0.5) * math.pi * 0.7
                angle = -math.pi / 2 + angle
                
                ball.vx = ball.speed * math.cos(angle)
                ball.vy = ball.speed * math.sin(angle)
                ball.y = self.paddle.y - ball.radius - 1
                
        # 球与砖块碰撞
        for ball in self.balls[:]:
            if ball.attached:
                continue
                
            ball_rect = ball.get_rect()
            
            for brick in self.bricks[:]:
                if not brick.alive:
                    continue
                    
                if ball_rect.colliderect(brick.get_rect()):
                    brick.alive = False
                    brick.hit()
                    self.score += brick.score
                    
                    # 创建爆炸效果
                    self.create_explosion(
                        brick.x + brick.width//2,
                        brick.y + brick.height//2,
                        brick.color_set[0]
                    )
                    
                    # 反弹
                    overlap_left = ball_rect.right - brick.x
                    overlap_right = brick.x + brick.width - ball_rect.left
                    overlap_top = ball_rect.bottom - brick.y
                    overlap_bottom = brick.y + brick.height - ball_rect.top
                    
                    min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
                    
                    if min_overlap == overlap_top or min_overlap == overlap_bottom:
                        ball.vy = -ball.vy
                    else:
                        ball.vx = -ball.vx
                        
                    # 随机掉落道具
                    if random.random() < 0.15:
                        self.powerups.append(PowerUp(
                            brick.x + (brick.width - 30) // 2,
                            brick.y
                        ))
                        
        # 子弹与砖块碰撞
        for bullet in self.bullets[:]:
            if not bullet.alive:
                continue
                
            bullet_rect = bullet.get_rect()
            
            for brick in self.bricks[:]:
                if not brick.alive:
                    continue
                    
                if bullet_rect.colliderect(brick.get_rect()):
                    brick.alive = False
                    bullet.alive = False
                    self.score += brick.score
                    
                    # 创建爆炸效果
                    self.create_explosion(
                        brick.x + brick.width//2,
                        brick.y + brick.height//2,
                        brick.color_set[0]
                    )
                    
                    # 随机掉落道具
                    if random.random() < 0.15:
                        self.powerups.append(PowerUp(
                            brick.x + (brick.width - 30) // 2,
                            brick.y
                        ))
                        
        # 道具与挡板碰撞
        for powerup in self.powerups[:]:
            if not powerup.alive:
                continue
                
            if powerup.get_rect().colliderect(paddle_rect):
                powerup.alive = False
                self._apply_powerup(powerup.type)
                
    def _apply_powerup(self, p_type):
        # 获取挡板位置用于视觉反馈
        paddle_center_x = self.paddle.x + self.paddle.width // 2
        paddle_center_y = self.paddle.y + self.paddle.height // 2
        
        if p_type == 'widen':
            self.paddle.widen(duration=600)
            # 添加加宽的视觉反馈（绿色粒子）
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (0, 255, 100))
            
        elif p_type == 'multiball':
            # 检查是否有已发射的球
            active_balls = [b for b in self.balls if not b.attached]
            
            if active_balls:
                # 从现有的活动球复制
                new_balls = []
                for ball in active_balls:
                    # 创建2个新球，角度略有不同
                    for i in range(2):
                        new_ball = Ball()
                        new_ball.x = ball.x
                        new_ball.y = ball.y
                        # 随机角度偏移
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
                # 如果没有活动的球，从挡板创建多个球
                # 先确保至少有一个球
                if not self.balls:
                    self.balls = [Ball()]
                    self.balls[0].x = self.paddle.x + self.paddle.width // 2
                    self.balls[0].y = self.paddle.y - self.balls[0].radius - 5
                
                # 从挡板位置创建多个球，不同角度
                base_x = self.paddle.x + self.paddle.width // 2
                base_y = self.paddle.y - BALL_RADIUS - 5
                base_speed = 5.0
                
                # 清除现有的 attached 球
                self.balls = []
                
                # 创建3个不同角度的球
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
            
            # 添加多球的视觉反馈（黄色粒子）
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (255, 200, 0))
            
        elif p_type == 'bullet':
            self.can_shoot = True
            self.shoot_duration_timer = 600  # 10秒持续时间
            self.shoot_cooldown_timer = 0
            # 添加子弹的视觉反馈（红色粒子）
            self._create_powerup_effect(paddle_center_x, paddle_center_y, (255, 50, 50))
            
    def _create_powerup_effect(self, x, y, color):
        # 创建道具拾取的粒子特效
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
        # 检查球是否掉落
        for ball in self.balls[:]:
            if ball.y > SCREEN_HEIGHT + 50 and not ball.attached:
                self.balls.remove(ball)
                
        # 如果没有活动的球
        if len(self.balls) == 0 or all(b.attached for b in self.balls):
            if len(self.balls) == 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_state = 'game_over'
                else:
                    self.reset_balls()
                    self.paddle.x = (SCREEN_WIDTH - self.paddle.width) // 2
                    
        # 检查是否清关
        if all(not brick.alive for brick in self.bricks):
            self.next_level()
            
    def draw(self, screen):
        # 背景
        screen.fill((5, 5, 20))
        
        # 绘制星星
        for star in self.stars:
            star.draw(screen)
            
        # 绘制爆炸粒子
        for p in self.explosion_particles:
            p.draw(screen)
            
        # 绘制砖块
        for brick in self.bricks:
            brick.draw(screen)
            
        # 绘制道具
        for powerup in self.powerups:
            powerup.draw(screen)
            
        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(screen)
            
        # 绘制挡板
        self.paddle.draw(screen)
        
        # 绘制球
        for ball in self.balls:
            ball.draw(screen)
            
        # 绘制UI
        self._draw_ui(screen)
        
        # 绘制游戏状态界面
        if self.game_state == 'menu':
            self._draw_menu(screen)
        elif self.game_state == 'paused':
            self._draw_paused(screen)
        elif self.game_state == 'game_over':
            self._draw_game_over(screen)
            
    def _draw_ui(self, screen):
        # 得分
        score_text = font_medium.render(f"得分: {self.score}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH - 150, 20))
        
        # 关卡
        level_text = font_medium.render(f"关卡: {self.level}", True, WHITE)
        screen.blit(level_text, (SCREEN_WIDTH - 150, 50))
        
        # 生命值（飞船图标）
        for i in range(self.lives):
            life_x = 30 + i * 35
            life_y = 25
            # 绘制简化飞船图标
            pygame.draw.polygon(screen, (100, 200, 255), [
                (life_x, life_y + 10),
                (life_x + 15, life_y),
                (life_x + 15, life_y + 10),
                (life_x + 15, life_y + 10),
            ])
            pygame.draw.rect(screen, (80, 150, 200), (life_x, life_y + 10, 15, 8))
            # 引擎光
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
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        screen.blit(controls, controls_rect)
        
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
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.game_state == 'menu':
                    self.game_state = 'playing'
                elif self.game_state == 'game_over':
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
        # 事件处理
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False
                
        # 更新游戏
        game.update()
        
        # 绘制
        game.draw(screen)
        
        # 刷新屏幕
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(60)
        
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
