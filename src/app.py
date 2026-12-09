"""Модуль управления окном, событиями ввода и главным циклом игры «Астероиды».

Связывает нажатия клавиш и клики мыши по заставке с игровой моделью и рендерером.
"""

import tkinter as tk
from typing import Any
from src import config
from src.models.game_model import GameModel
from src.renderers.renderer import Renderer


class App:
    """Главный класс приложения, координирующий UI, ввод и таймер кадров."""

    def __init__(self):
        """Инициализирует графическое окно, холст и привязки событий."""
        self.root = tk.Tk()
        self.root.title("Лабораторная работа: Астероиды (RiceRocks)")
        self.root.geometry(f"{config.SCREEN_WIDTH}x{config.SCREEN_HEIGHT}")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            self.root,
            width=config.SCREEN_WIDTH,
            height=config.SCREEN_HEIGHT,
            bg="#080A12",
        )
        self.canvas.pack()

        self.model = GameModel()
        self.renderer = Renderer(self.canvas, self.model)

        # Обработка клика мыши для запуска игры по заставке
        self.canvas.bind("<Button-1>", self._on_mouse_click)

        # Обработка нажатия и отпускания клавиш управления кораблем
        self.root.bind("<KeyPress-Left>", self._on_key_press)
        self.root.bind("<KeyPress-Right>", self._on_key_press)
        self.root.bind("<KeyPress-Up>", self._on_key_press)
        self.root.bind("<KeyPress-space>", self._on_key_press)

        self.root.bind("<KeyRelease-Left>", self._on_key_release)
        self.root.bind("<KeyRelease-Right>", self._on_key_release)
        self.root.bind("<KeyRelease-Up>", self._on_key_release)

        self._game_loop()

    def _on_mouse_click(self, event: Any) -> None:
        """Запускает игру только при щелчке строго внутри прямоугольника заставки."""
        if self.model.in_play:
            return

        cx = config.SCREEN_WIDTH / 2
        cy = config.SCREEN_HEIGHT / 2
        hw = config.SPLASH_WIDTH / 2
        hh = config.SPLASH_HEIGHT / 2

        if (cx - hw <= event.x <= cx + hw) and (cy - hh <= event.y <= cy + hh):
            self.model.start_game()

    def _on_key_press(self, event: Any) -> None:
        """Обрабатывает нажатие клавиш поворота, ускорения и выстрела."""
        if not self.model.in_play:
            return

        if event.keysym == "Left":
            self.model.ship.turn_dir = -1
        elif event.keysym == "Right":
            self.model.ship.turn_dir = 1
        elif event.keysym == "Up":
            self.model.ship.thrusting = True
        elif event.keysym == "space":
            self.model.fire_missile()

    def _on_key_release(self, event: Any) -> None:
        """Обрабатывает отпускание клавиш поворота и отключение двигателя."""
        if event.keysym in ("Left", "Right"):
            self.model.ship.turn_dir = 0
        elif event.keysym == "Up":
            self.model.ship.thrusting = False

    def _game_loop(self) -> None:
        """Главный цикл обновления логики и перерисовки кадра."""
        self.model.update()
        self.renderer.render()
        self.root.after(config.FPS_DELAY, self._game_loop)

    def run(self) -> None:
        """Запускает главный цикл обработки событий tkinter."""
        self.root.mainloop()
