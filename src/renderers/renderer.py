"""Модуль графического рендеринга игры «Астероиды».

Отрисовывает неподвижный и динамический фон, заставку, корабль с двигателями,
вращающиеся астероиды, ракеты, анимацию взрывов и панель показателей.
"""

import math
import tkinter as tk
from typing import List
from src import config
from src.models.game_model import GameModel, Asteroid, Explosion


class Renderer:
    """Отвечает за визуальное отображение всех кадров на холсте Canvas."""

    def __init__(self, canvas: tk.Canvas, model: GameModel):
        """Инициализирует рендерер.

        Args:
            canvas: Элемент холста tkinter.
            model: Экземпляр игровой модели.
        """
        self.canvas = canvas
        self.model = model

    def _draw_backgrounds(self) -> None:
        """Рисует неподвижный звездный фон и движущийся влево слой мелких астероидов."""
        # Неподвижный фон (звезды)
        for sx, sy, size in self.model.static_stars:
            self.canvas.create_oval(sx, sy, sx + size, sy + size, fill="#90A4AE", outline="")

        # Динамический фон (полупрозрачные по цвету мелкие астероиды, плывущие влево)
        for dx, dy, radius in self.model.moving_debris:
            x = (dx + self.model.bg_offset_x) % config.SCREEN_WIDTH
            self.canvas.create_oval(
                x - radius, dy - radius, x + radius, dy + radius,
                fill="#37474F", outline="#455A64"
            )

    def _draw_ship(self) -> None:
        """Отрисовывает корабль и пламя двигателя при включенном ускорении."""
        ship = self.model.ship
        cos_a = math.cos(ship.angle)
        sin_a = math.sin(ship.angle)
        r = ship.radius

        # Если включен двигатель — рисуем изображение огненного шлейфа из сопла
        if ship.thrusting:
            flame_back_x = ship.x - cos_a * (r * 1.65)
            flame_back_y = ship.y - sin_a * (r * 1.65)
            flame_left_x = ship.x - cos_a * (r * 0.7) - sin_a * (r * 0.4)
            flame_left_y = ship.y - sin_a * (r * 0.7) + cos_a * (r * 0.4)
            flame_right_x = ship.x - cos_a * (r * 0.7) + sin_a * (r * 0.4)
            flame_right_y = ship.y - sin_a * (r * 0.7) - cos_a * (r * 0.4)
            self.canvas.create_polygon(
                flame_back_x, flame_back_y, flame_left_x, flame_left_y, flame_right_x, flame_right_y,
                fill="#FF6D00", outline="#FFD600", width=1
            )

        # Вершины корпуса корабля (нос, левое крыло, выемка кормы, правое крыло)
        nose_x = ship.x + cos_a * r
        nose_y = ship.y + sin_a * r
        left_x = ship.x - cos_a * (r * 0.8) - sin_a * (r * 0.75)
        left_y = ship.y - sin_a * (r * 0.8) + cos_a * (r * 0.75)
        rear_x = ship.x - cos_a * (r * 0.45)
        rear_y = ship.y - sin_a * (r * 0.45)
        right_x = ship.x - cos_a * (r * 0.8) + sin_a * (r * 0.75)
        right_y = ship.y - sin_a * (r * 0.8) - cos_a * (r * 0.75)

        self.canvas.create_polygon(
            nose_x, nose_y, left_x, left_y, rear_x, rear_y, right_x, right_y,
            fill="#ECEFF1", outline="#00E5FF", width=2
        )

    def _draw_asteroid(self, ast: Asteroid) -> None:
        """Отрисовывает вращающийся многоугольник астероида."""
        points: List[float] = []
        num_vertices = len(ast.offsets)
        for i, mult in enumerate(ast.offsets):
            theta = ast.angle + (2 * math.pi * i / num_vertices)
            r = ast.radius * mult
            points.extend([ast.x + math.cos(theta) * r, ast.y + math.sin(theta) * r])

        self.canvas.create_polygon(points, fill="#546E7A", outline="#B0BEC5", width=2)

    def _draw_explosion(self, exp: Explosion) -> None:
        """Отрисовывает расширяющуюся покадровую анимацию взрыва."""
        progress = exp.age / config.EXPLOSION_DURATION
        outer_r = exp.max_radius * progress
        inner_r = outer_r * 0.55

        self.canvas.create_oval(
            exp.x - outer_r, exp.y - outer_r, exp.x + outer_r, exp.y + outer_r,
            fill="#FF3D00", outline="#FF9100", width=2
        )
        self.canvas.create_oval(
            exp.x - inner_r, exp.y - inner_r, exp.x + inner_r, exp.y + inner_r,
            fill="#FFEA00", outline=""
        )

    def _draw_splash_screen(self) -> None:
        """Рисует прямоугольник стартовой заставки строго по центру поля."""
        cx = config.SCREEN_WIDTH / 2
        cy = config.SCREEN_HEIGHT / 2
        hw = config.SPLASH_WIDTH / 2
        hh = config.SPLASH_HEIGHT / 2

        self.canvas.create_rectangle(
            cx - hw, cy - hh, cx + hw, cy + hh,
            fill="#1A237E", outline="#536DFE", width=3
        )
        self.canvas.create_text(
            cx, cy - 30, text="RICE ROCKS",
            fill="#FFFFFF", font=("Helvetica", 28, "bold")
        )
        self.canvas.create_text(
            cx, cy + 25, text="CLICK TO START",
            fill="#00E676", font=("Helvetica", 14, "bold")
        )
        self.canvas.create_text(
            cx, cy + 65, text="Управление: Стрелки + Пробел",
            fill="#B0BEC5", font=("Helvetica", 10)
        )

    def render(self) -> None:
        """Выполняет полную перерисовку текущего игрового кадра."""
        self.canvas.delete("all")
        self._draw_backgrounds()

        # Взрывы отображаются даже при переходе на экран конца игры
        for exp in self.model.explosions:
            self._draw_explosion(exp)

        if self.model.in_play:
            self._draw_ship()
            for ast in self.model.asteroids:
                self._draw_asteroid(ast)
            for missile in self.model.missiles:
                r = missile.radius
                self.canvas.create_oval(
                    missile.x - r, missile.y - r, missile.x + r, missile.y + r,
                    fill="#FF1744", outline="#FF8A80"
                )
        else:
            self._draw_splash_screen()

        # Отображение жизней и очков поверх всех слоев (как на скриншотах в задании)
        self.canvas.create_text(
            40, 25, anchor="nw",
            text=f"Lives: {self.model.lives}",
            fill="#00E676", font=("Helvetica", 18, "bold")
        )
        self.canvas.create_text(
            config.SCREEN_WIDTH - 40, 25, anchor="ne",
            text=f"Score: {self.model.score}",
            fill="#00E676", font=("Helvetica", 18, "bold")
        )
