"""Модуль управления окном, событиями ввода и главным циклом игры на Pygame.

Обрабатывает цикл событий pygame.event, нажатия клавиш, клики мыши
и контролирует частоту кадров через pygame.time.Clock.
"""

import sys
import pygame
from src import config
from src.models.game_model import GameModel
from src.renderers.renderer import Renderer


class App:
    """Главный класс приложения, координирующий цикл Pygame, ввод и рендеринг."""

    def __init__(self):
        """Инициализирует модули Pygame, окно, модель и рендерер."""
        pygame.init()
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Лабораторная работа: Астероиды (RiceRocks)")
        self.clock = pygame.time.Clock()
        self.running = True

        self.model = GameModel()
        self.renderer = Renderer(self.screen, self.model)

    def _handle_mouse_click(self, pos: tuple[int, int]) -> None:
        """Запускает игру только при щелчке строго внутри прямоугольника заставки.

        Args:
            pos: Координаты (x, y) клика мыши.
        """
        if self.model.in_play:
            return

        mx, my = pos
        cx = config.SCREEN_WIDTH / 2
        cy = config.SCREEN_HEIGHT / 2
        hw = config.SPLASH_WIDTH / 2
        hh = config.SPLASH_HEIGHT / 2

        if (cx - hw <= mx <= cx + hw) and (cy - hh <= my <= cy + hh):
            self.model.start_game()

    def _handle_events(self) -> None:
        """Обрабатывает очередь системных и пользовательских событий Pygame."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_mouse_click(event.pos)

            elif event.type == pygame.KEYDOWN and self.model.in_play:
                if event.key == pygame.K_LEFT:
                    self.model.ship.turn_dir = -1
                elif event.key == pygame.K_RIGHT:
                    self.model.ship.turn_dir = 1
                elif event.key == pygame.K_UP:
                    self.model.ship.thrusting = True
                elif event.key == pygame.K_SPACE:
                    self.model.fire_missile()

            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self.model.ship.turn_dir = 0
                elif event.key == pygame.K_UP:
                    self.model.ship.thrusting = False

    def run(self) -> None:
        """Запускает главный игровой цикл с фиксированной частотой кадров."""
        while self.running:
            self._handle_events()
            self.model.update()
            self.renderer.render()
            self.clock.tick(config.FPS)

        pygame.quit()
        sys.exit()
