# system/asset_loader.py
import os
import pygame


class GameAssets:
    def __init__(self, base_dir="assets"):
        self.images_dir = os.path.join(base_dir, "images")
        self.audio_dir = os.path.join(base_dir, "audio")

        # Player sprites (with fallback to standing sprite if animation frames are absent)
        self.standRight = self._load_image("standR.png", (64, 64))
        self.standLeft = self._load_image("standL.png", (64, 64))
        self.walkright = self._load_sequence("R", 1, 9, fallback=self.standRight)
        self.walkleft = self._load_sequence("L", 1, 9, fallback=self.standLeft)

        self.pistole_standR = self._load_image("pistolestandR.png", (64, 64), fallback=self.standRight)
        self.pistole_standL = self._load_image("pistolestandL.png", (64, 64), fallback=self.standLeft)
        self.pistole_walkR = self._load_sequence("pistoleR", 1, 11, fallback=self.pistole_standR)
        self.pistole_walkL = self._load_sequence("pistoleL", 1, 11, fallback=self.pistole_standL)

        self.to_pistoleR = self._load_sequence("topistoleR", 1, 6, fallback=self.pistole_standR)
        self.to_pistoleL = self._load_sequence("topistoleL", 1, 6, fallback=self.pistole_standL)
        self.to_rifleR = self._load_sequence("torifleR", 1, 6, fallback=self.standRight)
        self.to_rifleL = self._load_sequence("torifleL", 1, 6, fallback=self.standLeft)

        self.deathRight = self._load_sequence("dieR", 1, 3, fallback=self.standRight)
        self.deathLeft = self._load_sequence("dieL", 1, 3, fallback=self.standLeft)

        # Reload animations (pistol reload ships as the preloadR/L frames)
        self.pistol_reloadR = self._load_sequence("preloadR", 1, 8, fallback=self.pistole_standR)
        self.pistol_reloadL = self._load_sequence("preloadL", 1, 8, fallback=self.pistole_standL)
        self.reload_right = self._load_sequence("reloadR", 1, 8, fallback=self.standRight)
        self.reload_left = self._load_sequence("reloadL", 1, 8, fallback=self.standLeft)

        # Projectiles
        self.bulletLeft = self._load_image("bulletL.png", (16, 8))
        self.bulletRight = self._load_image("bulletR.png", (16, 8))

        # Enemies
        self.enemy_idle = self._load_image("standRE.png", (64, 64))
        self.enemy_idle_left = self._load_image("standLE.png", (64, 64), fallback=self.enemy_idle)
        self.enemy_walk_right = self._load_sequence("R", 1, 8, suffix="E", fallback=self.enemy_idle)
        self.enemy_walk_left = self._load_sequence("L", 1, 8, suffix="E", fallback=self.enemy_idle)

        # The "standS*" sprites are frames of the Pt* (sniper) family - they are
        # byte-identical to PtL12/PtR12 - while "sEstand*" matches the sE*
        # (shotgun) family, so the sniper/shotgun idles are mapped accordingly.
        self.sniper_left = self._load_image("standSL.png", (64, 64))
        self.sniper_right = self._load_image("standSR.png", (64, 64))
        self.shotgun_left = self._load_image("sEstandL.png", (64, 64))
        self.shotgun_right = self._load_image("sEstandR.png", (64, 64))

        # Extra enemy animation sets shipped in the asset pack
        self.shotgun_walk_left = self._load_sequence("sEL", 1, 11, fallback=self.shotgun_left)
        self.shotgun_walk_right = self._load_sequence("sER", 1, 11, fallback=self.shotgun_right)
        self.sniper_walk_left = self._load_sequence("PtL", 1, 12, fallback=self.sniper_left)
        self.sniper_walk_right = self._load_sequence("PtR", 1, 12, fallback=self.sniper_right)
        self.sniper_aim_down_left = self._load_image("aimDownL.png", (64, 64), fallback=self.sniper_left)
        self.sniper_aim_down_right = self._load_image("aimDownR.png", (64, 64), fallback=self.sniper_right)

        # Background
        self.bg = self._load_image("bg.jpg", (1000, 600))
        self.bg_upper = self._load_image("bg_upper.jpg", (1000, 600), fallback=self.bg)

        # Audio
        self.gunshot_sound = self._load_sound("gunshot.wav")
        self.hit_sound = self._load_sound("gun-hitting.wav")
        self.reload_sound = self._load_sound("reloads.wav")
        self.death_scream = self._load_sound("dscream.wav")
        self.bg_music_path = os.path.join(self.audio_dir, "bg-music.mp3")
        self.bg_music_alt_path = os.path.join(self.audio_dir, "bg1-music1.mp3")
        self.bg_music_long_path = os.path.join(self.audio_dir, "backgr-music.mp3")

    def _load_image(self, filename, size=(64, 64), fallback=None):
        path = os.path.join(self.images_dir, filename)
        if os.path.exists(path):
            return pygame.image.load(path).convert_alpha()
        if fallback is not None:
            return fallback
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((200, 50, 50, 255))
        return surf

    def _load_sequence(self, prefix, start, end, fallback, suffix=""):
        return [
            self._load_image(f"{prefix}{i}{suffix}.png", fallback=fallback)
            for i in range(start, end + 1)
        ]

    def _load_sound(self, filename):
        path = os.path.join(self.audio_dir, filename)
        if os.path.exists(path):
            try:
                return pygame.mixer.Sound(path)
            except pygame.error:
                return None
        return None
