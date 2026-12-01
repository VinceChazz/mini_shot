import pygame
import os
import random
import math

pygame.init()
win = pygame.display.set_mode((600, 600))
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600

pygame.display.set_caption("level one")

base_path = os.path.dirname(__file__)

# --- LOAD ASSETS ---
def load_img(name, scale=1):
    try:
        img = pygame.image.load(os.path.join(base_path, name)).convert_alpha()
        if scale != 1:
            w, h = img.get_size()
            img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
        return img
    except:
        # Fallback if image is missing
        s = pygame.Surface((50, 50))
        s.fill((255, 0, 255))
        return s

SCALE = 2 
# Rifle Assets
walkright = [load_img(f'R{i}.png', SCALE) for i in range(1, 10)]
walkleft  = [load_img(f'L{i}.png', SCALE) for i in range(1, 10)]
standRight = load_img('standR.png', SCALE)
standLeft  = load_img('standL.png', SCALE)

# Pistol Assets
pistole_walkR = [load_img(f'pistoleR{i}.png', SCALE) for i in range(1, 12)]
pistole_walkL = [load_img(f'pistoleL{i}.png', SCALE) for i in range(1, 12)]
pistole_standR = load_img('pistolestandR.png', SCALE)
pistole_standL = load_img('pistolestandL.png', SCALE)

# Transitions
to_pistoleR = [load_img(f'topistoleR{i}.png', SCALE) for i in range(1, 7)]
to_pistoleL = [load_img(f'topistoleL{i}.png', SCALE) for i in range(1, 7)]
to_rifleR = [load_img(f'torifleR{i}.png', SCALE) for i in range(1, 7)]
to_rifleL = [load_img(f'torifleL{i}.png', SCALE) for i in range(1, 7)]

# Reload Assets
reloadRight = [load_img(f'reloadR{i}.png', SCALE) for i in range(1, 9)]
reloadLeft = [load_img(f'reloadL{i}.png', SCALE) for i in range(1, 9)]
pistol_reloadR = [load_img(f'preloadR{i}.png', SCALE) for i in range(1, 9)]
pistol_reloadL = [load_img(f'preloadL{i}.png', SCALE) for i in range(1, 9)]

bg = load_img("bg.jpg")
bg_top = load_img("bg_upper.jpg")
deathRight = [load_img(f'dieR{i}.png', SCALE) for i in range(1, 4)]
deathLeft = [load_img(f'dieL{i}.png', SCALE) for i in range(1, 4)]
bulletRight = load_img("bulletR.png")
bulletLeft = load_img("bulletL.png")

# --- SOUNDS ---
try:
    bulletsound = pygame.mixer.Sound(os.path.join(base_path, 'gunshot.wav'))
    hitsound = pygame.mixer.Sound(os.path.join(base_path, 'gun-hitting.wav'))
    deathscream = pygame.mixer.Sound(os.path.join(base_path, 'dscream.wav'))
    reloadsound = pygame.mixer.Sound(os.path.join(base_path, 'reloads.wav')) 
    pygame.mixer.music.load(os.path.join(base_path, 'bg1-music1.mp3'))
    pygame.mixer.music.play(-1)
except Exception as e: 
    print(f"Sound Error: {e}")

# --- GLOBALS ---#
WORLD_WIDTH = 4000
WORLD_HEIGHT = 2000   
GROUND_Y = WORLD_HEIGHT - 100 
GRAVITY = 0.9
RIFLE_MAG = 40
PISTOL_MAG = 10
ZOOM = 1.0
MIN_ZOOM = 0.5
MAX_ZOOM = 2.0
ZOOM_SPEED = 0.1




# These are placed at different heights to act as a staircase
steps = [
    pygame.Rect(150, 1420, 100, 20), # First step
    pygame.Rect(300, 1360, 100, 20), # Second step
]

obstacles = [
    pygame.Rect(600, 1350, 250, 40),
    pygame.Rect(1100, 1300, 200, 40),
    pygame.Rect(800, 1150, 200, 40),
    pygame.Rect(500, 1000, 250, 40),
    pygame.Rect(200, 850, 200, 40),
    pygame.Rect(1200, 800, 300, 40)
]
steam_particles = []
DISABLED_ELEVATORS = [0, 2]
lamps = [(400, 1000), (900, 1000), (1500, 1000)] 
lamp_wire_length = 100
dust_particles = []
spark_particles = []
world_surface = pygame.Surface((WORLD_WIDTH,  WORLD_HEIGHT))


# --- PREORDAINED ENEMY ZONES ---
# Format: (x, y, type) - type could be "regular", "sniper", or "shotgun"
"""preordained_enemies = [
    (400, GROUND_Y - 64*SCALE, "regular"),
    (1500, GROUND_Y - 64*SCALE, "shotgun"),
    (2200, 200, "sniper"), # A sniper on a high platform
    (3000, GROUND_Y - 64*SCALE, "regular")
    
]"""""

