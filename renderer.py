import pygame

TILE = 80
WHITE  = (245, 235, 200)
BROWN  = (101, 67, 33)
DARK   = (40, 25, 10)
YELLOW = (255, 200, 50)

SYMBOLS = {
    0: ' ', 2: '🤠', 3: '💰',
    4: '🚪', 5: '🔫', 6: '💀',
}

def grid_to_px(pos):
    y, x = pos
    return (x * TILE + 5, y * TILE + 5)


class Renderer:
    def __init__(self, grid_size):
        pygame.init()
        self.grid_size = grid_size
        self.screen = pygame.display.set_mode((grid_size * TILE, grid_size * TILE + 60))
        pygame.display.set_caption("PyDeadRedemption")
        self.font      = pygame.font.SysFont('Segoe UI Emoji', 48)
        self.info_font = pygame.font.SysFont('Arial', 20)
        self.big_font  = pygame.font.SysFont('Arial', 48, bold=True)
        self.clock     = pygame.time.Clock()
        self.fps       = 3

        self.bg_tiles = [
            pygame.transform.scale(pygame.image.load(f'assets/PNG000{i}.PNG').convert(), (TILE, TILE))
            for i in range(4)
        ]

        deco_imgs = [
            pygame.transform.scale(pygame.image.load(f'assets/PNG000{i}.PNG').convert_alpha(), (TILE, TILE))
            for i in range(4, 10)
        ]

        import random as _r
        self.deco_map = {}
        for y in range(grid_size):
            for x in range(grid_size):
                if _r.random() < 0.15:
                    self.deco_map[(y, x)] = _r.choice(deco_imgs)

        def load(name):
            img = pygame.image.load(f'assets/{name}').convert_alpha()
            return pygame.transform.scale(img, (TILE - 10, TILE - 10))

        self.sprites = {
            2: load('western_icon_hat_01.png'),
            3: load('western_icon_moneybag_01.png'),
            4: load('wester_icon_boots_01.png'),
            5: load('wester_icon_revolver_01.png'),
            6: load('beartrap.png'),
        }

        self.cowboy_px = (0, 0)
        self.bandit_px = (0, 0)

    def init_positions(self, env):
        self.cowboy_px = grid_to_px(env.cowboy_pos)
        self.bandit_px = grid_to_px(env.bandit_pos)

    def _lerp_px(self, current, target, speed):
        cx, cy = current
        tx, ty = target
        dx = tx - cx
        dy = ty - cy
        dist = (dx**2 + dy**2) ** 0.5
        if dist < speed:
            return target
        return (cx + dx / dist * speed, cy + dy / dist * speed)

    def animate_step(self, env, episode, reward):
        cowboy_target = grid_to_px(env.cowboy_pos)
        bandit_target = grid_to_px(env.bandit_pos)

        for _ in range(8):
            self.cowboy_px = self._lerp_px(self.cowboy_px, cowboy_target, TILE // 8)
            self.bandit_px = self._lerp_px(self.bandit_px, bandit_target, TILE // 8)
            self._draw_frame(env, episode, reward)
            self.clock.tick(60)

    def _draw_frame(self, env, episode, reward):
        self.screen.fill(DARK)

        for y in range(self.grid_size):
            for x in range(self.grid_size):
                tile = self.bg_tiles[(x * 3 + y * 7) % 4]
                self.screen.blit(tile, (x * TILE, y * TILE))
                cell = env.grid[y][x]
                if cell == 0 and (y, x) in self.deco_map:
                    self.screen.blit(self.deco_map[(y, x)], (x * TILE, y * TILE))

        for y in range(self.grid_size):
            for x in range(self.grid_size):
                cell = env.grid[y][x]
                if cell in (3, 4, 6):
                    self.screen.blit(self.sprites[cell], (x * TILE + 5, y * TILE + 5))

        self.screen.blit(self.sprites[5], (int(self.bandit_px[0]), int(self.bandit_px[1])))
        self.screen.blit(self.sprites[2], (int(self.cowboy_px[0]), int(self.cowboy_px[1])))

        info = f"Эпизод: {episode}   Награда: {reward:.1f}   [SPACE] скорость  [S] пропустить"
        text = self.info_font.render(info, True, WHITE)
        self.screen.blit(text, (10, self.grid_size * TILE + 15))

        pygame.display.flip()

    def show_death(self, cause):
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        messages = {
            'trap':   "Попал в капкан!",
            'bandit': "Подстрелен бандитом!",
            'stuck':  "Заблудился...",
            'win':    "Добрался до салуна!",
        }
        msg = messages.get(cause, "Игра окончена")
        text = self.big_font.render(msg, True, WHITE)
        rect = text.get_rect(center=(self.screen.get_width()//2,
                                      self.screen.get_height()//2))
        self.screen.blit(text, rect)

        sub = self.info_font.render("ПРОБЕЛ — следующий эпизод", True, WHITE)
        sub_rect = sub.get_rect(center=(self.screen.get_width()//2,
                                         self.screen.get_height()//2 + 60))
        self.screen.blit(sub, sub_rect)
        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting = False

    def handle_events(self):
        skip = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.fps = 120 if self.fps == 3 else 3
                if event.key == pygame.K_s:
                    skip = True
        return 'skip' if skip else 'ok'

    def close(self):
        pygame.quit()