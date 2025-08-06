import pygame
import sys
import math
import random
import os
from pygame.locals import *
import heapq
from collections import deque

# 初始化 Pygame
pygame.init()
pygame.mixer.init()

# 游戏常量 - 提升到1080p和180FPS
SCREEN_WIDTH = 1920  # 提升到1080p
SCREEN_HEIGHT = 1080
FPS = 180  # 提升到180帧
PLAYER_SPEED = 7  # 略微提升移动速度以适应新分辨率
MOUSE_SENSITIVITY = 0.12  # 调整鼠标灵敏度
GRAVITY = 0.5
JUMP_FORCE = -10
ENEMY_SPEED = 2
ENEMY_DAMAGE = 10
ENEMY_HP = 30
MAX_LEVEL = 15

# 难度设置
DIFFICULTY_SETTINGS = {
    "easy": {"enemy_health": 0.8, "enemy_damage": 0.8, "enemy_speed": 0.8},
    "normal": {"enemy_health": 1.0, "enemy_damage": 1.0, "enemy_speed": 1.0},
    "hard": {"enemy_health": 1.5, "enemy_damage": 1.5, "enemy_speed": 1.2},
    "nightmare": {"enemy_health": 2.0, "enemy_damage": 2.0, "enemy_speed": 1.5}
}

# 武器类型
WEAPONS = {
    "pistol": {
        "name": "Pistol",
        "damage": 15,
        "cooldown": 10,
        "ammo_usage": 1,
        "color": (200, 200, 200),
        "range": 500,
        "sound_volume": 0.5
    },
    "shotgun": {
        "name": "Shotgun",
        "damage": 8,
        "cooldown": 30,
        "ammo_usage": 2,
        "color": (100, 50, 0),
        "range": 300,
        "spread": 0.2,
        "sound_volume": 0.7
    },
    "rifle": {
        "name": "Assault Rifle",
        "damage": 8,
        "cooldown": 5,
        "ammo_usage": 1,
        "color": (50, 150, 50),
        "range": 600,
        "sound_volume": 0.6
    },
    "sniper": {
        "name": "Sniper Rifle",
        "damage": 40,
        "cooldown": 60,
        "ammo_usage": 1,
        "color": (80, 80, 120),
        "range": 1000,
        "sound_volume": 0.8
    }
}

# 颜色
SKY_COLOR = (135, 206, 235)
GROUND_COLOR = (101, 67, 33)
WALL_COLOR = (180, 160, 140)
PLAYER_COLOR = (50, 120, 180)
ENEMY_COLOR = (200, 50, 50)
BULLET_COLOR = (255, 215, 0)
HUD_COLOR = (50, 180, 50)
HUD_BG_COLOR = (30, 30, 30, 180)
RED = (220, 60, 60)
GREEN = (50, 200, 50)
BLUE = (65, 105, 225)
YELLOW = (255, 215, 0)
AMMO_COLOR = (255, 200, 0)
HEALTH_COLOR = (255, 50, 50)
PURPLE = (150, 50, 200)
CYAN = (0, 200, 200)
DARK_BLUE = (0, 0, 40)

# 创建游戏窗口
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.DOUBLEBUF | pygame.HWSURFACE)
pygame.display.set_caption("TOMORROW - FPS Game [1.4.4]")  # 更新版本号
clock = pygame.time.Clock()

# 创建字体
try:
    font_large = pygame.font.Font(None, 120)
    font_medium = pygame.font.Font(None, 64)
    font_small = pygame.font.Font(None, 36)
    font_title = pygame.font.Font(None, 160)
except:
    font_large = pygame.font.SysFont("Arial", 120)
    font_medium = pygame.font.SysFont("Arial", 64)
    font_small = pygame.font.SysFont("Arial", 36)
    font_title = pygame.font.SysFont("Arial", 160)

# 最大纹理尺寸限制
MAX_TEXTURE_SIZE = 2000

