# assets/player_assets.py
class PlayerAssets:
    def __init__(self, loader):
        self.walkright = [loader(f'R{i}.png') for i in range(1, 10)]
        self.walkleft  = [loader(f'L{i}.png') for i in range(1, 10)]
        self.standRight = loader('standR.png')
        self.standLeft  = loader('standL.png')

        self.pistole_walkR = [loader(f'pistoleR{i}.png') for i in range(1, 12)]
        self.pistole_walkL = [loader(f'pistoleL{i}.png') for i in range(1, 12)]
        self.pistole_standR = loader('pistolestandR.png')
        self.pistole_standL = loader('pistolestandL.png')

        self.to_pistoleR = [loader(f'topistoleR{i}.png') for i in range(1, 7)]
        self.to_pistoleL = [loader(f'topistoleL{i}.png') for i in range(1, 7)]
        self.to_rifleR = [loader(f'torifleR{i}.png') for i in range(1, 7)]
        self.to_rifleL = [loader(f'torifleL{i}.png') for i in range(1, 7)]

        self.deathRight = [loader(f'dieR{i}.png') for i in range(1, 4)]
        self.deathLeft = [loader(f'dieL{i}.png') for i in range(1, 4)]