class player(object):
    def __init__(self, x, y, width, height):
        self.x, self.y, self.width, self.height = x, y, width, height
        self.vel, self.vel_y = 7, 0
        self.on_ground, self.jump_count = False, 0
        self.left, self.right, self.stand = False, False, True
        self.walkcount = 0
        self.health, self.maxhealth = 10, 10
        self.dead, self.deathCount = False, 0
        self.reloadCount = 0
        self.muzzle_flash, self.hit_flash = 0, 0
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)
        self.weapon = "rifle" 
        self.switching = False
        self.switchCount = 0
        self.rifle_ammo = RIFLE_MAG
        self.pistol_ammo = PISTOL_MAG
        self.stun_timer = 0
        

    def draw(self, win, sx, sy, cx, cy):
        draw_x, draw_y = self.x - cx + sx, self.y - cy + sy
        img = standRight 
        if self.dead:
            if self.deathCount < 9:
                img = deathLeft[self.deathCount // 3] if self.left else deathRight[self.deathCount // 3]
                self.deathCount += 1
            else:
                img = deathLeft[2] if self.left else deathRight[2]
                global game_over
                game_over = True
        elif self.switching:
            idx = min(self.switchCount // 2, 5) 
            img = (to_pistoleL[idx] if self.left else to_pistoleR[idx]) if self.weapon == "pistol" else (to_rifleL[idx] if self.left else to_rifleR[idx])
            self.switchCount += 1
            if self.switchCount >= 12: 
                self.switching = False
                self.switchCount = 0
        elif reloading:
            frames = (reloadLeft if self.left else reloadRight) if self.weapon == "rifle" else (pistol_reloadL if self.left else pistol_reloadR)
            frame_index = min(self.reloadCount // 4, len(frames) - 1)
            img = frames[frame_index]
            self.reloadCount += 1
        elif not self.stand:
            if self.weapon == "rifle":
                img = walkleft[self.walkcount // 3] if self.left else walkright[self.walkcount // 3]
                self.walkcount = (self.walkcount + 1) % 27
            else:
                img = pistole_walkL[self.walkcount // 2] if self.left else pistole_walkR[self.walkcount // 2]
                self.walkcount = (self.walkcount + 1) % 22
        else:
            img = (standLeft if self.left else standRight) if self.weapon == "rifle" else (pistole_standL if self.left else pistole_standR)

        win.blit(img, (draw_x, draw_y))
        if self.hit_flash > 0:
            flash_surf = img.copy()
            flash_surf.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
            win.blit(flash_surf, (draw_x, draw_y))
            self.hit_flash -= 1
        pygame.draw.rect(win, (255, 0, 0), (draw_x, draw_y - 15, 40, 8))
        pygame.draw.rect(win, (0, 255, 0), (draw_x, draw_y - 15, max(0, 40 * (self.health / self.maxhealth)), 8))
        if self.muzzle_flash > 0:
            fx = draw_x - 5 if self.left else draw_x + self.width + 3
            fy = draw_y + 30 
            pygame.draw.circle(win, (255, 255, 0), (int(fx), int(fy)), 8)
            pygame.draw.circle(win, (255, 150, 0), (int(fx), int(fy)), 5)
            self.muzzle_flash -= 1

    def stomp_jump(self):
        self.vel_y = -12  # Bounce the player up
        self.jump_count = 1  # Allow one more jump in mid-air if desired        

    def hit(self):
        global shake_timer
        if self.health > 0: 
            self.health -= 1
            shake_timer, self.hit_flash = 5, 3
            if self.health <= 0: self.dead = True

    def draw_on_world(self, surface):
        # Determine the image frame based on state (similar to your old logic)
        img = standRight 
        if self.dead:
            idx = min(self.deathCount // 3, 2)
            img = deathLeft[idx] if self.left else deathRight[idx]
            self.deathCount += 1
            if self.deathCount >= 9: global game_over; game_over = True
        elif self.switching:
            idx = min(self.switchCount // 2, 5)
            img = (to_pistoleL[idx] if self.left else to_pistoleR[idx]) if self.weapon == "pistol" else (to_rifleL[idx] if self.left else to_rifleR[idx])
            self.switchCount += 1
            if self.switchCount >= 12: self.switching, self.switchCount = False, 0
        elif reloading:
            frames = (reloadLeft if self.left else reloadRight) if self.weapon == "rifle" else (pistol_reloadL if self.left else pistol_reloadR)
            img = frames[min(self.reloadCount // 4, len(frames)-1)]
            self.reloadCount += 1
        elif not self.stand:
            if self.weapon == "rifle":
                img = walkleft[self.walkcount // 3] if self.left else walkright[self.walkcount // 3]
                self.walkcount = (self.walkcount + 1) % 27
            else:
                img = pistole_walkL[self.walkcount // 2] if self.left else pistole_walkR[self.walkcount // 2]
                self.walkcount = (self.walkcount + 1) % 22
        else:
            img = (standLeft if self.left else standRight) if self.weapon == "rifle" else (pistole_standL if self.left else pistole_standR)

        # Draw character
        surface.blit(img, (self.x, self.y))

        # Red Flash for damage
        if self.hit_flash > 0:
            flash_surf = img.copy()
            flash_surf.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(flash_surf, (self.x, self.y))
            self.hit_flash -= 1

        # Health Bar (Drawn above head in world space)
        pygame.draw.rect(surface, (255, 0, 0), (self.x, self.y - 15, 40, 8))
        pygame.draw.rect(surface, (0, 255, 0), (self.x, self.y - 15, max(0, 40 * (self.health / self.maxhealth)), 8))

        # Muzzle Flash
        if self.muzzle_flash > 0:
            fx = self.x - 5 if self.left else self.x + self.width + 3
            fy = self.y + 30 
            pygame.draw.circle(surface, (255, 255, 0), (int(fx), int(fy)), 8)
            pygame.draw.circle(surface, (255, 150, 0), (int(fx), int(fy)), 5)
            self.muzzle_flash -= 1        

class projectile(object):
    def __init__(self, x, y, face, weapon_type="rifle", is_enemy=False):
        self.x, self.y, self.face, self.is_enemy = x, y, face, is_enemy
        self.weapon_type = weapon_type
        self.start_x = x # Ensure this is always set
        
        if not is_enemy:
            self.vel = 18 * face
            self.image = bulletRight if face == 1 else bulletLeft
            self.rect = self.image.get_rect(topleft=(x, y))
            self.max_distance = 700 
            self.alpha = 255
        else:
            self.vel_x = 10 * face if weapon_type != "sniper" else 0 
            self.vel_y = 0
            self.rad = 6
            self.rect = pygame.Rect(x - 6, y - 6, 12, 12)
            self.max_distance = 1200 # Give them range

    def draw(self, win, sx, sy, cx, cy):
        if not self.is_enemy:
            win.blit(self.image, (self.x - cx + sx, self.y - cy + sy))
        else:
            pygame.draw.circle(win, (0, 0, 255), (int(self.x - cx + sx), int(self.y - cy + sy)), self.rad)

    def draw_on_world(self, surface):
        if not self.is_enemy:
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.circle(surface, (0, 0, 255), (int(self.x), int(self.y)), self.rad)        

class enemy(object):
    walkRightEnemy = [load_img(f"R{i}E.png", SCALE) for i in range(1, 9)]
    walkLeftEnemy = [load_img(f"L{i}E.png", SCALE) for i in range(1, 9)]
    standRightEnemy = load_img("standRE.png", SCALE)
    standLeftEnemy = load_img("standLE.png", SCALE)
  

    def __init__(self, x, y, width, height):
        self.x, self.y, self.width, self.height = x, y, width, height
        self.speed = random.randint(3, 5)
        self.vel, self.walkcount = 1, 0
        self.health, self.visible = 100, True
        self.state, self.attack_range, self.stop_distance = "idle", 650, 150
        self.attack_cooldown = random.randint(10, 30)
        self.hitbox = pygame.Rect(self.x, self.y, width, height)
        self.knockback_vel_x = 0
        self.knockback_vel_y = 0
        self.stun_timer = 0
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)
       

    def draw(self, win, sx, sy, cx, cy):
        if not self.visible: return
        draw_x, draw_y = self.x - cx + sx, self.y - cy + sy
        img = (self.standRightEnemy if self.vel > 0 else self.standLeftEnemy) if (game_over or self.state in ["attacking", "idle"]) else (self.walkRightEnemy[self.walkcount // 3] if self.vel > 0 else self.walkLeftEnemy[self.walkcount // 3])
        if not (game_over or self.state in ["attacking", "idle"]): self.walkcount = (self.walkcount + 1) % 24
        win.blit(img, (draw_x, draw_y))
      
        pygame.draw.rect(win, (255, 0, 0), (draw_x, draw_y - 20, self.width, 8))
        pygame.draw.rect(win, (0, 255, 0), (draw_x, draw_y - 20, max(0, self.width * (self.health / 100)), 8))

    def draw_on_world(self, surface):
        if not self.visible: return
        img = (self.standRightEnemy if self.vel > 0 else self.standLeftEnemy) if (game_over or self.state in ["attacking", "idle"]) else (self.walkRightEnemy[self.walkcount // 3] if self.vel > 0 else self.walkLeftEnemy[self.walkcount // 3])
        if not (game_over or self.state in ["attacking", "idle"]): self.walkcount = (self.walkcount + 1) % 24
        surface.blit(img, (self.x, self.y))
         # Health bar
        pygame.draw.rect(surface, (255, 0, 0), (self.x, self.y - 20, self.width, 8))
        pygame.draw.rect(surface, (0, 255, 0), (self.x, self.y - 20, max(0, self.width * (self.health / 100)), 8))    

    def resolve_enemy_collisions(all_enemies):
        for i, e1 in enumerate(all_enemies):
            for e2 in all_enemies[i+1:]:
                if e1.hitbox.colliderect(e2.hitbox):

                    overlap = e1.hitbox.clip(e2.hitbox)

                # horizontal separation
                    if overlap.width < overlap.height:
                        if e1.hitbox.centerx < e2.hitbox.centerx:
                            e1.x -= overlap.width // 2
                            e2.x += overlap.width // 2
                        else:
                            e1.x += overlap.width // 2
                            e2.x -= overlap.width // 2

                # vertical separation
                    else:
                        if e1.hitbox.centery < e2.hitbox.centery:
                            e1.y -= overlap.height // 2
                            e2.y += overlap.height // 2
                        else:
                            e1.y += overlap.height // 2
                            e2.y -= overlap.height // 2    

                            

    def move(self, player_obj, all_enemies, all_obstacles):

        self.hitbox.x = self.x
        self.hitbox.y = self.y

        if not self.visible or game_over:
            self.state = "idle"
            return

        if self.stun_timer > 0:
            self.stun_timer -= 1
            return
     
    # ---------------- KNOCKBACK ----------------
        if abs(self.knockback_vel_x) > 0.1 or abs(self.knockback_vel_y) > 0.1:

            self.x += self.knockback_vel_x
            self.y += self.knockback_vel_y

            self.knockback_vel_y += GRAVITY
            self.knockback_vel_x *= 0.8

            if abs(self.knockback_vel_x) < 0.3:
                self.knockback_vel_x = 0

            if self.y + self.height >= GROUND_Y:
                self.y = GROUND_Y - self.height
                self.knockback_vel_y = 0

            enemy_rect = pygame.Rect(self.x, self.y, self.width, self.height)

            enemy_rect.x += self.knockback_vel_x
            old_x = enemy_rect.x

            enemy_rect = resolve_horizontal_collision(enemy_rect, self.knockback_vel_x, all_obstacles)

            self.x = enemy_rect.x

            if enemy_rect.x != old_x:
                self.knockback_vel_x = 0

            self.x = max(0, min(self.x, WORLD_WIDTH - self.width))
            return

    # ---------------- PLAYER DISTANCE ----------------
        dist_x = player_obj.x - self.x

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    # ---------------- ENEMY STACK PREVENTION ----------------
        for other in all_enemies:
            if other != self and other.visible:
                if 0 < (other.x - self.x) * (1 if dist_x > 0 else -1) < 75:
                    self.state = "idle"
                    return

    # ---------------- AI BEHAVIOR ----------------
        if abs(dist_x) < 35:
            self.state = "attacking"
            self.vel = 1 if dist_x > 0 else -1

        elif abs(dist_x) < self.attack_range:

            if self.has_line_of_sight(player_obj):

                if abs(dist_x) > self.stop_distance:
                    self.state = "chasing"
                    self.vel = 1 if dist_x > 0 else -1
                else:
                    self.state = "attacking"
                    self.vel = 1 if dist_x > 0 else -1

            else:
                self.state = "chasing"
                self.vel = 1 if dist_x > 0 else -1

        else:
            self.state =  "patrolling"

        # ---------------- PATROL SYSTEM ----------------
            if hasattr(self, "patrol_min"):

                self.x += self.vel * self.speed

                if self.x <= self.patrol_min:
                    self.x = self.patrol_min
                    self.vel = 1

                elif self.x >= self.patrol_max:
                    self.x = self.patrol_max
                    self.vel = -1

    # ---------------- MOVEMENT ----------------
        if self.state == "chasing":

            move_x = self.speed * self.vel

            enemy_rect = pygame.Rect(self.x, self.y, self.width, self.height)
            enemy_rect.x += move_x

            enemy_rect = resolve_horizontal_collision(enemy_rect, move_x, all_obstacles)

            self.x = enemy_rect.x
       

    # ---------------- WORLD LIMITS ----------------
         
        self.x = max(0, min(self.x, WORLD_WIDTH - self.width))
        self.hitbox.x = self.x
        self.hitbox.y = self.y
   
       
    def has_line_of_sight(self, target):
        if abs(target.y - self.y) > 100: return False
        start, end = (self.x + self.width//2, self.y + 40), (target.x + target.width//2, target.y + 40)
        for rect in obstacles:
            if rect.clipline(start, end): return False
        return True
    
    def check_player_collision(self, player_obj):

        if self.hitbox.colliderect(player_obj.hitbox):

            overlap = self.hitbox.clip(player_obj.hitbox)

            if overlap.width < overlap.height:
            # Horizontal push
                if self.x < player_obj.x:
                    player_obj.x += overlap.width
                else:
                    player_obj.x -= overlap.width
            else:
            # Vertical push (optional)
                if self.y < player_obj.y:
                    player_obj.y += overlap.height
                else:
                    player_obj.y -= overlap.height

        # Update player hitbox after move
            player_obj.hitbox.x = player_obj.x
            player_obj.hitbox.y = player_obj.y

    def hit(self, dmg_amount, direction, knockback_force, player_obj):
        global score
        self.health -= dmg_amount
        self.knockback_vel_x = direction * knockback_force
        self.knockback_vel_y = -knockback_force * 0.4
        self.stun_timer = 5
        if self.health <= 0:
            if self.visible:
                score += 10
                player_obj.health = min(player_obj.maxhealth, player_obj.health + 1)
            self.visible = False
            try: deathscream.play()
            except: pass

class SniperEnemy(enemy):
    sniperRight = [load_img(f"PtR{i}.png", SCALE) for i in range(1, 13)]
    sniperLeft  = [load_img(f"PtL{i}.png", SCALE) for i in range(1, 13)]
    sniperStandR = load_img("standSR.png", SCALE)
    sniperStandL = load_img("standSL.png", SCALE)
    sniperAimDownR = load_img("aimDownR.png", SCALE)
    sniperAimDownL = load_img("aimDownL.png", SCALE)

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height)
        self.health = 60
        self.attack_range = 1200   # VERY long range
        self.stop_distance = 600   # Doesn't need to get close
        self.aim_timer = 0
        self.memory_timer = 0
        self.memory_duration = 120
        self.aiming_down = False

    def draw(self, win, sx, sy, cx, cy):
        if not self.visible:
            return   
        draw_x = self.x - cx + sx
        draw_y = self.y - cy + sy

    # Walking animation
        if self.state == "aiming":
            if self.aiming_down:
                img = self.sniperAimDownR if self.vel > 0 else self.sniperAimDownL
            else:
                img = self.sniperStandR if self.vel > 0 else self.sniperStandL
        elif self.state == "patrolling":
            frames = self.sniperRight if self.vel > 0 else self.sniperLeft
            img = frames[self.walkcount // 6]
            self.walkcount = (self.walkcount + 1) % (len(frames) * 6)
        else:
            img = self.sniperStandR if self.vel > 0 else self.sniperStandL
        win.blit(img, (draw_x, draw_y))

        pygame.draw.rect(win, (255,0,0), (draw_x, draw_y-20, self.width, 6))
        pygame.draw.rect(win, (0,255,0),
                       (draw_x, draw_y-20,
                        self.width * (self.health/60), 6))

       

    def draw_on_world(self, surface):
        if not self.visible:
            return

    # Choose sprite based on state
        if self.state == "patrolling":
            frames = self.sniperRight if self.vel > 0 else self.sniperLeft
            img = frames[self.walkcount // 6]
            self.walkcount = (self.walkcount + 1) % (len(frames) * 6)
        else:
            img = self.sniperStandR if self.vel > 0 else self.sniperStandL

    # Draw sniper to world surface
        surface.blit(img, (self.x, self.y))

    # Health bar
        pygame.draw.rect(surface, (255, 0, 0),
                        (self.x, self.y - 20, self.width, 6))
        pygame.draw.rect(surface, (0, 255, 0),
                        (self.x, self.y - 20,
                         self.width * (self.health / 60), 6))

    # Update hitbox
    

    def move(self, player_obj, all_enemies, all_obstacles):
        if not self.visible or game_over:
            return

    # Update hitbox
        self.hitbox.x = self.x
        self.hitbox.y = self.y

        distance = abs(player_obj.x - self.x)

        can_see_player = (
            distance < self.attack_range and
            self.has_line_of_sight(player_obj)
        )

     # --- MEMORY SYSTEM ---
        if can_see_player:
            self.memory_timer = self.memory_duration
        elif self.memory_timer > 0:
            self.memory_timer -= 1

    # --- AIMING STATE ---
        if self.memory_timer > 0:

            self.state = "aiming"
            self.aiming_down = player_obj.y > self.y + 20

        # Face player
            dx = (player_obj.x + player_obj.width // 2) - (self.x + self.width // 2)

            if abs(dx) > 10:   # dead zone to prevent jitter
                self.vel = 1 if dx > 0 else -1

            self.aim_timer += 1

        # Faster shooting (recommended tweak)
            if self.aim_timer > 25 and self.attack_cooldown == 0:

                dx = (player_obj.x + player_obj.width // 2) - (self.x + self.width // 2)
                dy = (player_obj.y + player_obj.height // 2) - (self.y + 35)

                distance = (dx**2 + dy**2) ** 0.5
                if distance == 0:
                    distance = 1

                dx /= distance
                dy /= distance

                bullet = projectile(
                    self.x + self.width // 2,
                    self.y + 35,
                     1,
                    "sniper",
                    True
                )

                bullet.vel_x = dx * 12
                bullet.vel_y = dy * 12
        
                enemy_bullets.append(bullet)

                self.attack_cooldown = 45
                self.aim_timer = 0

        # Stop movement while aiming
            if self.attack_cooldown > 0:
                self.attack_cooldown -= 1

            return  # IMPORTANT: only return while aiming

    # --- PATROLLING STATE ---
        self.state = "patrolling"
        self.aim_timer = 0

        if hasattr(self, "platform_left"):

            self.x += self.vel * 2

            if self.x <= self.platform_left:
                self.x = self.platform_left
                self.vel = 1
            elif self.x + self.width >= self.platform_right:
                self.x = self.platform_right - self.width
                self.vel = -1

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

        for other in all_enemies: 
            if other != self and other.visible:  
                if self.hitbox.colliderect(other.hitbox): 
                    if self.x < other.x: self.x -= 3 
                    else: self.x += 3    

class ShotgunEnemy(enemy):

    shotgunRight = [load_img(f"sER{i}.png", SCALE) for i in range(1, 12)]
    shotgunLeft  = [load_img(f"sEL{i}.png", SCALE) for i in range(1, 12)]

    shotgunStandR = load_img("sEstandR.png", SCALE)
    shotgunStandL = load_img("sEstandL.png", SCALE)

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height)

        self.health = 120
        self.attack_range = 180
        self.stop_distance = 140

        self.walkcount = 0
        self.attack_timer = 0

     

    def draw(self, win, sx, sy, cx, cy):

        if not self.visible:
            return

        draw_x = self.x - cx + sx
        draw_y = self.y - cy + sy

        if self.state == "chasing":

            frames = self.shotgunRight if self.vel > 0 else self.shotgunLeft
            img = frames[self.walkcount // 6]

            self.walkcount = (self.walkcount + 1) % (len(frames) * 6)

        else:
            img = self.shotgunStandR if self.vel > 0 else self.shotgunStandL

        win.blit(img, (draw_x, draw_y))

        pygame.draw.rect(win,(255,0,0),(draw_x,draw_y-20,self.width,6))
        pygame.draw.rect(win,(0,255,0),
             (draw_x,draw_y-20,self.width*(self.health/120),6))
        
    def draw_on_world(self, surface):

        if not self.visible:
            return

        if self.state == "chasing":
            frames = self.shotgunRight if self.vel > 0 else self.shotgunLeft
            img = frames[self.walkcount // 6]
            self.walkcount = (self.walkcount + 1) % (len(frames) * 6)
        else:
            img = self.shotgunStandR if self.vel > 0 else self.shotgunStandL

        surface.blit(img, (self.x, self.y))

        pygame.draw.rect(surface,(255,0,0),(self.x,self.y-20,self.width,6))
        pygame.draw.rect(surface,(0,255,0),
            (self.x,self.y-20,self.width*(self.health/120),6))    

    def move(self, player_obj, all_enemies, all_obstacles):

        if not self.visible or game_over:
            return

        self.hitbox.x = self.x
        self.hitbox.y = self.y

        dx = player_obj.x - self.x
        distance = abs(dx)

    # Face player
        self.vel = 1 if dx > 0 else -1

    # --- CHASE PLAYER ---
        if distance > self.stop_distance:

            self.state = "chasing"

            speed = 2
            move_x = speed * self.vel

            enemy_rect = pygame.Rect(self.x, self.y, self.width, self.height)
            enemy_rect.x += move_x

            enemy_rect = resolve_horizontal_collision(enemy_rect, move_x, all_obstacles)

            self.x = enemy_rect.x

        else:

            self.state = "attacking"

            self.attack_timer += 1

            if self.attack_timer > 40 and self.attack_cooldown == 0:

                self.shoot(player_obj)

                self.attack_timer = 0
                self.attack_cooldown = 60

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1   
        self.x = max(0, min(self.x, WORLD_WIDTH - self.width))    

    def shoot(self, player_obj):

        for i in range(5):

            spread = random.uniform(-0.3,0.3)

            dx = player_obj.x - self.x
            direction = 1 if dx > 0 else -1

            bullet = projectile(
                self.x + self.width//2,
                self.y + 35,
                direction,
                "shotgun",
                True
            )

            bullet.vel_x = direction * 10 + spread * 5
            bullet.vel_y = spread * 6

            enemy_bullets.append(bullet)         

    
class BloodParticle:
    def __init__(self, x, y, direction):
        self.x, self.y = x, y
        self.vel_x, self.vel_y = random.uniform(2, 6) * direction, random.uniform(-3, 1)
        self.life = random.randint(10, 20)
    def update(self):
        self.x += self.vel_x; self.y += self.vel_y; self.vel_y += 0.3; self.life -= 1
    def draw(self, win, sx, sy, cx, cy):
        pygame.draw.circle(win, (150, 0, 0), (int(self.x - cx + sx), int(self.y - cy + sy)), 3)
    def draw_on_world(self, surface):
        pygame.draw.circle(surface, (150, 0, 0), (int(self.x), int(self.y)), 3)    

class BackgroundPipe:
   
    def __init__(self, x, y, length, width=25, horizontal=True, parallax=0.5):
        self.x = x
        self.y = y
        self.length = length
        self.width = width
        self.horizontal = horizontal
        self.parallax = parallax # 1.0 = moves with platforms, 0.5 = moves slower
        
        # Color Palette
        self.base_color = (80, 50, 30)   # Deep rust brown
        self.accent_color = (120, 60, 20) # Oxidized orange
        self.shadow_color = (40, 25, 15)  # Dark crevices
  

    def draw(self, surface):

        draw_x = self.x
        draw_y = self.y

        if self.horizontal:
            pygame.draw.rect(surface, self.base_color, (draw_x, draw_y, self.length, self.width))
            pygame.draw.rect(surface, self.accent_color, (draw_x, draw_y, self.length, self.width // 4))
            pygame.draw.rect(surface, self.shadow_color, (draw_x, draw_y + (self.width * 0.75), self.length, self.width // 4))

            for i in range(0, self.length, 120):
                pygame.draw.rect(surface, self.shadow_color, (draw_x + i, draw_y - 3, 10, self.width + 6))

        else:
            pygame.draw.rect(surface, self.base_color, (draw_x, draw_y, self.width, self.length))
            pygame.draw.rect(surface, self.accent_color, (draw_x, draw_y, self.width // 4, self.length))
            pygame.draw.rect(surface, self.shadow_color, (draw_x + (self.width * 0.75), draw_y, self.width // 4, self.length))

            for i in range(0, self.length, 120):
                pygame.draw.rect(surface, self.shadow_color, (draw_x - 3, draw_y + i, self.width + 6, 10))

bg_pipes = [
    BackgroundPipe(300, 1000, 700, horizontal=False, parallax=0.6),
    BackgroundPipe(1400, 1000, 600, horizontal=False, parallax=0.7),
    BackgroundPipe(3500, 1000, 600, horizontal=False, parallax=0.7),
    BackgroundPipe(0, 1100, 3500, width=40, horizontal=True, parallax=0.4)
        ]                 
class Boiler:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.hitbox = pygame.Rect(x, y, width, height)

    def draw(self, surface):

    # UPDATE HITBOX
        tank_offset = 20
        tank_y = self.y - tank_offset

        side_margin = self.height // 2   

        self.hitbox.x = self.x - side_margin
        self.hitbox.y = tank_y
        self.hitbox.width = self.width + side_margin*2
        self.hitbox.height = self.height
    # main tank
        pygame.draw.rect(surface, (70,75,80), (self.x, tank_y, self.width, self.height))

    # rounded ends
        pygame.draw.circle(surface, (70,75,80), (self.x, tank_y + self.height//2), self.height//2)
        pygame.draw.circle(surface, (70,75,80), (self.x + self.width, tank_y + self.height//2), self.height//2)
  
    # seam
        pygame.draw.rect(surface, (50,55,60), (self.x, tank_y, self.width, 12))

    # --------------------
    # LEGS
    # --------------------
        leg_height = 20

        pygame.draw.rect(surface,(60,60,60),
            (self.x+20, tank_y+self.height, 10, leg_height))

        pygame.draw.rect(surface,(60,60,60),
            (self.x+self.width-30, tank_y+self.height, 10, leg_height))

    # feet
        pygame.draw.rect(surface,(40,40,40),
            (self.x+15, tank_y+self.height+leg_height, 20, 5))

        pygame.draw.rect(surface,(40,40,40),
            (self.x+self.width-35, tank_y+self.height+leg_height, 20, 5))

    # --------------------
    # GAUGE
    # --------------------
        gauge_x = self.x + self.width//3
        gauge_y = tank_y + 15

        pygame.draw.circle(surface,(220,220,220),(gauge_x,gauge_y),8)
        pygame.draw.circle(surface,(50,50,50),(gauge_x,gauge_y),8,2)

        pygame.draw.line(surface,(200,50,50),
            (gauge_x,gauge_y),
            (gauge_x+5,gauge_y-3),2)
         
boilers = [
    Boiler(800, GROUND_Y - 100, 120, 100),
    Boiler(2200, GROUND_Y - 120, 150, 120)
]            
class SparkParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vel_x = random.uniform(-3, 3)
        self.vel_y = random.uniform(-5, -1)
        self.life = random.randint(10, 20)

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.3
        self.life -= 1

    def draw_on_world(self, surface):
        pygame.draw.circle(surface, (255, 200, 50), (int(self.x), int(self.y)), 2)

#------------------------------------------------------------------------#
class Elevator:

    def __init__(self,x,top_y,bottom_y):

        self.x = x
        self.y = top_y
        self.top_y = top_y
        self.bottom_y = bottom_y

        self.width = 120
        self.height = 20

        self.speed = 2
        self.direction = 1

        self.rect = pygame.Rect(self.x,self.y,self.width,self.height)
        

    def update(self):

        self.y += self.speed * self.direction

        if self.y > self.bottom_y:
            self.y = self.bottom_y
            self.direction = -1

        if self.y < self.top_y:
            self.y = self.top_y
            self.direction = 1

        self.rect.y = self.y

    def draw(self, surface):

    # -------- PLATFORM BASE (heavy steel) --------
        pygame.draw.rect(surface, (60, 60, 65), self.rect)

    # Metal top plate
        top_plate = pygame.Rect(self.x, self.y, self.width, 6)
        pygame.draw.rect(surface, (120, 120, 125), top_plate)

    # -------- DIAMOND PLATE STYLE BOLTS --------
        bolt_spacing = 40
        for i in range(self.x + 20, self.x + self.width - 20, bolt_spacing):
            pygame.draw.circle(surface, (170,170,170), (i, self.y + 12), 3)

    # -------- WARNING STRIPES --------
        stripe_w = 20
        for i in range(0, self.width, stripe_w):
            if (i // stripe_w) % 2 == 0:
                stripe = pygame.Rect(self.x + i, self.y + self.height - 8, stripe_w, 8)
                pygame.draw.rect(surface, (230, 200, 40), stripe)

    # -------- SAFETY CAGE / RAILS --------
        rail_color = (45,45,45)
        rail_height = 40

    # left rail
        pygame.draw.line(surface, rail_color,
                     (self.x + 5, self.y),
                     (self.x + 5, self.y - rail_height), 5)

    # right rail
        pygame.draw.line(surface, rail_color,
                     (self.x + self.width - 5, self.y),
                     (self.x + self.width - 5, self.y - rail_height), 5)

    # top rail bar
        pygame.draw.line(surface, rail_color,
                     (self.x + 5, self.y - rail_height),
                     (self.x + self.width - 5, self.y - rail_height), 4)

    # middle cage bar
        pygame.draw.line(surface, rail_color,
                     (self.x + 5, self.y - rail_height//2),
                     (self.x + self.width - 5, self.y - rail_height//2), 3)

    # -------- LIFTING CABLES --------
        cable_color = (25,25,25)

        pygame.draw.line(surface, cable_color,
                     (self.x + 20, 0),
                     (self.x + 20, self.y - rail_height), 6)

        pygame.draw.line(surface, cable_color,
                     (self.x + self.width - 20, 0),
                     (self.x + self.width - 20, self.y - rail_height), 6)

    # -------- PULLEY HOUSING --------
        housing = pygame.Rect(self.x + self.width//2 - 25, self.y - rail_height - 15, 50, 15)
        pygame.draw.rect(surface, (80,80,85), housing)

    # pulley wheels
        pygame.draw.circle(surface, (140,140,140),
                       (self.x + self.width//2 - 12, self.y - rail_height - 7), 5)

        pygame.draw.circle(surface, (140,140,140),
                       (self.x + self.width//2 + 12, self.y - rail_height - 7), 5)
#------------------------------------------------------------------------------------
class Catwalk:
    def __init__(self, y_pos):
        self.y = y_pos
        self.height = 30
        self.width = WORLD_WIDTH
        self.rect = pygame.Rect(0, self.y, self.width, self.height)

        self.pillars = [pygame.Rect(x, self.y + self.height, 20, WORLD_HEIGHT - self.y)
                        for x in range(200, WORLD_WIDTH, 600)]

    def draw(self, surface):

    # Draw pillars
        for pillar in self.pillars:
            pygame.draw.rect(surface, (40,40,45), pillar)
            pygame.draw.line(surface,(60,60,65),
            (pillar.x,pillar.y),
            (pillar.x,pillar.bottom),2)

    # Draw main platform
        pygame.draw.rect(surface,(50,50,55),self.rect)

    # Railings
        rail_top = self.y - 40
        pygame.draw.line(surface,(80,70,60),
            (0,rail_top),(WORLD_WIDTH,rail_top),3)

        for x in range(0,WORLD_WIDTH,40):
            pygame.draw.line(surface,(70,65,60),
                (x,rail_top),(x,self.y),2)

    # Metal grating
        for x in range(0,WORLD_WIDTH,15):
            pygame.draw.line(surface,(30,30,35),
               (x,self.y),(x,self.y+self.height),1)
            
            

main_catwalk = Catwalk(1000) 

catwalk_left = pygame.Rect(100, main_catwalk.y, 1700, 30)
catwalk_right = pygame.Rect(1800, main_catwalk.y, WORLD_WIDTH-2000, 30)
obstacles.append(catwalk_left)
obstacles.append(catwalk_right)          
#------------------------------------------------------------------------------------------------------
elevator = Elevator(
    60,
    main_catwalk.y - 20,
    GROUND_Y - 40
)

obstacles.append(elevator.rect)
#------------------------------------------------------------------------------------------------------ 
class PatrolZone:
    def __init__(self, x1, x2, y, enemy_type, count=1):
        self.x1 = x1
        self.x2 = x2
        self.y = y
        self.enemy_type = enemy_type
        self.count = count

def drop_to_ground(e, obstacles):

    test_rect = pygame.Rect(e.x, e.y, e.width, e.height)

    while test_rect.bottom < GROUND_Y:

        test_rect.y += 1

        for rect in obstacles:
            if test_rect.colliderect(rect):
                e.y = rect.top - e.height
                return

    e.y = GROUND_Y - e.height
patrol_zones = [

    # Ground patrol guards
    PatrolZone(400, 900, GROUND_Y - 115, "regular", 2),
    PatrolZone(1500, 2000, GROUND_Y - 115, "regular", 1),

    # Elevator guards
    PatrolZone(1500, 1650, GROUND_Y - 115, "shotgun", 1),
    PatrolZone(2000, 2150, GROUND_Y - 115, "shotgun", 1),

    # Snipers on railing
    PatrolZone(2200, 2400, 200, "sniper", 1),
    PatrolZone(2700, 2900, 200, "sniper", 1),
]                
placed_enemies = [

    # before the boiler
    ("regular", 250, GROUND_Y - 128, -1),
    ("regular", 600, GROUND_Y - 128, 1),
    ("regular", 2500, GROUND_Y - 128, 1),
    ("regular", 3800, GROUND_Y - 128, -1),
    ("regular", 3400, GROUND_Y - 128, 1),

    # shotgun guard near machinery
    ("shotgun", 1600, GROUND_Y - 128, -1),
    ("shotgun", 3000, GROUND_Y - 128, -1),

    # sniper on railing
    ("sniper", 2300, 200, -1),
]

"""def spawn_patrol_enemies():

    for zone in patrol_zones:

        for i in range(zone.count):

            # spread enemies inside the zone
            spawn_x = random.randint(zone.x1, zone.x2)
            spawn_y = zone.y

            if zone.enemy_type == "regular":
                e = enemy(spawn_x, spawn_y, 64*SCALE, 64*SCALE)

            elif zone.enemy_type == "sniper":
                e = SniperEnemy(spawn_x, spawn_y, 64*SCALE, 64*SCALE)

                # snipers patrol only the platform
                e.platform_left = zone.x1
                e.platform_right = zone.x2

            elif zone.enemy_type == "shotgun":
                e = ShotgunEnemy(spawn_x, spawn_y, 64*SCALE, 64*SCALE)

            

            # give patrol bounds
            e.patrol_min = zone.x1
            e.patrol_max = zone.x2
            e.vel = -1 if i % 2 else 1 
            drop_to_ground(e, obstacles)
            enemies.append(e)"""
            
def spawn_placed_enemies():

    for etype, x, y, direction in placed_enemies:

        if etype == "sniper":
            e = SniperEnemy(x, y, 64*SCALE, 64*SCALE)

        elif etype == "shotgun":
            e = ShotgunEnemy(x, y, 64*SCALE, 64*SCALE)

        else:
            e = enemy(x, y, 64*SCALE, 64*SCALE)
            e.patrol_min = x - 120
            e.patrol_max = x + 120

        e.vel = direction
        drop_to_ground(e, obstacles)
 

        enemies.append(e)
      

def spawn_boiler_steam(x, y):
    for _ in range(15):
        steam_particles.append({
            "x": x + random.randint(-10, 10),
            "y": y,
            "size": random.randint(6, 12),
            "vel_y": -random.uniform(1, 3),
            "life": 120
        })
        
def spawn_sparks(x, y):
    for _ in range(10):
        spark_particles.append(SparkParticle(x, y))


def redrawgamewindow(shake_x, shake_y ,t ,view_x):
    # 1. Prepare World Surface
   
    world_surface.fill((20, 30, 30))
    
    # Draw Background (Tiled)
    bg_w = bg.get_width()

    for i in range(0, WORLD_WIDTH // bg_w + 1):
        world_surface.blit(bg_top, (i * bg_w, 0))

    for i in range(0, WORLD_WIDTH // bg_w + 1):
        world_surface.blit(bg, (i * bg_w, 1000))



    win.fill((30, 30, 30)) # Dark warehouse grey
    main_catwalk.draw(world_surface)

    # 2. Draw Pipes (The background layer)
    for pipe in bg_pipes:
        pipe.draw(world_surface)    
    # --- CEILING RAFTERS ---
    rafter_color = (30, 30, 35)
    rafter_y = 1000 # Just above the visible screen top
    # --- INDUSTRIAL CONTROL BOXES ---
    # (x, y) coordinates for where the boxes are mounted on the wall
    control_box_locs = [(150, 1450), (900, 1200), (1600, 1400), (2300, 1500)]

    for bx, by in control_box_locs:
        # 1. Main Box Body (Dark Steel)
        box_rect = pygame.Rect(bx, by, 45, 60)
        pygame.draw.rect(world_surface, (50, 50, 55), box_rect)
        pygame.draw.rect(world_surface, (30, 30, 35), box_rect, 2) # Border
        
        # 2. The "Door" Panel (Slightly lighter with a handle)
        pygame.draw.rect(world_surface, (60, 60, 65), (bx + 5, by + 5, 35, 50))
        pygame.draw.rect(world_surface, (20, 20, 25), (bx + 32, by + 25, 4, 10)) # Handle

        # 3. Status Lights (The "LEDs")
        # Top Light: Blinking Red (using the 't' variable for timing)
        red_alpha = 255 if math.sin(t * 10) > 0 else 100
        pygame.draw.circle(world_surface, (red_alpha, 50, 50), (bx + 12, by + 12), 3)
        
        # Bottom Light: Solid Green
        pygame.draw.circle(world_surface, (50, 200, 50), (bx + 12, by + 22), 3)

        # 4. Connecting Conduit (A small pipe going into the ceiling or floor)
        pygame.draw.rect(world_surface, (40, 40, 45), (bx + 20, by - 20, 6, 20))

        if bx == 900:
            pygame.draw.line(world_surface, (20, 20, 25), (bx + 20, by + 60), (bx + 10, by + 110), 2)

    fan_locations = [(400, 1250), (2350, 1300)]
    
    for fan_x, fan_y in fan_locations:
        # 1. Outer Frame (The 'Hole' in the wall)
        pygame.draw.circle(world_surface, (20, 20, 22), (fan_x, fan_y), 65) # Dark interior
        pygame.draw.circle(world_surface, (50, 50, 55), (fan_x, fan_y), 65, 4) # Metal rim
        
        # 2. Spinning Blades
        # We use a loop to draw 3 or 4 blades
        num_blades = 4
        for i in range(num_blades):
            # Calculate rotation angle based on time 't'
            # Increase '10' to make it spin faster
            angle = math.radians((i * (360 // num_blades)) + (t * 150))
            
            # Calculate end point of the blade
            end_x = fan_x + math.cos(angle) * 58
            end_y = fan_y + math.sin(angle) * 58
            
            # Draw a thick line for the blade
            # Using a dark grey so it looks like it's in shadow
            pygame.draw.line(world_surface, (35, 35, 40), (fan_x, fan_y), (end_x, end_y), 18)

        # 3. Center Hub (The 'Motor' cap)
        pygame.draw.circle(world_surface, (45, 45, 50), (fan_x, fan_y), 12)
        pygame.draw.circle(world_surface, (25, 25, 30), (fan_x, fan_y), 12, 2)
        for grid_x in range(fan_x - 60, fan_x + 70, 20):
            pygame.draw.line(world_surface, (30, 30, 35), (grid_x, fan_y - 40), (grid_x, fan_y + 40), 1)     
    
    # Main Horizontal Beam
    pygame.draw.rect(world_surface, rafter_color, (0, rafter_y, WORLD_WIDTH, 60))
    # Bottom Trim of the rafter
    pygame.draw.rect(world_surface, (20, 20, 25), (0, rafter_y + 55, WORLD_WIDTH, 5))
    elevator.draw(world_surface)
    # Diagonal Lattice Supports (X-pattern)
    for x in range(0, WORLD_WIDTH, 200):
        # Draw an "X" brace between rafters
        pygame.draw.line(world_surface, (25, 25, 30), (x, rafter_y), (x + 200, rafter_y + 60), 4)
        pygame.draw.line(world_surface, (25, 25, 30), (x + 200, rafter_y), (x, rafter_y + 60), 4)
        # Vertical struts
        pygame.draw.rect(world_surface, (35, 35, 40), (x, rafter_y, 10, 60))

    wire_color = (15, 15, 18)

    for x_wire in range(100, WORLD_WIDTH, 600):
        # Draw a sagging curve (using a simple midpoint)
        start_p = (x_wire, rafter_y + 50)
        end_p = (x_wire + 300, rafter_y + 50)
        mid_p = (x_wire + 150, rafter_y + 90) # The "Sag" point
        
        # Draw two lines to simulate a curve
        pygame.draw.line(world_surface, wire_color, start_p, mid_p, 2)
        pygame.draw.line(world_surface, wire_color, mid_p, end_p, 2)
        
        # Occasionally add a "sparking" loose wire
        if x_wire == 700: 
             pygame.draw.line(world_surface, wire_color, (x_wire, rafter_y + 50), (x_wire - 20, rafter_y + 150), 2) 

    for lx, ly in lamps:
        # 1. Calculate the swing angle
        angle = math.sin(t * 0.9) * 0.35   # swing angle

        end_x = lx + math.sin(angle) * lamp_wire_length
        end_y = ly + lamp_wire_length    
        # 3. Draw the wire

        if random.random() < 0.08:
            dust_particles.append([
                end_x + random.randint(-60, 60),
                end_y + random.randint(0, 200),
                random.uniform(-0.2, 0.2),
                random.uniform(-0.4, -0.1),
                random.randint(40, 90)
            ])
        pygame.draw.line(world_surface, (60, 60, 65), (lx, ly), (end_x, end_y), 2)
    
        # 4. Draw the Lamp Head
        lamp_w = 30
        lamp_h = 18

        lamp_points = [
        (end_x - lamp_w//2, end_y - lamp_h//2),
        (end_x + lamp_w//2, end_y - lamp_h//2),
        (end_x + lamp_w//3, end_y + lamp_h//2),
        (end_x - lamp_w//3, end_y + lamp_h//2)
        ]

        pygame.draw.circle(world_surface, (45,45,50), (int(end_x), int(end_y)), 12)
        pygame.draw.rect(world_surface,(45,45,50),(end_x-12,end_y,24,8))
        pygame.draw.circle(world_surface,(255,240,180),(int(end_x),int(end_y)+2),3)

        # 5. THE SYNCED BEAM
        beam_width = 260
        beam_height = 800

       # Create the beam surface
        beam_surf = pygame.Surface((beam_width, beam_height), pygame.SRCALPHA)

         # Draw the layered gradient (pointing straight down initially)
        for i in range(8):
            width = beam_width - i * 25
            alpha = 35 - i * 4
            pygame.draw.polygon(
            beam_surf,
            (255, 245, 180, alpha),
            [
                (beam_width // 2, 0), # Top center (Pivot Point)
                ((beam_width - width) // 2, beam_height),
                ((beam_width + width) // 2, beam_height)
            ]
        )

           #   Apply flicker/brightness
        brightness = 0.85 + random.random() * 0.15
        beam_surf.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_MULT) # Reset/Clean fill

         # --- THE FIX ---
            # Convert radians to degrees. 
         # We use a negative sign because Pygame rotates CCW, but our angle increases CW.
        deg_angle = -math.degrees(angle)

         # Rotate the surface
        rotated_beam = pygame.transform.rotate(beam_surf, deg_angle)


        rect = rotated_beam.get_rect()
        offset = pygame.math.Vector2(0, beam_height // 2).rotate(-deg_angle)
        rect.center = (end_x, end_y) + offset

        world_surface.blit(rotated_beam, rect, special_flags=pygame.BLEND_RGBA_ADD)

    for i, to in enumerate(towers):

        if i in DISABLED_ELEVATORS:
            continue
        beam_color = (60, 60, 65)
        # Left Beam
        pygame.draw.rect(world_surface, beam_color, (to.x, to.top, 10, to.height))
        # Right Beam
        pygame.draw.rect(world_surface, beam_color, (to.right - 10, to.top, 10, to.height))
        
        # 2. Support Cross-Beams (X-pattern look)
        for y_off in range(int(to.top), int(GROUND_Y), 60):
            # Draw a horizontal brace
            pygame.draw.line(world_surface, (40, 40, 45), (to.x, y_off), (to.right, y_off), 2)
            # Optional: Draw a "cross" brace
            pygame.draw.line(world_surface, (35, 35, 40), (to.x, y_off), (to.right, y_off + 40), 1)

        # 3. Pulley Cables (The lines that "hold" the platform)
        cable_color = (20, 20, 20)
        pygame.draw.line(world_surface, cable_color, (to.centerx - 5, -500), (to.centerx - 5, to.top), 2)
        pygame.draw.line(world_surface, cable_color, (to.centerx + 5, -500), (to.centerx + 5, to.top), 2)

        # 4. Top Platform (The actual "Elevator Car")
        # Metal texture for the platform floor
        pygame.draw.rect(world_surface, (100, 100, 105), (to.x - 5, to.top, to.width + 10, 20)) 
        pygame.draw.rect(world_surface, (50, 50, 55), (to.x - 5, to.top, to.width + 10, 20), 2)


        flicker = math.sin(t * 15) * 0.5 + 0.5 
        if random.random() > 0.95: flicker = 0.1  # Occasional "pop" or drop in light
        
        # Determine brightness (Alpha)
        # 0 is invisible, 100 is a soft glow
        light_alpha = int(60 + (40 * flicker))
        
        # Draw the "Glow" (A semi-transparent circle)
        # We create a temporary surface for transparency
        glow_surf = pygame.Surface((200, 200), pygame.SRCALPHA)
        glow_color = (255, 230, 150, light_alpha) # Warm yellowish light
        pygame.draw.circle(glow_surf, glow_color, (100, 100), 20)
        
        # Blit the glow onto the world surface centered at the top of the elevator
        world_surface.blit(glow_surf, (to.centerx - 100, to.top - 90), special_flags=pygame.BLEND_RGBA_ADD)

        # Draw the physical "Lamp" fixture
        pygame.draw.rect(world_surface, (20, 20, 20), (to.centerx - 8, to.top - 10, 16, 8)) # Socket
        pygame.draw.circle(world_surface, (200, 200, 180), (to.centerx, to.top - 2), 4) # Bulb
    for b in boilers:
        b.draw(world_surface)
    for d in dust_particles[:]:

        d[0] += d[2]
        d[1] += d[3]
        d[4] -= 1

        if d[4] <= 0:
            dust_particles.remove(d)
            continue

        alpha = min(120, d[4]*2)
 
        s = pygame.Surface((4,4), pygame.SRCALPHA)
        pygame.draw.circle(s,(255,255,220,alpha),(2,2),2)

        world_surface.blit(s,(d[0],d[1]))    

    for rect in obstacles:
        # Determine if it's a standard platform or a swinging one
        is_swinging = (rect.height == 15)
        
        # --- SWING CALCULATIONS ---
        offset = 0
        if is_swinging:
            swing_speed = 2.0
            swing_amplitude = 15
            offset = math.sin(t * swing_speed + rect.x * 0.01) * swing_amplitude
            
            # Chain Color: Steel Blue/Grey
            chain_color = (60, 60, 70)
            link_height = 10
            
            for anchor_x in [rect.left + 30, rect.right - 30]:
                current_y = rect.top 
    
                pygame.draw.line(world_surface, chain_color, (anchor_x + offset, rect.top), (anchor_x, 0), 2) 

           
                while current_y > 10:
                    lean_x = anchor_x + (offset * (current_y - 10) / (rect.top - 10))
                    link_rect = pygame.Rect(lean_x - 3, current_y - link_height, 6, link_height)
                    pygame.draw.ellipse(world_surface, (40, 40, 45), link_rect, 2)
                    current_y -= (link_height - 2)
        # Create the drawing rectangle
        draw_rect = rect.copy()
        draw_rect.x += offset

        # --- DRAW THE PLATFORM BODY ---
        # If it's swinging, it's a suspended steel plate; if not, it's a bolted floor
        body_color = (80, 80, 85) if not is_swinging else (110, 110, 115)
        pygame.draw.rect(world_surface, body_color, draw_rect)
        
        # Add a "Tread Plate" highlight (top edge)
        pygame.draw.rect(world_surface, (140, 140, 145), (draw_rect.x, draw_rect.y, draw_rect.width, 3))

        # --- HAZARD STRIPES (Industrial Signature) ---
        stripe_w = 12
        # Only put stripes on the edges of the platforms
        for s_x in [draw_rect.left, draw_rect.right - stripe_w]:
            stripe_rect = pygame.Rect(s_x, draw_rect.y, stripe_w, draw_rect.height)
            pygame.draw.rect(world_surface, (230, 180, 0), stripe_rect) # Duller Industrial Yellow
            # Diagonal Black Lines
            for i in range(0, stripe_w, 4):
                pygame.draw.line(world_surface, (20, 20, 25), (s_x + i, draw_rect.y), (s_x + i + 4, draw_rect.bottom), 1)

        # Border/Frame
        pygame.draw.rect(world_surface, (30, 30, 35), draw_rect, 2)

        # --- INDUSTRIAL BRACES (Replacing simple diagonal lines) ---
        if not is_swinging and rect.width < 140:
            if rect.x < (towers[0].x if towers else 0):
                start_p = (rect.right, rect.bottom)
                end_p = (rect.left + 10, rect.bottom + 25)
            else:
                start_p = (rect.left, rect.bottom)
                end_p = (rect.right - 10, rect.bottom + 25)
            
            # Draw a heavy-duty hydraulic/steel brace
            pygame.draw.line(world_surface, (40, 40, 45), start_p, end_p, 8) # Main brace
            pygame.draw.circle(world_surface, (60, 60, 65), start_p, 5)     # Bolt joint
            pygame.draw.circle(world_surface, (60, 60, 65), end_p, 5)       # Bolt joint
   # --- INDUSTRIAL CONCRETE FLOOR ---
    # 1. Base Dark Concrete
    pygame.draw.rect(world_surface, (40, 40, 43), (0, GROUND_Y, WORLD_WIDTH, 600))
    
    # 2. Slab Joints & Bolts
    # Every 400 pixels, we draw a "seam" where the concrete slabs meet
    for x in range(0, WORLD_WIDTH, 400):
        # The joint line
        pygame.draw.line(world_surface, (25, 25, 28), (x, GROUND_Y), (x, WORLD_HEIGHT), 3)
        # Small iron bolts at the corners of the slabs
        pygame.draw.circle(world_surface, (20, 20, 22), (x + 15, GROUND_Y + 15), 3)
        pygame.draw.circle(world_surface, (20, 20, 22), (x - 15, GROUND_Y + 15), 3)

    # 3. The Metal Edge (Curb)
    # This separates the "walkable" floor from the background
    pygame.draw.rect(world_surface, (60, 60, 65), (0, GROUND_Y, WORLD_WIDTH, 10))
    # Add a highlight to the very top edge of the curb
    pygame.draw.line(world_surface, (90, 90, 95), (0, GROUND_Y), (WORLD_WIDTH, GROUND_Y), 2)

    # --- STEAM VENTS ---
    # Randomly trigger a puff of steam from "vent" points
    if random.random() > 0.92: 
        # Pick a few specific X coordinates where vents exist
        vent_x = random.choice([300, 800, 1500, 2200]) 
        steam_particles.append({
            "x": vent_x + random.randint(-10, 10), 
            "y": GROUND_Y + 5, 
            "size": random.randint(5, 12),
            "vel_y": -random.random() * 2 - 0.5,
            "life": 180 # Transparency/Lifespan
        })

    for p in steam_particles[:]:
        p["y"] += p["vel_y"]
        p["life"] -= 3 # Fade out
        if p["life"] <= 0:
            steam_particles.remove(p)
        else:
            # Create a small transparent surface for the steam puff
            s = pygame.Surface((p["size"]*3, p["size"]*3), pygame.SRCALPHA)
            # Draw a soft, fading white/gray circle
            alpha = max(0, p["life"] // 2)
            pygame.draw.circle(s, (220, 220, 230, alpha), (p["size"]*1.5, p["size"]*1.5), p["size"])
            world_surface.blit(s, (p["x"] - p["size"], p["y"]))

    # Metal Grates over the vent locations
    for x in [300, 800, 1500, 2200]:
        grate_rect = pygame.Rect(x - 30, GROUND_Y + 10, 60, 12)
        pygame.draw.rect(world_surface, (20, 20, 22), grate_rect) # Hole
        # Draw the grate bars
        for b in range(x - 25, x + 30, 8):
            pygame.draw.line(world_surface, (50, 50, 55), (b, GROUND_Y + 10), (b, GROUND_Y + 22), 2)        
    # Draw Entities
    man.draw_on_world(world_surface)
    for e in enemies: e.draw_on_world(world_surface)
    for b in bullets + enemy_bullets: b.draw_on_world(world_surface)
    
    for p in blood_particles: p.draw_on_world(world_surface)

    for s in spark_particles[:]:
        s.update()

        if s.life <= 0:
            spark_particles.remove(s)
            continue

        s.draw_on_world(world_surface)

    # 2. Camera & Zoom Calculation
    view_w = SCREEN_WIDTH / ZOOM
    view_h = SCREEN_HEIGHT / ZOOM

# Prevent view from being bigger than world
    view_w = min(view_w, WORLD_WIDTH)
    view_h = min(view_h, WORLD_HEIGHT)

# Convert to integers (subsurface requires ints)
    view_w = int(view_w)
    view_h = int(view_h)

# Center on player
    view_x = int(man.x + man.width//2 - view_w//2)
    view_y = int(man.y + man.height//2 - view_h//2)

# Clamp inside world bounds
    view_x = max(0, min(view_x, WORLD_WIDTH - view_w))
    view_y = max(0, min(view_y,WORLD_HEIGHT- view_h))

# Apply screen shake AFTER clamping
    view_x += shake_x
    view_y += shake_y

# Final safety clamp
    view_x = max(0, min(view_x, WORLD_WIDTH - view_w))
    view_y = max(0, min(view_y, WORLD_HEIGHT - view_h))

    camera_rect = pygame.Rect(view_x, view_y, view_w, view_h)
    view_surf = world_surface.subsurface(camera_rect)
    
    # Stretch/Shrink to fit the 600x600 window
    final_view = pygame.transform.smoothscale(view_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
    win.blit(final_view, (0, 0))
    
    # 4. Draw UI (Directly to 'win' so it stays a fixed size)
    font_ui = pygame.font.SysFont("comicsans", 30, True)
    ammo = man.rifle_ammo if man.weapon == "rifle" else man.pistol_ammo
    ui_text = f"Ammo: {ammo}  Score: {score}  Zoom: {round(ZOOM, 1)}x"
    win.blit(font_ui.render(ui_text, True, (255, 255, 255)), (10, 10))

    if game_over:
        msg = pygame.font.SysFont("comicsans", 60, True).render("GAME OVER", True, (255, 0, 0))
        win.blit(msg, (SCREEN_WIDTH//2 - msg.get_width()//2, 250))

    pygame.display.update()


def generate_platforms():
    global towers
    platforms = []
    towers = []

    TOWER_LAYOUT = [
        (600, 480),
        (1300, 340),
        (2100, 420),
        (2900, 340),
    ]

    t_width = 140

    for i, (x, t_height) in enumerate(TOWER_LAYOUT):

        tower_rect = pygame.Rect(x, GROUND_Y - t_height, t_width, t_height)
        towers.append(tower_rect)

    # Skip generating platforms if this elevator is disabled
        if i in DISABLED_ELEVATORS:
            continue
        platforms.append(pygame.Rect(x, GROUND_Y - t_height, t_width, 20))

        # Steps
        step_y = GROUND_Y - 90
        side = -1
        first_step = True

        while step_y > (GROUND_Y - t_height + 60):

            if first_step:
                step_w = 180
                first_step = False
            else:
                height_ratio = (step_y - (GROUND_Y - t_height)) / t_height
                step_w = int(70 + (90 * height_ratio))

            step_x = x - step_w if side == -1 else x + t_width
            platforms.append(pygame.Rect(step_x, step_y, step_w, 20))

            step_y -= 90
            side *= -1

    # ---- ADD RAILINGS BETWEEN TOWERS ----
    for i in range(len(towers) - 1):

        prev_t = towers[i]
        curr_t = towers[i + 1]

        rail_x = prev_t.right
        rail_w = curr_t.left - prev_t.right

        rail_y = min(prev_t.top, curr_t.top) - 80

        hanging_rail = pygame.Rect(rail_x, rail_y, rail_w, 15)

        platforms.append(hanging_rail)

    return platforms

def resolve_horizontal_collision(rect, vel_x, obstacles):
    for obstacle in obstacles:
        if rect.colliderect(obstacle):
            if vel_x > 0:
                rect.right = obstacle.left
            elif vel_x < 0:
                rect.left = obstacle.right
    return rect

def reset_game():
    global man, enemies, bullets, enemy_bullets, blood_particles, score, game_over, reloading, camera_x, camera_y, shake_timer, current_spawn_goal, spawn_timer, wave_cleared
    global obstacles
    global main_catwalk, catwalk_left, catwalk_right, elevator
    man = player(WORLD_WIDTH - 200,
             main_catwalk.y - 120,
             64*SCALE,
             64*SCALE)
    obstacles = generate_platforms()
    

    main_catwalk = Catwalk(1000)

    catwalk_left = pygame.Rect(0, main_catwalk.y, 1500, 30)
    catwalk_right = pygame.Rect(2000, main_catwalk.y, WORLD_WIDTH-2000, 30)

    obstacles.append(catwalk_left)
    obstacles.append(catwalk_right)

# --- READD ELEVATOR ---
    elevator = Elevator(
        60,
        main_catwalk.y - 20,
        GROUND_Y - 40
    )

    obstacles.append(elevator.rect)
    enemies, bullets, enemy_bullets, blood_particles = [], [], [], []
    score, game_over, reloading = 0, False, False
    camera_x, camera_y, spawn_timer, shake_timer = 0, 0, 0, 0
    current_spawn_goal, wave_cleared = 1, True
    spawn_placed_enemies()

reset_game() 
shoot_loop, clock, run = 0, pygame.time.Clock(), True


enemies = []
spawn_placed_enemies()






while run:
    t = pygame.time.get_ticks() / 1000 #
    clock.tick(27)
    boiler_rects = [b.hitbox for b in boilers]
    all_obstacles = obstacles + boiler_rects
    if shoot_loop > 0: shoot_loop += 1
    if shoot_loop > 4: shoot_loop = 0
   
        
    for event in pygame.event.get():
        if event.type == pygame.QUIT: run = False
        if event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                ZOOM = min(MAX_ZOOM, ZOOM + ZOOM_SPEED)
            elif event.y < 0:
                ZOOM = max(MIN_ZOOM, ZOOM - ZOOM_SPEED)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_EQUALS:  # +
                ZOOM = min(MAX_ZOOM, ZOOM + ZOOM_SPEED)

            if event.key == pygame.K_MINUS:   # -
                ZOOM = max(MIN_ZOOM, ZOOM - ZOOM_SPEED)

       
                    
            if event.key == pygame.K_UP and man.jump_count < 2 and not game_over:
                man.vel_y, man.jump_count, man.on_ground = (-14 if man.jump_count == 0 else -17), man.jump_count + 1, False
            if event.key == pygame.K_r and game_over: reset_game()
            if event.key == pygame.K_q and not game_over and not man.switching and not reloading:
                man.switching, man.switchCount, man.weapon, man.walkcount = True, 0, ("pistol" if man.weapon == "rifle" else "rifle"), 0
    if not game_over:
        keys = pygame.key.get_pressed()
        current_ammo = man.rifle_ammo if man.weapon == "rifle" else man.pistol_ammo
        current_max = RIFLE_MAG if man.weapon == "rifle" else PISTOL_MAG
        if (current_ammo == 0 or keys[pygame.K_r]) and not reloading and not man.switching and current_ammo < current_max:
            reloading, man.reloadCount = True, 0
            try: reloadsound.play()
            except: pass
        if reloading:
            frames = (reloadRight if man.weapon == "rifle" else pistol_reloadR)
            if man.reloadCount >= len(frames) * 4:
                if man.weapon == "rifle": man.rifle_ammo = RIFLE_MAG
                else: man.pistol_ammo = PISTOL_MAG
                reloading = False
        man.on_ground = False
        man.vel_y += GRAVITY
        man.y += man.vel_y
        man.hitbox.y = man.y
        if man.hitbox.bottom >= GROUND_Y:
            man.hitbox.bottom = GROUND_Y
            man.y = man.hitbox.y 
            man.vel_y = 0
            man.jump_count = 0
            man.on_ground = True
        
        for rect in all_obstacles:
         
            temp_rect = rect.copy()
            
            # 2. If it's a hanging railing (height 15), apply the swing offset
            if rect.height == 15:
                # Use the same 't' defined at the top of your while loop
                offset = math.sin(t * 2.0 + rect.x * 0.01) * 15
                temp_rect.x += offset

            # 3. Check collision against the temp_rect
            if man.hitbox.colliderect(temp_rect):
                # Falling onto platform
                if man.vel_y > 0:
                    man.hitbox.bottom = temp_rect.top
                    man.y = man.hitbox.y 
                    man.vel_y, man.jump_count, man.on_ground = 0, 0, True
                    
                    # --- NEW: MOVE PLAYER WITH RAILING ---
                    if rect.height == 15:
                        # This moves the player's X based on the speed of the swing
                        # derivative of sin(t*2) is 2*cos(t*2)
                        swing_vel = math.cos(t * 2.0 + rect.x * 0.01) * (15 * 2.0 / 27)
                        man.x += swing_vel
                
                # Hitting head on platform
                elif man.vel_y < 0:
                    man.hitbox.top = temp_rect.bottom
                    man.y, man.vel_y = man.hitbox.y, 0  
        if man.y < 55:  # adjust ceiling if needed
            man.y = 55
            man.vel_y = 0
            man.hitbox.y = man.y            

        if keys[pygame.K_SPACE] and shoot_loop == 0 and not reloading and not man.switching and current_ammo > 0:
            face = -1 if man.left else 1
            bullets.append(projectile(man.x - 5 if man.left else man.x + man.width - 5, man.y + 25, face, man.weapon))
            if man.weapon == "rifle": man.rifle_ammo -= 1
            else: man.pistol_ammo -= 1
            man.muzzle_flash, shoot_loop = 4, 1
            try: bulletsound.play()
            except: pass
        
        man.vel_x = 0
        if keys[pygame.K_LEFT]:
            man.vel_x = -man.vel
            man.left, man.right, man.stand = True, False, False
        elif keys[pygame.K_RIGHT]:
            man.vel_x = man.vel
            man.left, man.right, man.stand = False, True, False
        else:
            man.stand = True

        man.x += man.vel_x
        man.hitbox.x = man.x 
        for rect in all_obstacles:

            temp_rect = rect.copy()

            if rect.height == 15:  # swinging rail
                offset = math.sin(t * 2.0 + rect.x * 0.01) * 15
                temp_rect.x += offset

            if man.hitbox.colliderect(temp_rect):

                if man.vel_x > 0:
                    man.hitbox.right = temp_rect.left
                elif man.vel_x < 0:
                    man.hitbox.left = temp_rect.right

           
                man.x = man.hitbox.x 
        if man.x < 0:
            man.x = 0
        elif man.x > WORLD_WIDTH - man.width:
            man.x = WORLD_WIDTH - man.width

        man.hitbox.x = man.x      

    for e in enemies[:]:
        e.move(man, enemies,  all_obstacles)
        enemy.resolve_enemy_collisions(enemies)
        
        if not e.visible: 
            enemies.remove(e)
            continue
        if isinstance(e, SniperEnemy):
            continue



        e.check_player_collision(man)  # <--- Add this here to make them solid!
        # Check if player is falling and hits the enemy's top area
        if not man.dead and man.vel_y > 0: # Only stomp if falling
            # Create a small rect at the player's feet
            feet_rect = pygame.Rect(man.x + 20, man.hitbox.bottom - 10, man.width - 40, 15)
            # Create a small rect at the enemy's head
            head_rect = pygame.Rect(e.x, e.y, e.width, 20)
            
            if feet_rect.colliderect(head_rect):
                e.hit(25, 0, 5, man) # Deal 50 damage (or whatever you prefer)
                man.stomp_jump()      # Make player bounce
                try: hitsound.play()
                except: pass
        
        # This part handles their shooting
        distance_to_player = abs(man.x - e.x)

        if e.attack_cooldown == 0 and not game_over:
            if distance_to_player < e.attack_range and e.has_line_of_sight(man):
                face = 1 if (man.x > e.x) else -1
                enemy_bullets.append(projectile(e.x + (e.width if face == 1 else 0), e.y + 45, face, "enemy", True))
                e.attack_cooldown, e.state = random.randint(30, 60), "attacking"
            elif e.state == "attacking": e.state = "idle"

    for b in bullets[:]:
        b.x += b.vel
        b.rect.topleft = (b.x, b.y)

        hit_wall = False
        for rect in all_obstacles:
            if b.rect.colliderect(rect):
                hit_boiler = False
                for bo in boilers:
                    if rect == bo.hitbox:
                        spawn_boiler_steam(b.x, b.y)
                        hit_boiler = True
                        break

                if not hit_boiler:
                    spawn_sparks(b.x, b.y)
                    print("spark spawn", b.x, b.y)

                hit_wall = True
                break

        if hit_wall:
            bullets.remove(b)
            continue

    # --- Distance check ---
        distance_travelled = abs(b.x - b.start_x)

        if distance_travelled > b.max_distance:
            bullets.remove(b)
            continue


    # --- Fade when near max distance ---
        fade_start = b.max_distance * 0.7

        if distance_travelled > fade_start:
            fade_ratio = (distance_travelled - fade_start) / (b.max_distance - fade_start)
            b.alpha = max(0, 255 - int(255 * fade_ratio))
            b.image.set_alpha(b.alpha)

        hit_enemy = False
        for e in enemies:
            if e.visible and b.rect.colliderect(e.hitbox):
                enemy_center_x, enemy_center_y = e.x + e.width // 2, e.y + e.height // 2
                distance = ((b.x - enemy_center_x)**2 + (b.y - enemy_center_y)**2) ** 0.5
                if b.weapon_type == "rifle": damage, knockback = 20, 8
                else:
                    if distance < 90: damage, knockback = 45, 18
                    elif distance < 180: damage, knockback = 25, 12
                    else: damage, knockback = 12, 6
                e.hit(damage, (1 if b.face == 1 else -1), knockback, man)
                bullets.remove(b); hit_enemy = True
                try: hitsound.play()
                except: pass
                for _ in range(10): blood_particles.append(BloodParticle(b.x, b.y, b.face))
                break
        if not hit_enemy and (b.x < 0 or b.x > WORLD_WIDTH): bullets.remove(b)

        

    for b in enemy_bullets[:]:
        # 1. Move the bullet first
        if hasattr(b, "vel_x") and b.vel_x != 0:
            b.x += b.vel_x 
            b.y += b.vel_y 
        elif hasattr(b, "vel"):
            b.x += b.vel 
        hit_wall = False
        for rect in all_obstacles:
            if b.rect.colliderect(rect):
                hit_wall = True
                break

        if hit_wall:
            enemy_bullets.remove(b)
            continue
        # 2. Update the rect position to match the new world coordinates
        # Sniper bullets use a 12x12 rect centered on x,y
        b.rect.x = b.x - 6 
        b.rect.y = b.y - 6 
        
        if b.rect.collidelist(obstacles) != -1:
            enemy_bullets.remove(b)
            continue

        # 3. Check collision ONLY after moving away from the shooter
        if b.rect.colliderect(man.hitbox): 
            if b.weapon_type == "sniper":
                for i in range(3): man.hit() 
                shake_timer = 8 
            else:
                man.hit() 
            
            if b in enemy_bullets: # Safety check to prevent double-removal error
                enemy_bullets.remove(b)

        # 4. Remove if out of world bounds
        elif b.x < 0 or b.x > WORLD_WIDTH or b.y < -500 or b.y > WORLD_HEIGHT: 
            if b in enemy_bullets:
                enemy_bullets.remove(b) 

    for p in blood_particles[:]:
        p.update()
        if p.life <= 0: blood_particles.remove(p)
    elevator.update()  
    if abs(man.hitbox.bottom - elevator.rect.top) <= 2 and \
       man.hitbox.right > elevator.rect.left and \
       man.hitbox.left < elevator.rect.right:
            man.y += elevator.speed * elevator.direction  

    target_cx, target_cy = max(0, min(man.x - 220, WORLD_WIDTH - 500)), max(0, min(man.y - 280, WORLD_HEIGHT - 600))
    camera_x += (target_cx - camera_x) * 0.06 
    camera_y += (target_cy - camera_y) * 0.06
    sx, sy = (random.randint(-5, 5), random.randint(-5, 5)) if shake_timer > 0 else (0, 0)
    if shake_timer > 0: shake_timer -= 1
    view_x = man.x - SCREEN_WIDTH // 2

    if  view_x < 0:
        view_x = 0
    if  view_x > WORLD_WIDTH - SCREEN_WIDTH:
        view_x = WORLD_WIDTH - SCREEN_WIDTH

    elevator.update()    
    redrawgamewindow(sx, sy ,t, view_x)

pygame.quit()