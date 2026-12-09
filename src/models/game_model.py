"""Модуль физической и математической модели игры «Астероиды».

Содержит классы игровых объектов, расчеты тороидальной геометрии,
инерции корабля, столкновений и генерации астероидов.
"""

import math
import random
from typing import List, Tuple
from src import config


class SpaceObject:
    """Базовый класс для всех движущихся объектов в тороидальном пространстве."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: float,
        angle: float = 0.0,
        angular_vel: float = 0.0,
    ):
        """Инициализирует параметры космического объекта.

        Args:
            x: Координата X центра.
            y: Координата Y центра.
            vx: Скорость по оси X.
            vy: Скорость по оси Y.
            radius: Радиус столкновения объекта.
            angle: Текущий угол поворота в радианах.
            angular_vel: Угловая скорость вращения.
        """
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.angle = angle
        self.angular_vel = angular_vel

    def update_kinematics(self) -> None:
        """Обновляет координаты и угол с учетом тороидальной геометрии поля."""
        self.x = (self.x + self.vx) % config.SCREEN_WIDTH
        self.y = (self.y + self.vy) % config.SCREEN_HEIGHT
        self.angle += self.angular_vel

    def collides_with(self, other: "SpaceObject") -> bool:
        """Проверяет пересечение окружностей двух объектов.

        Args:
            other: Другой космический объект.

        Returns:
            True, если объекты столкнулись, иначе False.
        """
        distance = math.hypot(self.x - other.x, self.y - other.y)
        return distance < (self.radius + other.radius)


class Ship(SpaceObject):
    """Класс космического корабля, управляемого игроком."""

    def __init__(self):
        """Создает неподвижный корабль в центре игрового поля."""
        super().__init__(
            x=config.SCREEN_WIDTH / 2,
            y=config.SCREEN_HEIGHT / 2,
            vx=0.0,
            vy=0.0,
            radius=config.SHIP_RADIUS,
            angle=-math.pi / 2,  # Направлен носом вверх
        )
        self.thrusting = False
        self.turn_dir = 0  # -1 влево, 1 вправо, 0 без поворота

    def reset_to_center(self) -> None:
        """Возрождает неподвижный корабль в центре экрана после гибели."""
        self.x = config.SCREEN_WIDTH / 2
        self.y = config.SCREEN_HEIGHT / 2
        self.vx = 0.0
        self.vy = 0.0
        self.angle = -math.pi / 2
        self.thrusting = False

    def update(self) -> None:
        """Пересчитывает поворот, ускорение от двигателя и сопротивление среды."""
        self.angle += self.turn_dir * config.SHIP_ROTATION_SPEED

        if self.thrusting:
            # Вектор ускорения по направлению ориентации корабля
            self.vx += math.cos(self.angle) * config.SHIP_THRUST
            self.vy += math.sin(self.angle) * config.SHIP_THRUST

        # Сопротивление среды: плавное замедление при выключенных двигателях
        self.vx *= config.SHIP_FRICTION
        self.vy *= config.SHIP_FRICTION

        # Полная остановка при крайне малой скорости
        if math.hypot(self.vx, self.vy) < 0.02 and not self.thrusting:
            self.vx = 0.0
            self.vy = 0.0

        self.update_kinematics()

    def shoot(self) -> "Missile":
        """Создает ракету, вылетающую из носа корабля по его курсу.

        Returns:
            Новый экземпляр ракеты.
        """
        nose_x = self.x + math.cos(self.angle) * (self.radius + 4)
        nose_y = self.y + math.sin(self.angle) * (self.radius + 4)
        missile_vx = math.cos(self.angle) * config.MISSILE_SPEED
        missile_vy = math.sin(self.angle) * config.MISSILE_SPEED
        return Missile(nose_x, nose_y, missile_vx, missile_vy)


class Missile(SpaceObject):
    """Класс ракеты с ограниченным временем жизни."""

    def __init__(self, x: float, y: float, vx: float, vy: float):
        """Инициализирует ракету в точке выстрела."""
        super().__init__(x, y, vx, vy, config.MISSILE_RADIUS)
        self.age = 0

    def update(self) -> bool:
        """Перемещает ракету и проверяет истечение срока её жизни.

        Returns:
            True, если ракета еще активна, False если время жизни истекло.
        """
        self.update_kinematics()
        self.age += 1
        return self.age < config.MISSILE_LIFESPAN


class Asteroid(SpaceObject):
    """Класс астероида со случайной линейной и угловой скоростью."""

    def __init__(self, ship_x: float, ship_y: float):
        """Генерирует астероид в случайном месте поля на безопасном расстоянии от корабля.

        Args:
            ship_x: Текущая координата X корабля.
            ship_y: Текущая координата Y корабля.
        """
        radius = random.uniform(config.ASTEROID_MIN_RADIUS, config.ASTEROID_MAX_RADIUS)
        while True:
            x = random.uniform(0, config.SCREEN_WIDTH)
            y = random.uniform(0, config.SCREEN_HEIGHT)
            if math.hypot(x - ship_x, y - ship_y) > radius + config.SHIP_RADIUS + 90:
                break

        speed = random.uniform(config.ASTEROID_MIN_SPEED, config.ASTEROID_MAX_SPEED)
        move_angle = random.uniform(0, 2 * math.pi)
        vx = math.cos(move_angle) * speed
        vy = math.sin(move_angle) * speed
        angular_vel = random.uniform(-0.05, 0.05)

        super().__init__(x, y, vx, vy, radius, random.uniform(0, 2 * math.pi), angular_vel)
        # Генерация неровной формы многоугольника астероида
        self.offsets = [random.uniform(0.78, 1.15) for _ in range(10)]


class Explosion:
    """Класс покадровой анимации взрыва на месте уничтоженного астероида."""

    def __init__(self, x: float, y: float, max_radius: float):
        """Создает эффект взрыва.

        Args:
            x: Координата X центра взрыва.
            y: Координата Y центра взрыва.
            max_radius: Максимальный радиус разлета частиц.
        """
        self.x = x
        self.y = y
        self.max_radius = max_radius * 1.4
        self.age = 0

    def update(self) -> bool:
        """Обновляет фазу анимации взрыва.

        Returns:
            True, если анимация продолжается, False если завершилась.
        """
        self.age += 1
        return self.age < config.EXPLOSION_DURATION


class GameModel:
    """Главная модель игры, управляющая состоянием, счетом и всеми объектами."""

    def __init__(self):
        """Инициализирует начальное состояние перед стартом (показ заставки)."""
        self.in_play = False
        self.lives = config.INITIAL_LIVES
        self.score = config.INITIAL_SCORE
        self.ship = Ship()
        self.asteroids: List[Asteroid] = []
        self.missiles: List[Missile] = []
        self.explosions: List[Explosion] = []
        self.spawn_timer = 0
        self.bg_offset_x = 0.0

        # Генерация координат неподвижных звезд и подвижного фонового слоя
        self.static_stars: List[Tuple[float, float, int]] = [
            (random.uniform(0, config.SCREEN_WIDTH), random.uniform(0, config.SCREEN_HEIGHT), random.choice([1, 2]))
            for _ in range(70)
        ]
        self.moving_debris: List[Tuple[float, float, float]] = [
            (random.uniform(0, config.SCREEN_WIDTH), random.uniform(0, config.SCREEN_HEIGHT), random.uniform(2, 5))
            for _ in range(35)
        ]

    def start_game(self) -> None:
        """Начинает новую игровую сессию после щелчка по заставке."""
        self.in_play = True
        self.lives = config.INITIAL_LIVES
        self.score = config.INITIAL_SCORE
        self.ship.reset_to_center()
        self.asteroids.clear()
        self.missiles.clear()
        self.explosions.clear()
        self.spawn_timer = 0
        # Сразу создаем несколько стартовых астероидов
        for _ in range(4):
            self.asteroids.append(Asteroid(self.ship.x, self.ship.y))

    def fire_missile(self) -> None:
        """Выпускает ракету, если игра активна."""
        if self.in_play:
            self.missiles.append(self.ship.shoot())

    def update(self) -> None:
        """Выполняет один шаг обновления всей игровой логики."""
        # Движение динамического полупрозрачного фона влево с постоянной скоростью
        self.bg_offset_x = (self.bg_offset_x - config.BG_DEBRIS_SPEED) % config.SCREEN_WIDTH

        # Обновление анимаций взрывов
        self.explosions = [exp for exp in self.explosions if exp.update()]

        if not self.in_play:
            return

        # Обновление корабля и ракет
        self.ship.update()
        self.missiles = [m for m in self.missiles if m.update()]

        # Периодическая генерация новых астероидов
        self.spawn_timer += 1
        if self.spawn_timer >= config.ASTEROID_SPAWN_INTERVAL:
            self.spawn_timer = 0
            if len(self.asteroids) < config.MAX_ASTEROIDS:
                self.asteroids.append(Asteroid(self.ship.x, self.ship.y))

        # Движение астероидов (друг с другом не сталкиваются)
        for ast in self.asteroids:
            ast.update_kinematics()

        # Проверка попаданий ракет в астероиды
        for missile in self.missiles[:]:
            for ast in self.asteroids[:]:
                if missile.collides_with(ast):
                    if missile in self.missiles:
                        self.missiles.remove(missile)
                    if ast in self.asteroids:
                        self.asteroids.remove(ast)
                    self.explosions.append(Explosion(ast.x, ast.y, ast.radius))
                    self.score += 1
                    break

        # Проверка столкновения корабля с астероидами
        for ast in self.asteroids[:]:
            if self.ship.collides_with(ast):
                self.asteroids.remove(ast)
                self.explosions.append(Explosion(ast.x, ast.y, ast.radius))
                self.lives -= 1
                if self.lives <= 0:
                    # Конец игры: возврат к заставке, очистка объектов, сохранение счета
                    self.lives = 0
                    self.in_play = False
                    self.asteroids.clear()
                    self.missiles.clear()
                else:
                    # Возрождение неподвижного корабля в центре поля
                    self.ship.reset_to_center()
                break