# 尝试加载纹理
def load_texture(name, size=(256, 256)):  # 增加纹理尺寸以获得更好的画质
    try:
        # 创建高质量的程序化纹理
        texture = pygame.Surface(size, pygame.SRCALPHA)
        if name == "brick":
            # 更详细的砖墙纹理
            texture.fill((150, 130, 110))
            for i in range(0, size[0], 24):
                for j in range(0, size[1], 24):
                    color = (180, 160, 140) if (i+j) % 48 == 0 else (160, 140, 120)
                    pygame.draw.rect(texture, color, (i, j, 24, 24), 2)
                    # 添加砖块之间的灰浆
                    pygame.draw.line(texture, (120, 100, 80), (i, j), (i+24, j), 2)
                    pygame.draw.line(texture, (120, 100, 80), (i, j), (i, j+24), 2)
        elif name == "ground":
            # 更自然的地面纹理
            texture.fill((91, 57, 23))
            # 添加随机颗粒
            for _ in range(200):
                x = random.randint(0, size[0]-1)
                y = random.randint(0, size[1]-1)
                radius = random.randint(1, 4)
                color = random.choice([(81, 47, 13), (101, 67, 33), (111, 77, 43)])
                pygame.draw.circle(texture, color, (x, y), radius)
        elif name == "sky":
            # 更漂亮的天空纹理
            texture.fill(SKY_COLOR)
            # 添加云朵
            for _ in range(15):
                x = random.randint(0, size[0]-1)
                y = random.randint(0, size[1]//3)
                radius = random.randint(20, 60)
                pygame.draw.circle(texture, (240, 240, 255), (x, y), radius)
                pygame.draw.circle(texture, (240, 240, 255), (x+radius//2, y-radius//3), radius//1.5)
        return texture
    except Exception as e:
        print(f"Error creating texture {name}: {e}")
        return None

# 加载纹理
textures = {
    "brick": load_texture("brick"),
    "ground": load_texture("ground"),
    "sky": load_texture("sky")
}

# 音效系统
class SoundSystem:
    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        
    def load_sound(self, name, volume=0.5):
        try:
            # 创建简单的程序化音效
            sample_rate = 44100
            duration = 0.1  # 0.1秒
            samples = int(sample_rate * duration)
            sound_data = bytearray()
            
            if name == "shoot":
                # 射击音效 - 短促的噪音
                for i in range(samples):
                    value = int(127 * math.sin(2 * math.pi * 440 * i / sample_rate) + 
                               127 * random.random() * 0.1)
                    sound_data.append(value)
            elif name == "jump":
                # 跳跃音效 - 低频
                for i in range(samples):
                    value = int(127 * math.sin(2 * math.pi * 100 * i / sample_rate))
                    sound_data.append(value)
            elif name in ["enemy_hit", "player_hurt"]:
                # 受伤音效 - 中频
                for i in range(samples):
                    value = int(127 * math.sin(2 * math.pi * 300 * i / sample_rate))
                    sound_data.append(value)
            elif name == "enemy_death":
                # 死亡音效 - 低频下降
                for i in range(samples):
                    freq = 300 * (1 - i/samples)
                    value = int(127 * math.sin(2 * math.pi * freq * i / sample_rate))
                    sound_data.append(value)
            elif name == "pickup":
                # 拾取音效 - 高频
                for i in range(samples):
                    value = int(127 * math.sin(2 * math.pi * 800 * i / sample_rate))
                    sound_data.append(value)
            elif name == "level_complete":
                # 关卡完成音效
                for i in range(samples):
                    freq = 300 + 500 * (i/samples)
                    value = int(127 * math.sin(2 * math.pi * freq * i / sample_rate))
                    sound_data.append(value)
            else:
                # 默认音效
                for i in range(samples):
                    value = random.randint(0, 255)
                    sound_data.append(value)
            
            sound = pygame.mixer.Sound(buffer=bytes(sound_data))
            sound.set_volume(volume)
            self.sounds[name] = sound
            return True
        except Exception as e:
            print(f"Error creating sound {name}: {e}")
            return False
    
    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()
            
    def play_music(self):
        if not self.music_playing:
            try:
                # 创建简单的背景音乐
                sample_rate = 44100
                duration = 30  # 30秒循环
                samples = int(sample_rate * duration)
                music_data = bytearray()
                
                for i in range(samples):
                    # 创建有节奏感的背景音乐
                    beat = i // (sample_rate // 4) % 4 == 0
                    base_freq = 220 if beat else 330
                    
                    # 主旋律
                    melody = math.sin(2 * math.pi * base_freq * i / sample_rate)
                    
                    # 低音
                    bass = 0.3 * math.sin(2 * math.pi * 110 * i / sample_rate)
                    
                    # 鼓点
                    drum = 0 if beat else 0.2 * random.random()
                    
                    value = int(127 * (0.7 * melody + 0.3 * bass + drum))
                    music_data.append(value)
                
                music = pygame.mixer.Sound(buffer=bytes(music_data))
                music.set_volume(0.3)
                music.play(-1)  # 循环播放
                self.music_playing = True
            except Exception as e:
                print(f"Error creating music: {e}")

# 初始化音效
sound_system = SoundSystem()
sound_system.load_sound("shoot")
sound_system.load_sound("jump")
sound_system.load_sound("enemy_hit")
sound_system.load_sound("enemy_death")
sound_system.load_sound("player_hurt")
sound_system.load_sound("pickup")
sound_system.load_sound("level_complete")

# A*寻路算法 - 优化性能
def a_star_search(start, goal, walls, grid_size=15):  # 增加网格尺寸以提高性能
    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
    # 创建网格
    grid_width = 400 // grid_size
    grid_height = 400 // grid_size
    grid = [[0 for _ in range(grid_height)] for _ in range(grid_width)]
    
    # 标记墙壁
    for wall in walls:
        grid_x = int((wall[0] + 200) // grid_size)
        grid_y = int((wall[1] + 200) // grid_size)
        if 0 <= grid_x < grid_width and 0 <= grid_y < grid_height:
            grid[grid_x][grid_y] = 1
    
    # 转换坐标到网格
    start_grid = (int((start[0] + 200) // grid_size), int((start[1] + 200) // grid_size))
    goal_grid = (int((goal[0] + 200) // grid_size), int((goal[1] + 200) // grid_size))
    
    # 边界检查
    if (not (0 <= start_grid[0] < grid_width and 0 <= start_grid[1] < grid_height)) or \
       (not (0 <= goal_grid[0] < grid_width and 0 <= goal_grid[1] < grid_height)):
        return None
    
    # 如果起点和终点相同
    if start_grid == goal_grid:
        return []
    
    # A*算法
    frontier = []
    heapq.heappush(frontier, (0, start_grid))
    came_from = {start_grid: None}
    cost_so_far = {start_grid: 0}
    
    while frontier:
        _, current = heapq.heappop(frontier)
        
        if current == goal_grid:
            break
            
        # 只使用4方向移动，减少计算量
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            next = (current[0] + dx, current[1] + dy)
            if not (0 <= next[0] < grid_width and 0 <= next[1] < grid_height):
                continue
                
            if grid[next[0]][next[1]] == 1:
                continue
                
            new_cost = cost_so_far[current] + 1
            if next not in cost_so_far or new_cost < cost_so_far[next]:
                cost_so_far[next] = new_cost
                priority = new_cost + heuristic(goal_grid, next)
                heapq.heappush(frontier, (priority, next))
                came_from[next] = current
    
    # 重建路径
    if goal_grid not in came_from:
        return None
        
    path = []
    current = goal_grid
    while current != start_grid:
        # 转换回世界坐标
        world_x = current[0] * grid_size - 200 + grid_size/2
        world_y = current[1] * grid_size - 200 + grid_size/2
        path.append((world_x, world_y))
        current = came_from[current]
        if current is None:
            break
    
    path.reverse()
    return path

# 玩家类
class Player:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.angle = 0
        self.health = 100
        self.max_health = 100
        self.ammo = 100
        self.max_ammo = 300  # 增加弹药上限
        self.score = 0
        self.velocity_y = 0
        self.is_jumping = False
        self.gun_cooldown = 0
        self.hurt_timer = 0
        self.current_weapon = "pistol"
        self.weapons = {"pistol": True, "shotgun": False, "rifle": False, "sniper": False}
        self.kills = 0
        self.headshots = 0
        
    def move(self, dx, dz, walls):
        # 尝试移动X轴
        new_x = self.x + dx
        new_z = self.z
        can_move_x = True
        
        for wall_x, wall_z in walls:
            dist = math.sqrt((new_x - wall_x)**2 + (new_z - wall_z)**2)
            if dist < 25:  # 碰撞距离
                can_move_x = False
                break
        
        # 尝试移动Z轴
        new_x = self.x
        new_z = self.z + dz
        can_move_z = True
        
        for wall_x, wall_z in walls:
            dist = math.sqrt((new_x - wall_x)**2 + (new_z - wall_z)**2)
            if dist < 25:  # 碰撞距离
                can_move_z = False
                break
        
        # 根据检测结果移动
        if can_move_x:
            self.x += dx
        if can_move_z:
            self.z += dz
    
    def jump(self):
        if not self.is_jumping:
            self.velocity_y = JUMP_FORCE
            self.is_jumping = True
            sound_system.play("jump")
    
    def update(self, walls):
        # 应用重力
        self.y += self.velocity_y
        self.velocity_y += GRAVITY
        
        # 地面碰撞
        if self.y > 0:
            self.y = 0
            self.velocity_y = 0
            self.is_jumping = False
        
        # 枪冷却
        if self.gun_cooldown > 0:
            self.gun_cooldown -= 1
        
        # 受伤效果计时器
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
            
        # 生命值上限
        if self.health > self.max_health:
            self.health = self.max_health
            
        # 弹药上限
        if self.ammo > self.max_ammo:
            self.ammo = self.max_ammo
    
    def switch_weapon(self, weapon_name):
        if weapon_name in self.weapons and self.weapons[weapon_name]:
            self.current_weapon = weapon_name
            sound_system.play("pickup")  # 添加切换武器音效
    
    def shoot(self):
        weapon = WEAPONS[self.current_weapon]
        
        if self.ammo >= weapon["ammo_usage"] and self.gun_cooldown == 0:
            self.ammo -= weapon["ammo_usage"]
            self.gun_cooldown = weapon["cooldown"]
            sound_system.play("shoot")
            
            bullets = []
            
            if weapon.get("spread"):
                # 霰弹枪发射多颗子弹
                for _ in range(5):
                    spread_angle = self.angle + random.uniform(-weapon["spread"], weapon["spread"])
                    bullets.append(Bullet(self.x, self.y + 20, self.z, spread_angle, 
                                        weapon["damage"], weapon["range"]))
            else:
                bullets.append(Bullet(self.x, self.y + 20, self.z, self.angle, 
                                     weapon["damage"], weapon["range"]))
            
            return bullets
        return []
    
    def draw(self, screen):
        # 绘制枪
        weapon = WEAPONS[self.current_weapon]
        gun_length = 40
        gun_width = 8
        
        # 枪的位置随武器类型变化
        gun_y = SCREEN_HEIGHT - 50
        if self.current_weapon == "shotgun":
            gun_length = 50
            gun_width = 10
            gun_y = SCREEN_HEIGHT - 45
        elif self.current_weapon == "rifle":
            gun_length = 45
            gun_width = 6
            gun_y = SCREEN_HEIGHT - 48
        elif self.current_weapon == "sniper":
            gun_length = 70
            gun_width = 4
            gun_y = SCREEN_HEIGHT - 55
        
        gun_x = SCREEN_WIDTH // 2
        
        # 枪管
        pygame.draw.rect(screen, weapon["color"], 
                         (gun_x - gun_width//2, gun_y - gun_length, gun_width, gun_length))
        
        # 枪身
        pygame.draw.rect(screen, (max(0, weapon["color"][0]-30)), 
                         (gun_x - 15, gun_y - 20, 30, 25))
        
        # 枪柄
        pygame.draw.rect(screen, (max(0, weapon["color"][0]-50)), 
                         (gun_x - 10, gun_y, 20, 30))
        
        # 狙击枪瞄准镜
        if self.current_weapon == "sniper":
            pygame.draw.circle(screen, (50, 50, 70), (gun_x, gun_y - gun_length//2), 15)
            pygame.draw.circle(screen, (100, 100, 150), (gun_x, gun_y - gun_length//2), 10, 1)
            pygame.draw.line(screen, (200, 200, 200), (gun_x-10, gun_y - gun_length//2), 
                            (gun_x+10, gun_y - gun_length//2), 1)
            pygame.draw.line(screen, (200, 200, 200), (gun_x, gun_y - gun_length//2 - 10), 
                            (gun_x, gun_y - gun_length//2 + 10), 1)
        
        # 绘制武器名称
        weapon_text = font_small.render(weapon["name"], True, (200, 200, 200))
        screen.blit(weapon_text, (SCREEN_WIDTH - weapon_text.get_width() - 20, 20))

# 子弹类
class Bullet:
    def __init__(self, x, y, z, angle, damage, max_distance):
        self.x = x
        self.y = y
        self.z = z
        self.angle = angle
        self.distance = 0
        self.speed = 15
        self.damage = damage
        self.max_distance = max_distance
        self.headshot_chance = 0.2  # 爆头几率
    
    def update(self):
        self.x += math.sin(self.angle) * self.speed
        self.z += math.cos(self.angle) * self.speed
        self.distance += self.speed
        
        # 如果子弹飞得太远，消失
        if self.distance > self.max_distance:
            return False
        return True
    
    def draw(self, screen, player_x, player_z, player_angle):
        # 计算子弹在屏幕上的位置
        rel_x = self.x - player_x
        rel_z = self.z - player_z
        
        # 旋转到玩家视角
        rotated_x = rel_x * math.cos(-player_angle) - rel_z * math.sin(-player_angle)
        rotated_z = rel_x * math.sin(-player_angle) + rel_z * math.cos(-player_angle)
        
        # 如果子弹在玩家后面，不绘制
        if rotated_z <= 0:
            return
        
        # 透视投影
        scale = 500 / rotated_z
        screen_x = SCREEN_WIDTH // 2 + rotated_x * scale
        screen_y = SCREEN_HEIGHT // 2 - self.y * scale
        
        # 绘制子弹
        size = max(2, int(5 * scale))
        pygame.draw.circle(screen, BULLET_COLOR, (int(screen_x), int(screen_y)), size)
        pygame.draw.circle(screen, (255, 150, 0), (int(screen_x), int(screen_y)), size-1)

# 敌人类
class Enemy:
    def __init__(self, x, z, level=1, difficulty="normal"):
        self.x = x
        self.y = 0
        self.z = z
        self.level = level
        self.difficulty = difficulty
        
        # 根据难度和等级调整属性
        diff = DIFFICULTY_SETTINGS[difficulty]
        self.health = int(ENEMY_HP * level * diff["enemy_health"])
        self.max_health = self.health
        self.attack_cooldown = 0
        self.hurt_timer = 0
        self.path = []
        self.path_update_timer = random.randint(0, 30)  # 随机化初始路径更新时间
        self.speed = ENEMY_SPEED * (0.8 + level * 0.1) * diff["enemy_speed"]
        self.stuck_timer = 0
        self.last_x = x
        self.last_z = z
        self.headshot_vulnerable = True  # 是否可以爆头
    
    def update(self, player, walls):
        # 更新路径 - 减少频率
        self.path_update_timer += 1
        if self.path_update_timer >= 60 or (not self.path and self.path_update_timer >= 20):
            self.path_update_timer = 0
            self.path = a_star_search((self.x, self.z), (player.x, player.z), walls)
            # 如果找不到路径，尝试重新计算或使用备用方案
            if not self.path:
                # 简单备用方案：向玩家方向直线移动
                dx = player.x - self.x
                dz = player.z - self.z
                dist = math.sqrt(dx*dx + dz*dz)
                if dist > 0:
                    self.path = [(self.x + dx/dist * 50, self.z + dz/dist * 50)]
        
        # 沿着路径移动
        if self.path:
            target_x, target_z = self.path[0]
            dx = target_x - self.x
            dz = target_z - self.z
            dist = math.sqrt(dx*dx + dz*dz)
            
            if dist < 5:  # 到达路径点
                self.path.pop(0)
            elif dist > 0:
                # 移动敌人
                move_dist = min(dist, self.speed)
                self.x += (dx / dist) * move_dist
                self.z += (dz / dist) * move_dist
        
        # 检测敌人是否卡住
        moved = math.sqrt((self.x - self.last_x)**2 + (self.z - self.last_z)**2)
        if moved < 0.1:
            self.stuck_timer += 1
            if self.stuck_timer > 60:  # 如果卡住超过1秒
                self.path = []  # 清除路径强制重新计算
                self.stuck_timer = 0
        else:
            self.stuck_timer = 0
            
        self.last_x = self.x
        self.last_z = self.z
        
        # 计算到玩家的距离
        dx = player.x - self.x
        dz = player.z - self.z
        dist = math.sqrt(dx*dx + dz*dz)
        
        # 攻击冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 如果足够近并且可以攻击，伤害玩家
        if dist < 50 and self.attack_cooldown == 0:
            diff = DIFFICULTY_SETTINGS[self.difficulty]
            damage = int(ENEMY_DAMAGE * self.level * 0.2 * diff["enemy_damage"])
            player.health -= damage
            player.hurt_timer = 10
            self.attack_cooldown = 60
            sound_system.play("player_hurt")
        
        # 受伤效果计时器
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
    
    def draw(self, screen, player_x, player_z, player_angle):
        # 计算敌人在屏幕上的位置
        rel_x = self.x - player_x
        rel_z = self.z - player_z
        
        # 旋转到玩家视角
        rotated_x = rel_x * math.cos(-player_angle) - rel_z * math.sin(-player_angle)
        rotated_z = rel_x * math.sin(-player_angle) + rel_z * math.cos(-player_angle)
        
        # 如果敌人在玩家后面，不绘制
        if rotated_z <= 0:
            return
        
        # 透视投影
        scale = 500 / rotated_z
        screen_x = SCREEN_WIDTH // 2 + rotated_x * scale
        screen_y = SCREEN_HEIGHT // 2 - self.y * scale
        
        # 绘制敌人
        size = max(10, int(30 * scale))
        color = ENEMY_COLOR
        
        # 高等级敌人颜色不同
        if self.level > 5:
            color = (200, 100, 50)
        if self.level > 10:
            color = (180, 50, 180)
        
        # 受伤效果
        if self.hurt_timer > 0:
            color = (min(255, color[0] + 100), color[1], color[2])
        
        pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), size)
        pygame.draw.circle(screen, (150, 30, 30), (int(screen_x), int(screen_y)), size-3)
        
        # 绘制血条
        bar_width = size * 2
        bar_height = 5
        health_width = bar_width * (self.health / self.max_health)
        pygame.draw.rect(screen, (100, 0, 0), 
                         (screen_x - bar_width//2, screen_y - size - 15, bar_width, bar_height))
        pygame.draw.rect(screen, (0, 200, 0), 
                         (screen_x - bar_width//2, screen_y - size - 15, health_width, bar_height))
        
        # 绘制敌人等级
        if self.level > 1:
            level_text = font_small.render(str(self.level), True, YELLOW)
            screen.blit(level_text, (screen_x - level_text.get_width()//2, screen_y - size//2 - level_text.get_height()//2))

# 物品类
class Item:
    def __init__(self, x, z, item_type):
        self.x = x
        self.z = z
        self.y = 15  # 离地高度
        self.type = item_type  # "ammo" 或 "health"
        self.rotation = 0
        self.size = 15
        self.float_offset = 0
        self.float_dir = 1
    
    def update(self):
        self.rotation = (self.rotation + 2) % 360
        
        # 浮动效果
        self.float_offset += 0.1 * self.float_dir
        if abs(self.float_offset) > 3:
            self.float_dir *= -1
    
    def draw(self, screen, player_x, player_z, player_angle):
        # 计算物品在屏幕上的位置
        rel_x = self.x - player_x
        rel_z = self.z - player_z
        
        # 旋转到玩家视角
        rotated_x = rel_x * math.cos(-player_angle) - rel_z * math.sin(-player_angle)
        rotated_z = rel_x * math.sin(-player_angle) + rel_z * math.cos(-player_angle)
        
        # 如果在玩家后面，不绘制
        if rotated_z <= 0:
            return
        
        # 透视投影
        scale = 500 / rotated_z
        screen_x = SCREEN_WIDTH // 2 + rotated_x * scale
        screen_y = SCREEN_HEIGHT // 2 - (self.y + self.float_offset) * scale
        
        # 绘制物品
        draw_size = max(1, self.size * scale)
        
        if self.type == "ammo":
            color = AMMO_COLOR
            # 弹药箱
            pygame.draw.rect(screen, color, 
                           (screen_x - draw_size/2, screen_y - draw_size/2, 
                            draw_size, draw_size))
            pygame.draw.rect(screen, (200, 150, 0), 
                           (screen_x - draw_size/3, screen_y - draw_size/3, 
                            draw_size*0.66, draw_size*0.66))
        else:  # health
            color = HEALTH_COLOR
            # 医疗包
            pygame.draw.rect(screen, color, 
                           (screen_x - draw_size/2, screen_y - draw_size/2, 
                            draw_size, draw_size*0.6))
            
            # 绘制十字
            cross_width = draw_size * 0.6
            cross_height = draw_size * 0.2
            pygame.draw.rect(screen, (255, 255, 255), 
                           (screen_x - cross_width/2, screen_y - cross_height/2, 
                            cross_width, cross_height))
            pygame.draw.rect(screen, (255, 255, 255), 
                           (screen_x - cross_height/2, screen_y - cross_width/2, 
                            cross_height, cross_width))

# 创建墙壁
def create_walls(level=1):
    walls = []
    
    # 边界墙
    walls.extend([(-200, z) for z in range(-200, 201, 40)])
    walls.extend([(200, z) for z in range(-200, 201, 40)])
    walls.extend([(x, -200) for x in range(-200, 201, 40)])
    walls.extend([(x, 200) for x in range(-200, 201, 40)])
    
    # 根据关卡创建墙壁 - 随着关卡增加墙壁数量
    wall_count = 15 + level * 4
    
    for _ in range(wall_count):
        while True:
            x = random.randint(-180, 180)
            z = random.randint(-180, 180)
            # 确保墙壁不会生成在玩家附近
            if abs(x) > 50 or abs(z) > 50:
                walls.append((x, z))
                break
    
    # 高关卡增加特殊墙壁
    if level > 5:
        # 创建迷宫式墙壁
        for x in range(-160, 161, 80):
            for z in range(-160, 161, 80):
                if random.random() > 0.3:
                    walls.append((x, z))
    
    return walls

# 创建物品
def create_items(walls, level=1):
    items = []
    # 随着关卡增加物品数量
    item_count = 5 + level * 1
    
    for _ in range(item_count):
        while True:
            x = random.randint(-190, 190)
            z = random.randint(-190, 190)
            
            # 确保物品不会生成在墙壁上
            valid_position = True
            for wall in walls:
                dist = math.sqrt((x - wall[0])**2 + (z - wall[1])**2)
                if dist < 40:
                    valid_position = False
                    break
            
            if valid_position and (abs(x) > 30 or abs(z) > 30):
                # 高关卡增加特殊物品几率
                if level > 8 and random.random() < 0.2:
                    item_type = "special"
                else:
                    item_type = "health" if random.random() < 0.3 else "ammo"
                items.append(Item(x, z, item_type))
                break
    
    return items

# 创建敌人
def create_enemies(walls, level=1, difficulty="normal"):
    enemies = []
    # 随着关卡增加敌人数量
    enemy_count = min(3 + level * 2, 30)  # 最多30个敌人
    
    for _ in range(enemy_count):
        while True:
            x = random.randint(-190, 190)
            z = random.randint(-190, 190)
            
            # 确保敌人不会生成在墙壁上
            valid_position = True
            for wall in walls:
                dist = math.sqrt((x - wall[0])**2 + (z - wall[1])**2)
                if dist < 40:
                    valid_position = False
                    break
            
            # 确保敌人不会生成在玩家附近
            if valid_position and (abs(x) > 50 or abs(z) > 50):
                enemies.append(Enemy(x, z, level, difficulty))
                break
    
    return enemies

# 绘制3D场景
def draw_scene(screen, player, walls, enemies, bullets, items):
    # 绘制天空
    if textures["sky"]:
        # 平铺天空纹理
        for i in range(0, SCREEN_WIDTH, textures["sky"].get_width()):
            for j in range(0, SCREEN_HEIGHT//2, textures["sky"].get_height()):
                screen.blit(textures["sky"], (i, j))
    else:
        screen.fill(SKY_COLOR)
    
    # 绘制地面
    if textures["ground"]:
        # 平铺地面纹理
        for i in range(0, SCREEN_WIDTH, textures["ground"].get_width()):
            for j in range(SCREEN_HEIGHT//2, SCREEN_HEIGHT, textures["ground"].get_height()):
                screen.blit(textures["ground"], (i, j))
    else:
        pygame.draw.rect(screen, GROUND_COLOR, (0, SCREEN_HEIGHT//2, SCREEN_WIDTH, SCREEN_HEIGHT//2))
    
    # 绘制墙壁
    for wall in walls:
        rel_x = wall[0] - player.x
        rel_z = wall[1] - player.z
        
        # 旋转到玩家视角
        rotated_x = rel_x * math.cos(-player.angle) - rel_z * math.sin(-player.angle)
        rotated_z = rel_x * math.sin(-player.angle) + rel_z * math.cos(-player.angle)
        
        # 如果墙壁在玩家后面，不绘制
        if rotated_z <= 0:
            continue
        
        # 透视投影
        scale = 500 / rotated_z
        screen_x = SCREEN_WIDTH // 2 + rotated_x * scale
        screen_y = SCREEN_HEIGHT // 2
        
        # 绘制墙壁
        wall_height = 100 * scale
        wall_width = 30 * scale
        
        # 添加尺寸限制，防止内存错误
        if wall_width > MAX_TEXTURE_SIZE or wall_height > MAX_TEXTURE_SIZE:
            # 尺寸过大时使用简单矩形
            pygame.draw.rect(screen, WALL_COLOR, 
                            (screen_x - wall_width//2, screen_y - wall_height, wall_width, wall_height))
        elif textures["brick"]:
            try:
                # 确保尺寸为整数且大于0
                scaled_width = max(1, int(wall_width))
                scaled_height = max(1, int(wall_height))
                scaled_texture = pygame.transform.scale(
                    textures["brick"], 
                    (scaled_width, scaled_height)
                )
                screen.blit(scaled_texture, (screen_x - wall_width//2, screen_y - wall_height))
            except Exception as e:
                print(f"纹理缩放错误: {e}")
                pygame.draw.rect(screen, WALL_COLOR, 
                                (screen_x - wall_width//2, screen_y - wall_height, wall_width, wall_height))
        else:
            pygame.draw.rect(screen, WALL_COLOR, 
                            (screen_x - wall_width//2, screen_y - wall_height, wall_width, wall_height))
    
    # 绘制物品
    for item in items:
        item.draw(screen, player.x, player.z, player.angle)
    
    # 绘制子弹
    for bullet in bullets:
        bullet.draw(screen, player.x, player.z, player.angle)
    
    # 绘制敌人
    for enemy in enemies:
        enemy.draw(screen, player.x, player.z, player.angle)
    
    # 绘制玩家武器
    player.draw(screen)
    
    # 绘制受伤效果
    if player.hurt_timer > 0:
        hurt_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        alpha = min(150, player.hurt_timer * 25)
        hurt_surface.fill((255, 0, 0, alpha))
        screen.blit(hurt_surface, (0, 0))

# 绘制HUD
def draw_hud(screen, player, game_over, level_complete, level, difficulty, show_help):
    # 半透明背景
    hud_surface = pygame.Surface((SCREEN_WIDTH, 120), pygame.SRCALPHA)
    hud_surface.fill(HUD_BG_COLOR)
    screen.blit(hud_surface, (0, SCREEN_HEIGHT - 120))
    
    # 绘制生命值
    pygame.draw.rect(screen, (100, 0, 0), (30, SCREEN_HEIGHT - 100, 350, 40))
    pygame.draw.rect(screen, (0, 200, 0), (30, SCREEN_HEIGHT - 100, 350 * (player.health / player.max_health), 40))
    pygame.draw.rect(screen, (200, 200, 200), (30, SCREEN_HEIGHT - 100, 350, 40), 3)
    health_text = font_small.render(f"Health: {player.health}/{player.max_health}", True, (255, 255, 255))
    screen.blit(health_text, (40, SCREEN_HEIGHT - 95))
    
    # 绘制弹药
    ammo_text = font_small.render(f"Ammo: {player.ammo}/{player.max_ammo}", True, (255, 255, 255))
    screen.blit(ammo_text, (450, SCREEN_HEIGHT - 95))
    
    # 绘制分数
    score_text = font_small.render(f"Score: {player.score}", True, (255, 255, 255))
    screen.blit(score_text, (700, SCREEN_HEIGHT - 95))
    
    # 绘制关卡
    level_text = font_small.render(f"Level: {level}/{MAX_LEVEL}", True, (255, 255, 255))
    screen.blit(level_text, (1000, SCREEN_HEIGHT - 95))
    
    # 绘制难度
    diff_text = font_small.render(f"Difficulty: {difficulty.capitalize()}", True, (255, 255, 255))
    screen.blit(diff_text, (1300, SCREEN_HEIGHT - 95))
    
    # 绘制击杀统计
    kills_text = font_small.render(f"Kills: {player.kills} (HS: {player.headshots})", True, (255, 255, 255))
    screen.blit(kills_text, (450, SCREEN_HEIGHT - 55))
    
    # 游戏结束或胜利消息
    if game_over:
        # 显示鼠标
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        
        game_over_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        game_over_surface.fill((0, 0, 0, 200))
        screen.blit(game_over_surface, (0, 0))
        
        game_over_text = font_large.render("MISSION FAILED", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, 
                                    SCREEN_HEIGHT//2 - 150))
        
        score_text = font_medium.render(f"Final score: {player.score}", True, YELLOW)
        screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 
                                SCREEN_HEIGHT//2 - 50))
        
        kills_text = font_medium.render(f"Enemies eliminated: {player.kills}", True, YELLOW)
        screen.blit(kills_text, (SCREEN_WIDTH//2 - kills_text.get_width()//2, 
                                SCREEN_HEIGHT//2))
        
        restart_text = font_medium.render("Press R to restart mission", True, GREEN)
        screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 
                                 SCREEN_HEIGHT//2 + 80))
        
        quit_text = font_medium.render("Press ESC to quit", True, BLUE)
        screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, 
                              SCREEN_HEIGHT//2 + 130))
    
    if level_complete:
        # 显示鼠标
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        
        complete_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        complete_surface.fill((0, 0, 0, 200))
        screen.blit(complete_surface, (0, 0))
        
        win_text = font_large.render(f"LEVEL {level} COMPLETE!", True, GREEN)
        screen.blit(win_text, (SCREEN_WIDTH//2 - win_text.get_width()//2, 
                              SCREEN_HEIGHT//2 - 150))
        
        score_text = font_medium.render(f"Score: {player.score}", True, YELLOW)
        screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 
                                SCREEN_HEIGHT//2 - 50))
        
        kills_text = font_medium.render(f"Enemies eliminated: {player.kills}", True, YELLOW)
        screen.blit(kills_text, (SCREEN_WIDTH//2 - kills_text.get_width()//2, 
                                SCREEN_HEIGHT//2))
        
        continue_text = font_medium.render("Press N to proceed to next level", True, BLUE)
        screen.blit(continue_text, (SCREEN_WIDTH//2 - continue_text.get_width()//2, 
                                  SCREEN_HEIGHT//2 + 80))
        
        if level == MAX_LEVEL:
            victory_text = font_large.render("VICTORY ACHIEVED!", True, PURPLE)
            screen.blit(victory_text, (SCREEN_WIDTH//2 - victory_text.get_width()//2, 
                                     SCREEN_HEIGHT//2 + 150))
    
    # 绘制帮助按钮
    pygame.draw.circle(screen, (50, 100, 200), (50, 50), 40)
    help_text = font_medium.render("?", True, (255, 255, 255))
    screen.blit(help_text, (50 - help_text.get_width()//2, 50 - help_text.get_height()//2))
    
    # 绘制帮助面板
    if show_help:
        help_surface = pygame.Surface((500, 600), pygame.SRCALPHA)
        help_surface.fill((30, 30, 50, 220))
        pygame.draw.rect(help_surface, (80, 100, 180), (0, 0, 500, 600), 3)
        
        title = font_medium.render("CONTROLS", True, CYAN)
        help_surface.blit(title, (250 - title.get_width()//2, 20))
        
        controls = [
            "WASD - Move",
            "Mouse - Aim",
            "Left Click - Fire",
            "1/2/3/4 - Switch Weapons",
            "Space - Jump",
            "P - Pause",
            "R - Restart",
            "ESC - Quit"
        ]
        
        for i, text in enumerate(controls):
            y_pos = 80 + i * 60
            text_surface = font_small.render(text, True, (200, 200, 200))
            help_surface.blit(text_surface, (40, y_pos))
        
        tips = [
            "TIP: Headshots do 3x damage",
            "TIP: Higher levels = tougher enemies",
            "TIP: Collect ammo and health packs",
            "TIP: Shotgun has spread but short range",
            "TIP: Sniper rifle has long range but slow"
        ]
        
        for i, text in enumerate(tips):
            y_pos = 350 + i * 45
            text_surface = font_small.render(text, True, YELLOW)
            help_surface.blit(text_surface, (40, y_pos))
        
        screen.blit(help_surface, (20, 100))

# 绘制准星
def draw_crosshair(screen):
    # 动态准星
    pygame.draw.line(screen, (255, 50, 50), (SCREEN_WIDTH//2 - 30, SCREEN_HEIGHT//2), 
                    (SCREEN_WIDTH//2 - 12, SCREEN_HEIGHT//2), 3)
    pygame.draw.line(screen, (255, 50, 50), (SCREEN_WIDTH//2 + 12, SCREEN_HEIGHT//2), 
                    (SCREEN_WIDTH//2 + 30, SCREEN_HEIGHT//2), 3)
    pygame.draw.line(screen, (255, 50, 50), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 30), 
                    (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 12), 3)
    pygame.draw.line(screen, (255, 50, 50), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 12), 
                    (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30), 3)
    pygame.draw.circle(screen, (255, 255, 255), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2), 5, 2)

# 显示开始画面
def show_start_screen():
    # 显示鼠标
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)
    
    # 绘制背景
    screen.fill(DARK_BLUE)
    
    # 添加星空效果
    for _ in range(200):
        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)
        size = random.randint(1, 3)
        brightness = random.randint(150, 255)
        pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)
    
    # 绘制游戏标题
    title_text = font_title.render("TOMORROW", True, CYAN)
    screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
    
    version_text = font_medium.render("Version 1.4.3", True, (180, 220, 255))
    screen.blit(version_text, (SCREEN_WIDTH//2 - version_text.get_width()//2, 280))
    
    # 绘制难度选项
    difficulties = ["easy", "normal", "hard", "nightmare"]
    diff_colors = [GREEN, BLUE, YELLOW, RED]
    
    # 绘制难度选择提示
    diff_prompt = font_medium.render("Select Difficulty:", True, (200, 200, 255))
    screen.blit(diff_prompt, (SCREEN_WIDTH//2 - diff_prompt.get_width()//2, 380))
    
    # 绘制难度选项
    selected_difficulty = "normal"
    for i, diff in enumerate(difficulties):
        color = diff_colors[i]
        if diff == selected_difficulty:
            pygame.draw.rect(screen, (100, 100, 150), 
                            (SCREEN_WIDTH//2 - 200, 480 + i*100, 400, 80))
        
        pygame.draw.rect(screen, color, 
                        (SCREEN_WIDTH//2 - 190, 490 + i*100, 380, 60), 4)
        diff_text = font_medium.render(diff.capitalize(), True, color)
        screen.blit(diff_text, (SCREEN_WIDTH//2 - diff_text.get_width()//2, 
                               500 + i*100))
    
    # 绘制开始提示
    start_text = font_medium.render("Click on a difficulty to start the mission", True, BLUE)
    screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, 
                           SCREEN_HEIGHT - 80))
    
    # 绘制简要说明
    desc_text = font_small.render("A first-person shooter with procedurally generated levels", True, (180, 200, 255))
    screen.blit(desc_text, (SCREEN_WIDTH//2 - desc_text.get_width()//2, SCREEN_HEIGHT - 200))
    
    pygame.display.flip()
    
    waiting = True
    selected_difficulty = "normal"
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                # 检查难度选择
                for i, diff in enumerate(difficulties):
                    button_rect = pygame.Rect(SCREEN_WIDTH//2 - 190, 490 + i*100, 380, 60)
                    if button_rect.collidepoint(mouse_pos):
                        selected_difficulty = diff
                        waiting = False
                        break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_RETURN:
                    waiting = False
    
    return selected_difficulty

# 显示暂停菜单
def show_pause_menu():
    # 显示鼠标
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)
    
    pause_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pause_surface.fill((0, 0, 0, 180))
    screen.blit(pause_surface, (0, 0))
    
    pause_text = font_large.render("MISSION PAUSED", True, YELLOW)
    screen.blit(pause_text, (SCREEN_WIDTH//2 - pause_text.get_width()//2, 
                           SCREEN_HEIGHT//2 - 150))
    
    options = [
        "Press P to resume mission",
        "Press R to restart mission",
        "Press ESC to quit"
    ]
    
    for i, text in enumerate(options):
        text_surface = font_medium.render(text, True, (200, 200, 200))
        screen.blit(text_surface, (SCREEN_WIDTH//2 - text_surface.get_width()//2, 
                                 SCREEN_HEIGHT//2 + i * 80))
    
    pygame.display.flip()
    
    paused = True
    while paused:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = False
                elif event.key == pygame.K_r:
                    return "restart"
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
    return "resume"

# 游戏主函数
def main():
    level = 1
    difficulty = "normal"
    player = Player(0, 0, 0)
    walls = create_walls(level)
    enemies = create_enemies(walls, level, difficulty)
    items = create_items(walls, level)
    bullets = []
    
    # 初始武器
    player.weapons["pistol"] = True
    player.weapons["shotgun"] = level >= 2
    player.weapons["rifle"] = level >= 5
    player.weapons["sniper"] = level >= 10
    
    game_over = False
    level_complete = False
    in_start_screen = True
    paused = False
    show_help = False  # 控制帮助面板显示
    
    # 启动背景音乐
    sound_system.play_music()
    
    # 游戏主循环
    running = True
    while running:
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_p and not in_start_screen and not game_over and not level_complete:
                    result = show_pause_menu()
                    if result == "restart":
                        return main()
                if event.key == pygame.K_r and (game_over or level_complete or paused):
                    # 重新开始游戏
                    return main()
                if event.key == pygame.K_n and level_complete:
                    # 进入下一关
                    level += 1
                    if level > MAX_LEVEL:
                        level = MAX_LEVEL
                    
                    # 保留玩家进度进入下一关
                    prev_weapons = player.weapons.copy()
                    prev_score = player.score
                    prev_kills = player.kills
                    prev_headshots = player.headshots
                    
                    player = Player(0, 0, 0)
                    player.score = prev_score
                    player.kills = prev_kills
                    player.headshots = prev_headshots
                    player.weapons = prev_weapons
                    
                    # 解锁新武器
                    if level == 5:
                        player.weapons["rifle"] = True
                    if level == 10:
                        player.weapons["sniper"] = True
                    
                    walls = create_walls(level)
                    enemies = create_enemies(walls, level, difficulty)
                    items = create_items(walls, level)
                    bullets = []
                    level_complete = False
                    
                    # 关卡完成音效
                    sound_system.play("level_complete")
                
                if event.key == pygame.K_SPACE and not game_over and not level_complete and not paused:
                    player.jump()
                
                # 武器切换
                if event.key == pygame.K_1 and player.weapons["pistol"]:
                    player.switch_weapon("pistol")
                if event.key == pygame.K_2 and player.weapons["shotgun"]:
                    player.switch_weapon("shotgun")
                if event.key == pygame.K_3 and player.weapons["rifle"]:
                    player.switch_weapon("rifle")
                if event.key == pygame.K_4 and player.weapons["sniper"]:
                    player.switch_weapon("sniper")
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not game_over and not level_complete and not paused and not in_start_screen:
                    # 检查是否点击了帮助按钮
                    mouse_pos = pygame.mouse.get_pos()
                    if math.sqrt((mouse_pos[0] - 50)**2 + (mouse_pos[1] - 50)**2) < 40:
                        show_help = not show_help
                    else:
                        new_bullets = player.shoot()
                        if new_bullets:
                            bullets.extend(new_bullets)
        
        # 显示开始画面
        if in_start_screen:
            difficulty = show_start_screen()
            in_start_screen = False
            # 开始游戏后隐藏鼠标
            pygame.mouse.set_visible(False)
            pygame.event.set_grab(True)
        
        # 如果游戏暂停，跳过更新
        if paused:
            continue
        
        # 获取鼠标移动
        if not game_over and not level_complete:
            mouse_rel = pygame.mouse.get_rel()
            player.angle += mouse_rel[0] * MOUSE_SENSITIVITY * 0.01
        
        # 获取按键状态
        keys = pygame.key.get_pressed()
        
        # 玩家移动
        if not game_over and not level_complete:
            dx, dz = 0, 0
            if keys[pygame.K_w]:
                dz -= PLAYER_SPEED
            if keys[pygame.K_s]:
                dz += PLAYER_SPEED
            if keys[pygame.K_a]:
                dx -= PLAYER_SPEED
            if keys[pygame.K_d]:
                dx += PLAYER_SPEED
            
            # 根据视角旋转移动方向
            rotated_dx = dx * math.cos(player.angle) - dz * math.sin(player.angle)
            rotated_dz = dx * math.sin(player.angle) + dz * math.cos(player.angle)
            
            player.move(rotated_dx, rotated_dz, walls)
        
        # 更新玩家
        player.update(walls)
        
        # 更新物品
        for item in items[:]:
            # 检测玩家是否拾取物品
            dist = math.sqrt((player.x - item.x)**2 + (player.z - item.z)**2)
            if dist < 25:  # 拾取半径
                if item.type == "health":
                    player.health += 25
                    sound_system.play("pickup")
                elif item.type == "ammo":
                    player.ammo += 50
                    sound_system.play("pickup")
                elif item.type == "special":
                    player.health = player.max_health
                    player.ammo = player.max_ammo
                    sound_system.play("pickup")
                items.remove(item)
            else:
                item.update()
        
        # 更新子弹
        for bullet in bullets[:]:
            if not bullet.update():
                bullets.remove(bullet)
        
        # 更新敌人
        for enemy in enemies[:]:
            if not game_over and not level_complete:
                enemy.update(player, walls)
            
            # 检测子弹碰撞
            for bullet in bullets[:]:
                dist = math.sqrt((bullet.x - enemy.x)**2 + (bullet.z - enemy.z)**2)
                if dist < 25:  # 如果子弹击中敌人
                    # 爆头检测
                    headshot = False
                    if bullet.headshot_chance > random.random() and enemy.headshot_vulnerable:
                        damage = bullet.damage * 3
                        headshot = True
                        enemy.headshot_vulnerable = False  # 防止连续爆头
                    else:
                        damage = bullet.damage
                    
                    enemy.health -= damage
                    enemy.hurt_timer = 5
                    sound_system.play("enemy_hit")
                    
                    if enemy.health <= 0:
                        player.score += 100 * enemy.level
                        player.kills += 1
                        if headshot:
                            player.score += 50
                            player.headshots += 1
                        enemies.remove(enemy)
                        sound_system.play("enemy_death")
                    
                    if bullet in bullets:
                        bullets.remove(bullet)
                    break
        
        # 检查游戏结束条件
        if player.health <= 0:
            game_over = True
        
        # 检查关卡完成条件
        if len(enemies) == 0 and not level_complete:
            level_complete = True
            player.score += 500 * level
            sound_system.play("level_complete")
        
        # 绘制游戏
        draw_scene(screen, player, walls, enemies, bullets, items)
        draw_hud(screen, player, game_over, level_complete, level, difficulty, show_help)
        
        # 绘制准星
        if not game_over and not level_complete:
            draw_crosshair(screen)
        
        # 更新屏幕
        pygame.display.flip()
        clock.tick(FPS)

# 运行游戏
if __name__ == "__main__":
    main()
    pygame.quit()
    sys.exit()