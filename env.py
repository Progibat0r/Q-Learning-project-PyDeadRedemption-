import numpy as np
import random

GRID_SIZE = 8

EMPTY  = 0
COWBOY = 2
GOLD   = 3
SALOON = 4
BANDIT = 5
TRAP   = 6



class DungeonEnv:
    def __init__(self):
        self.grid_size = GRID_SIZE
        self.reset()

    def reset(self):
        self.grid = np.zeros((self.grid_size, self.grid_size), dtype=int)

        self.cowboy_pos = (1, 1)
        self.saloon_pos = (6, 6)

        occupied = {self.cowboy_pos, self.saloon_pos}

        self.gold_pos = self._random_pos(occupied)
        occupied.add(self.gold_pos)

        self.bandit_pos = self._random_pos(occupied)
        occupied.add(self.bandit_pos)

        self.traps = []
        for _ in range(3):
            pos = self._random_pos(occupied)
            self.traps.append(pos)
            occupied.add(pos)

        # патруль бандита
        self.bandit_patrol = self._make_patrol(self.bandit_pos)
        self.bandit_patrol_i = 0

        self.has_gold = False
        self.done = False
        self.visited = {}

        self._place_objects()
        return self._get_state()

    def _random_pos(self, occupied):
        while True:
            pos = (random.randint(0, self.grid_size - 1),
                   random.randint(0, self.grid_size - 1))
            if pos not in occupied:
                return pos

    def _make_patrol(self, start):
        y, x = start
        return [
            (y, x),
            (max(0, y-2), x),
            (y, max(0, x-2)),
            (min(self.grid_size-1, y+2), x),
            (y, min(self.grid_size-1, x+2)),
        ]

    def _move_bandit(self):
        by, bx = self.bandit_pos
        ty, tx = (self.cowboy_pos if self.has_gold else self.gold_pos)

        r = random.random()

        if r < 0.6:
            dy = ty - by
            dx = tx - bx
            moves = []
            if dy != 0: moves.append((1 if dy > 0 else -1, 0))
            if dx != 0: moves.append((0, 1 if dx > 0 else -1))
            random.shuffle(moves)
            for mdy, mdx in moves:
                ny, nx = by + mdy, bx + mdx
                if (0 <= ny < self.grid_size and
                        0 <= nx < self.grid_size and
                        (ny, nx) not in self.traps and
                        (ny, nx) != self.saloon_pos and
                        (ny, nx) != self.gold_pos):
                    self.bandit_pos = (ny, nx)
                    break
        else:
            moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            random.shuffle(moves)
            for mdy, mdx in moves:
                ny, nx = by + mdy, bx + mdx
                if (0 <= ny < self.grid_size and
                        0 <= nx < self.grid_size and
                        (ny, nx) not in self.traps and
                        (ny, nx) != self.saloon_pos and
                        (ny, nx) != self.gold_pos):
                    self.bandit_pos = (ny, nx)
                    break
    def _place_objects(self):
        self.grid.fill(EMPTY)
        self.grid[self.cowboy_pos] = COWBOY
        if not self.has_gold:
            self.grid[self.gold_pos] = GOLD
        self.grid[self.saloon_pos] = SALOON
        self.grid[self.bandit_pos] = BANDIT
        for t in self.traps:
            self.grid[t] = TRAP

    def _get_state(self):
        cy, cx = self.cowboy_pos
        by, bx = self.bandit_pos
        ty, tx = (self.saloon_pos if self.has_gold else self.gold_pos)

        # опасность в 1 клетке
        danger_up = int((cy - 1, cx) in self.traps or (cy - 1, cx) == self.bandit_pos)
        danger_down = int((cy + 1, cx) in self.traps or (cy + 1, cx) == self.bandit_pos)
        danger_left = int((cy, cx - 1) in self.traps or (cy, cx - 1) == self.bandit_pos)
        danger_right = int((cy, cx + 1) in self.traps or (cy, cx + 1) == self.bandit_pos)

        # опасность в 2 клетках
        danger2_up = int((cy - 2, cx) in self.traps)
        danger2_down = int((cy + 2, cx) in self.traps)
        danger2_left = int((cy, cx - 2) in self.traps)
        danger2_right = int((cy, cx + 2) in self.traps)

        return (
            int(cy > ty), int(cy < ty),
            int(cx > tx), int(cx < tx),
            danger_up, danger_down, danger_left, danger_right,
            danger2_up, danger2_down, danger2_left, danger2_right,
            int(self.has_gold)
        )

    def step(self, action):
        moves = {0: (-1, 0), 1: (1, 0), 2: (0, -1), 3: (0, 1)}
        dy, dx = moves[action]

        cy, cx = self.cowboy_pos
        ny, nx = cy + dy, cx + dx

        if 0 <= ny < self.grid_size and 0 <= nx < self.grid_size:
            self.cowboy_pos = (ny, nx)

        self._move_bandit()

        pos = self.cowboy_pos
        by, bx = self.bandit_pos

        reward = -1

        # ЗОНА ОПАСНОСТИ БАНДИТА
        if abs(by - pos[0]) + abs(bx - pos[1]) <= 2:
            reward -= 3

        # ловушки
        if pos in self.traps:
            self.done = True
            return self._get_state(), -60, True

        # бандит
        if pos == self.bandit_pos:
            self.done = True
            return self._get_state(), -80, True

        # золото
        if pos == self.gold_pos and not self.has_gold:
            self.has_gold = True
            self.visited = {}
            reward = 50

        # выход
        if pos == self.saloon_pos and self.has_gold:
            self.done = True
            return self._get_state(), 120, True

        # anti-stuck
        self.visited[pos] = self.visited.get(pos, 0) + 1
        if self.visited[pos] > 2:
            reward -= 5
            safe_moves = []
            for mdy, mdx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = pos[0] + mdy, pos[1] + mdx
                new_pos = (ny, nx)
                if (0 <= ny < self.grid_size and
                        0 <= nx < self.grid_size and
                        new_pos not in self.traps and
                        new_pos != self.bandit_pos):
                    safe_moves.append(new_pos)
            if safe_moves:
                self.cowboy_pos = random.choice(safe_moves)

        self._place_objects()
        return self._get_state(), reward, False

    def render(self):
        symbols = {
            EMPTY: ".",
            COWBOY: "🤠",
            GOLD: "💰",
            SALOON: "🚪",
            BANDIT: "🔫",
            TRAP: "💀",
        }

        print()
        for row in self.grid:
            print(" ".join(symbols[c] for c in row))
        print()