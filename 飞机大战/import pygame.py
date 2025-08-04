import pygame
import random
import sys
import math
from pygame.locals import *

# 初始化pygame
pygame.init()

# 游戏窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Python飞机大战")

# 颜色定义
BACKGROUND = (5, 5, 25)
PLAYER_COLOR = (0, 200, 255)
ENEMY_COLOR = (255, 50, 50)
BULLET_COLOR = (255, 255, 0)
EXPLOSION_COLORS = [(255, 165, 0), (255, 255, 0), (255, 0, 0)]
UI_COLOR = (0, 200, 100)
STAR_COLORS = [(200, 200, 255), (180, 180, 255), (160, 160, 255)]

# 玩家飞机类
class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 100
        self.speed = 5
        self.health = 100
        self.shoot_cooldown = 0
        self.score = 0
        self.lives = 3
        self.invincible = 0  # 无敌时间
    
    def draw(self):
        # 绘制飞机主体
        pygame.draw.polygon(screen, PLAYER_COLOR, [
            (self.x, self.y - self.height//2),
            (self.x - self.width//2, self.y + self.height//2),
            (self.x + self.width//2, self.y + self.height//2)
        ])
        
        # 绘制飞机细节
        pygame.draw.circle(screen, (200, 230, 255), (self.x, self.y), 10)
        pygame.draw.rect(screen, (100, 180, 255), 
                        (self.x - self.width//4, self.y + self.height//4, 
                         self.width//2, self.height//4))
    
    def move(self, dx, dy):
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # 边界检查
        if new_x - self.width//2 > 0 and new_x + self.width//2 < SCREEN_WIDTH:
            self.x = new_x
        if new_y - self.height//2 > 0 and new_y + self.height//2 < SCREEN_HEIGHT:
            self.y = new_y
    
    def shoot(self):
        if self.shoot_cooldown == 0:
            bullets.append(Bullet(self.x, self.y - self.height//2, -10))
            self.shoot_cooldown = 10
    
    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.invincible > 0:
            self.invincible -= 1
    
    def take_damage(self, damage):
        if self.invincible == 0:
            self.health -= damage
            self.invincible = 60  # 1秒无敌时间
            if self.health <= 0:
                self.lives -= 1
                self.health = 100
                return True
        return False

# 敌机类
class Enemy:
    def __init__(self):
        self.width = random.randint(30, 50)
        self.height = random.randint(30, 50)
        self.x = random.randint(self.width//2, SCREEN_WIDTH - self.width//2)
        self.y = -self.height
        self.speed = random.uniform(1.5, 3.5)
        self.health = 1
        self.color = (
            random.randint(200, 255),
            random.randint(50, 100),
            random.randint(50, 100)
        )
    
    def draw(self):
        pygame.draw.rect(screen, self.color, 
                        (self.x - self.width//2, self.y - self.height//2, 
                         self.width, self.height), 0, 7)
        pygame.draw.circle(screen, (255, 150, 150), 
                          (self.x, self.y - self.height//4), self.width//4)
    
    def update(self):
        self.y += self.speed
        return self.y > SCREEN_HEIGHT + self.height
    
    def hit_by_bullet(self, bullet):
        return (abs(self.x - bullet.x) < (self.width + bullet.size)/2 and
                abs(self.y - bullet.y) < (self.height + bullet.size)/2)

# 子弹类
class Bullet:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.speed = speed
        self.size = 5
    
    def draw(self):
        pygame.draw.circle(screen, BULLET_COLOR, (self.x, self.y), self.size)
        pygame.draw.circle(screen, (255, 255, 200), (self.x, self.y), self.size-2)
    
    def update(self):
        self.y += self.speed
        return self.y < 0 or self.y > SCREEN_HEIGHT

# 爆炸效果类
class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 5
        self.max_radius = 30
        self.growth_rate = 1.5
    
    def draw(self):
        pygame.draw.circle(screen, random.choice(EXPLOSION_COLORS), 
                          (self.x, self.y), self.radius)
    
    def update(self):
        self.radius += self.growth_rate
        return self.radius > self.max_radius

# 星星背景类
class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.uniform(0.5, 2.5)
        self.speed = random.uniform(0.2, 0.8)
        self.color = random.choice(STAR_COLORS)
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.size)
    
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)

# 游戏对象初始化
player = Player()
enemies = []
bullets = []
explosions = []
stars = [Star() for _ in range(100)]

# 游戏状态
game_over = False
game_paused = False
spawn_timer = 0
font = pygame.font.SysFont(None, 36)
title_font = pygame.font.SysFont(None, 72)

# 主游戏循环
clock = pygame.time.Clock()
while True:
    # 事件处理
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                pygame.quit()
                sys.exit()
            
            if event.key == K_p:
                game_paused = not game_paused
            
            if game_over and event.key == K_r:
                # 重置游戏
                player = Player()
                enemies = []
                bullets = []
                explosions = []
                game_over = False
    
    if game_over or game_paused:
        # 显示暂停或游戏结束界面
        screen.fill((0, 0, 20))
        
        # 绘制星星
        for star in stars:
            star.draw()
        
        if game_over:
            title = title_font.render("游戏结束", True, (255, 50, 50))
            score_text = font.render(f"最终得分: {player.score}", True, UI_COLOR)
            restart_text = font.render("按 R 键重新开始", True, UI_COLOR)
            screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 100))
            screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2))
            screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 60))
        else:
            title = title_font.render("游戏暂停", True, UI_COLOR)
            continue_text = font.render("按 P 键继续游戏", True, UI_COLOR)
            screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 50))
            screen.blit(continue_text, (SCREEN_WIDTH//2 - continue_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
        
        pygame.display.flip()
        clock.tick(60)
        continue
    
    # 玩家控制
    keys = pygame.key.get_pressed()
    dx, dy = 0, 0
    if keys[K_LEFT] or keys[K_a]:
        dx = -1
    if keys[K_RIGHT] or keys[K_d]:
        dx = 1
    if keys[K_UP] or keys[K_w]:
        dy = -1
    if keys[K_DOWN] or keys[K_s]:
        dy = 1
    player.move(dx, dy)
    
    if keys[K_SPACE]:
        player.shoot()
    
    # 更新玩家
    player.update()
    
    # 生成敌机
    spawn_timer += 1
    if spawn_timer >= 30:  # 每半秒生成一个敌机
        enemies.append(Enemy())
        spawn_timer = 0
    
    # 更新敌机
    for enemy in enemies[:]:
        if enemy.update():
            enemies.remove(enemy)
    
    # 更新子弹
    for bullet in bullets[:]:
        if bullet.update():
            bullets.remove(bullet)
    
    # 更新爆炸效果
    for explosion in explosions[:]:
        if explosion.update():
            explosions.remove(explosion)
    
    # 更新星星
    for star in stars:
        star.update()
    
    # 碰撞检测
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if enemy.hit_by_bullet(bullet):
                explosions.append(Explosion(enemy.x, enemy.y))
                player.score += 10
                enemies.remove(enemy)
                if bullet in bullets:
                    bullets.remove(bullet)
                break
    
    # 玩家与敌机碰撞
    for enemy in enemies[:]:
        if (abs(player.x - enemy.x) < (player.width/2 + enemy.width/2) and
            abs(player.y - enemy.y) < (player.height/2 + enemy.height/2)):
            if player.take_damage(20):
                explosions.append(Explosion(player.x, player.y))
            enemies.remove(enemy)
    
    # 检查游戏结束
    if player.lives <= 0:
        game_over = True
    
    # 绘制游戏画面
    screen.fill(BACKGROUND)
    
    # 绘制星星背景
    for star in stars:
        star.draw()
    
    # 绘制玩家
    if player.invincible == 0 or player.invincible % 6 < 3:  # 闪烁效果
        player.draw()
    
    # 绘制敌机
    for enemy in enemies:
        enemy.draw()
    
    # 绘制子弹
    for bullet in bullets:
        bullet.draw()
    
    # 绘制爆炸效果
    for explosion in explosions:
        explosion.draw()
    
    # 绘制UI
    # 分数
    score_text = font.render(f"分数: {player.score}", True, UI_COLOR)
    screen.blit(score_text, (20, 20))
    
    # 生命值
    health_text = font.render(f"生命值: {player.health}%", True, UI_COLOR)
    screen.blit(health_text, (20, 60))
    
    # 生命数
    lives_text = font.render(f"生命: {player.lives}", True, UI_COLOR)
    screen.blit(lives_text, (20, 100))
    
    # 绘制生命条
    pygame.draw.rect(screen, (100, 100, 100), (150, 65, 200, 20))
    pygame.draw.rect(screen, (0, 200, 0), (150, 65, player.health * 2, 20))
    
    # 绘制生命图标
    for i in range(player.lives):
        pygame.draw.polygon(screen, PLAYER_COLOR, [
            (170 + i * 30, 110),
            (160 + i * 30, 125),
            (180 + i * 30, 125)
        ])
    
    # 绘制游戏标题
    title = font.render("Python飞机大战", True, (100, 200, 255))
    screen.blit(title, (SCREEN_WIDTH - title.get_width() - 20, 20))
    
    # 操作提示
    controls = font.render("方向键移动, 空格射击, P暂停", True, (150, 150, 200))
    screen.blit(controls, (SCREEN_WIDTH//2 - controls.get_width()//2, SCREEN_HEIGHT - 40))
    
    pygame.display.flip()
    clock.tick(60)