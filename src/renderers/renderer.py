"""Модуль графического рендеринга игры «Астероиды» на базе Pygame.

Отрисовывает неподвижный звездный фон, полупрозрачный динамический слой, 
заставку, корабль с двигателями, астероиды, ракеты, взрывы и счетчики.
"""

import math
from typing import List, Tuple
import pygame
from src import config
from src.models.game_model import GameModel, Asteroid, Explosion


class Renderer:
    """Отвечает за визуальное отображение всех игровых объектов на экране Pygame."""

    def __init__(self, screen: pygame.Surface, model: GameModel):
        """Инициализирует рендерер, шрифты и фоновые поверхности.

        Args:
            screen: Главная графическая поверхность окна Pygame.
            model: Экземпляр игровой модели.
        """
        self.screen = screen
        self.model = model

        # Инициализация шрифтов для HUD и заставки
        self.font_hud = pygame.font.SysFont("arial", 24, bold=True)
        self.font_title = pygame.font.SysFont("arial", 38, bold=True)
        self.font_subtitle = pygame.font.SysFont("arial", 20, bold=True)
        self.font_hint = pygame.font.SysFont("arial", 14)

        # Создаем отдельную полупрозрачную поверхность (SRCALPHA) для движущегося фона
        self.debris_surface = pygame.Surface(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA
        )
        for dx, dy, radius in self.model.moving_debris:
            # Цвет с альфа-каналом (RGBA: последний параметр 110 отвечает за полупрозрачность)
            pygame.draw.circle(
                self.debris_surface, (120, 144, 156, 110), (int(dx), int(dy)), int(radius)
            )
            pygame.draw.circle(
                self.debris_surface, (176, 190, 197, 140), (int(dx), int(dy)), int(radius), 1
            )

    def _draw_backgrounds(self) -> None:
        """Рисует неподвижный фон и бесшовный полупрозрачный слой, движущийся влево."""
        self.screen.fill((8, 10, 18))

        # Неподвижный фон (звезды)
        for sx, sy, size in self.model.static_stars:
            pygame.draw.circle(self.screen, (144, 164, 174), (int(sx), int(sy)), size)

        # Динамический полупрозрачный фон (отрисовываем две копии для бесшовной прокрутки влево)
        offset_x = int(self.model.bg_offset_x)
        self.screen.blit(self.debris_surface, (offset_x, 0))
        self.screen.blit(self.debris_surface, (offset_x - config.SCREEN_WIDTH, 0))


    def _draw_ship(self) -> None:
        """Отрисовывает полигон корабля и пламя двигателя при ускорении."""
        ship = self.model.ship
        cos_a = math.cos(ship.angle)
        sin_a = math.sin(ship.angle)
        r = ship.radius

        # Огненный шлейф при включенных двигателях
        if ship.thrusting:
            flame_points: List[Tuple[float, float]] = [
                (ship.x - cos_a * (r * 1.65), ship.y - sin_a * (r * 1.65)),
                (ship.x - cos_a * (r * 0.7) - sin_a * (r * 0.4), ship.y - sin_a * (r * 0.7) + cos_a * (r * 0.4)),
                (ship.x - cos_a * (r * 0.7) + sin_a * (r * 0.4), ship.y - sin_a * (r * 0.7) - cos_a * (r * 0.4)),
            ]
            pygame.draw.polygon(self.screen, (255, 109, 0), flame_points)
            pygame.draw.polygon(self.screen, (255, 214, 0), flame_points, 1)

        # Корпус корабля (4 вершины)
        ship_points: List[Tuple[float, float]] = [
            (ship.x + cos_a * r, ship.y + sin_a * r),
            (ship.x - cos_a * (r * 0.8) - sin_a * (r * 0.75), ship.y - sin_a * (r * 0.8) + cos_a * (r * 0.75)),
            (ship.x - cos_a * (r * 0.45), ship.y - sin_a * (r * 0.45)),
            (ship.x - cos_a * (r * 0.8) + sin_a * (r * 0.75), ship.y - sin_a * (r * 0.8) - cos_a * (r * 0.75)),
        ]
        pygame.draw.polygon(self.screen, (236, 239, 241), ship_points)
        pygame.draw.polygon(self.screen, (0, 229, 255), ship_points, 2)

    def _draw_asteroid(self, ast: Asteroid) -> None:
        """Отрисовывает вращающийся многоугольник астероида."""
        points: List[Tuple[float, float]] = []
        num_vertices = len(ast.offsets)
        for i, mult in enumerate(ast.offsets):
            theta = ast.angle + (2 * math.pi * i / num_vertices)
            r = ast.radius * mult
            points.append((ast.x + math.cos(theta) * r, ast.y + math.sin(theta) * r))

        pygame.draw.polygon(self.screen, (84, 110, 122), points)
        pygame.draw.polygon(self.screen, (176, 190, 197), points, 2)

    def _draw_explosion(self, exp: Explosion) -> None:
        """Отрисовывает расширяющуюся покадровую анимацию взрыва."""
        progress = exp.age / config.EXPLOSION_DURATION
        outer_r = max(1, int(exp.max_radius * progress))
        inner_r = max(1, int(outer_r * 0.55))
        center = (int(exp.x), int(exp.y))

        pygame.draw.circle(self.screen, (255, 61, 0), center, outer_r)
        pygame.draw.circle(self.screen, (255, 145, 0), center, outer_r, 2)
        pygame.draw.circle(self.screen, (255, 234, 0), center, inner_r)

    def _draw_splash_screen(self) -> None:
        """Отрисовывает прямоугольник стартовой заставки строго по центру экрана."""
        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2
        rect = pygame.Rect(
            cx - config.SPLASH_WIDTH // 2,
            cy - config.SPLASH_HEIGHT // 2,
            config.SPLASH_WIDTH,
            config.SPLASH_HEIGHT,
        )

        # Полупрозрачная подложка заставки
        splash_bg = pygame.Surface((config.SPLASH_WIDTH, config.SPLASH_HEIGHT), pygame.SRCALPHA)
        splash_bg.fill((26, 35, 126, 220))
        self.screen.blit(splash_bg, rect.topleft)
        pygame.draw.rect(self.screen, (83, 109, 254), rect, 3)

        title_surf = self.font_title.render("RICE ROCKS", True, (255, 255, 255))
        sub_surf = self.font_subtitle.render("CLICK TO START", True, (0, 230, 118))
        hint_surf = self.font_hint.render("Управление: Стрелки + Пробел", True, (176, 190, 197))

        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, cy - 35)))
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 20)))
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(cx, cy + 65)))

    def render(self) -> None:
        """Выполняет полную перерисовку текущего кадра и обновляет дисплей."""
        self._draw_backgrounds()

        for exp in self.model.explosions:
            self._draw_explosion(exp)

        if self.model.in_play:
            self._draw_ship()
            for ast in self.model.asteroids:
                self._draw_asteroid(ast)
            for missile in self.model.missiles:
                center = (int(missile.x), int(missile.y))
                pygame.draw.circle(self.screen, (255, 23, 68), center, int(missile.radius))
                pygame.draw.circle(self.screen, (255, 138, 128), center, int(missile.radius), 1)
        else:
            self._draw_splash_screen()

        # Счетчики жизней и очков
        lives_surf = self.font_hud.render(f"Lives: {self.model.lives}", True, (0, 230, 118))
        score_surf = self.font_hud.render(f"Score: {self.model.score}", True, (0, 230, 118))

        self.screen.blit(lives_surf, (40, 25))
        self.screen.blit(score_surf, score_surf.get_rect(topright=(config.SCREEN_WIDTH - 40, 25)))

        pygame.display.flip()
