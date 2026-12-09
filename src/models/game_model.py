"""Модуль игровой логики и математической модели Agar.io.

Содержит классы еды, клеток (игрока и ботов), расчеты векторов движения,
проверку поглощения и изменение радиуса с сохранением площади.
"""

import math
import random
from typing import List


class Food:
    """Класс частицы корма на игровом поле."""

    def __init__(self, width: int, height: int):
        """Создает частицу еды в случайной точке поля.

        Args:
            width: Ширина игрового поля.
            height: Высота игрового поля.
        """
        self.radius = 5.0
        self.x = random.uniform(self.radius, width - self.radius)
        self.y = random.uniform(self.radius, height - self.radius)
        colors = ["#FF5252", "#FF4081", "#E040FB", "#7C4DFF", "#448AFF", "#00E676", "#FFEA00"]
        self.color = random.choice(colors)


class Cell:
    """Базовый класс клетки (игрока или бота)."""

    def __init__(self, x: float, y: float, radius: float, color: str, name: str = ""):
        """Инициализирует параметры клетки.

        Args:
            x: Начальная координата X.
            y: Начальная координата Y.
            radius: Начальный радиус клетки.
            color: Цвет заливки клетки в формате HEX.
            name: Отображаемое имя клетки.
        """
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.name = name

    @property
    def area(self) -> float:
        """Возвращает площадь клетки (пропорциональна массе)."""
        return math.pi * (self.radius ** 2)

    def grow(self, absorbed_area: float) -> None:
        """Увеличивает радиус клетки за счет поглощенной площади.

        Args:
            absorbed_area: Площадь поглощенного объекта.
        """
        new_area = self.area + absorbed_area
        self.radius = math.sqrt(new_area / math.pi)

    def move_towards(self, target_x: float, target_y: float, width: int, height: int, speed_mult: float = 1.0) -> None:
        """Перемещает клетку в направлении целевых координат.

        Args:
            target_x: Целевая координата X.
            target_y: Целевая координата Y.
            width: Ширина поля для ограничения выхода за границы.
            height: Высота поля для ограничения выхода за границы.
            speed_mult: Индивидуальный множитель скорости (для замедления ботов).
        """
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)

        if distance > 2.0:
            # Сбалансированная, плавная скорость с замедлением при росте массы
            base_speed = max(0.8, 2.6 * (20.0 / self.radius) ** 0.35) * speed_mult
            self.x += (dx / distance) * min(base_speed, distance)
            self.y += (dy / distance) * min(base_speed, distance)

        # Удержание центра клетки внутри границ поля
        self.x = max(self.radius, min(width - self.radius, self.x))
        self.y = max(self.radius, min(height - self.radius, self.y))


class Bot(Cell):
    """Класс бота-соперника со сбалансированным поведением."""

    def __init__(self, width: int, height: int, name: str, max_start_radius: float = 15.0):
        """Создает бота на безопасном расстоянии от центра поля."""
        radius = random.uniform(10.0, max_start_radius)
        while True:
            x = random.uniform(radius, width - radius)
            y = random.uniform(radius, height - radius)
            # Не спавним ботов прямо на голове у игрока в центре экрана
            if math.hypot(x - width / 2, y - height / 2) > 160:
                break

        colors = ["#FF7043", "#AB47BC", "#26A69A", "#FFA726", "#EC407A", "#5C6BC0"]
        super().__init__(x, y, radius, random.choice(colors), name)
        self.target_x = x
        self.target_y = y

    def update_ai(self, player: Cell, foods: List[Food], width: int, height: int) -> None:
        """Определяет поведение бота: приоритет на сбор корма.

        Args:
            player: Объект клетки игрока.
            foods: Список доступного корма на поле.
            width: Ширина игрового поля.
            height: Высота игрового поля.
        """
        dist_to_player = math.hypot(player.x - self.x, player.y - self.y)

        # 1. Убегает от игрока, только если тот совсем близко и заметно крупнее
        if player.radius > self.radius * 1.2 and dist_to_player < 130:
            self.target_x = self.x - (player.x - self.x)
            self.target_y = self.y - (player.y - self.y)
        # 2. Охотится на игрока, только если бот намного крупнее и подошел почти вплотную
        elif self.radius > player.radius * 1.25 and dist_to_player < 140:
            self.target_x = player.x
            self.target_y = player.y
        # 3. Основное поведение — спокойный сбор ближайшего корма
        elif foods:
            nearest_food = min(foods, key=lambda f: math.hypot(f.x - self.x, f.y - self.y))
            self.target_x = nearest_food.x
            self.target_y = nearest_food.y

        # Боты двигаются немного медленнее игрока (0.75 от базовой скорости)
        self.move_towards(self.target_x, self.target_y, width, height, speed_mult=0.75)


class GameModel:
    """Главная модель игры, управляющая всеми объектами и правилами."""

    def __init__(self, width: int, height: int):
        """Инициализирует игровое поле, игрока, ботов и корм.

        Args:
            width: Ширина игрового поля.
            height: Высота игрового поля.
        """
        self.width = width
        self.height = height
        self.score = 0
        self.game_over = False
        self.player = Cell(width / 2, height / 2, 20.0, "#00B0FF", "Игрок")
        self.foods: List[Food] = []
        self.bots: List[Bot] = []
        self.reset()

    def reset(self) -> None:
        """Сбрасывает игру в начальное состояние."""
        self.score = 0
        self.game_over = False
        self.player = Cell(self.width / 2, self.height / 2, 20.0, "#00B0FF", "Игрок")
        self.foods = [Food(self.width, self.height) for _ in range(110)]
        bot_names = ["Alpha", "Beta", "Gamma", "Delta", "Omega"]
        # На старте все боты меньше игрока (радиус от 10 до 15), чтобы дать спокойно развиться
        self.bots = [Bot(self.width, self.height, name, max_start_radius=15.0) for name in bot_names]

    def update(self, mouse_x: float, mouse_y: float) -> None:
        """Выполняет один шаг игровой симуляции.

        Args:
            mouse_x: Текущая координата X курсора мыши.
            mouse_y: Текущая координата Y курсора мыши.
        """
        if self.game_over:
            return

        self.player.move_towards(mouse_x, mouse_y, self.width, self.height, speed_mult=1.0)
        for bot in self.bots:
            bot.update_ai(self.player, self.foods, self.width, self.height)

        # Проверка поедания корма игроком и ботами
        all_cells: List[Cell] = [self.player] + self.bots
        for cell in all_cells:
            for food in self.foods[:]:
                if math.hypot(cell.x - food.x, cell.y - food.y) < cell.radius:
                    cell.grow(math.pi * (food.radius ** 2))
                    self.foods.remove(food)
                    self.foods.append(Food(self.width, self.height))
                    if cell is self.player:
                        self.score += 10

        # Проверка поглощения между игроком и ботами
        for bot in self.bots[:]:
            dist = math.hypot(self.player.x - bot.x, self.player.y - bot.y)
            if self.player.radius > bot.radius * 1.15 and dist < self.player.radius - bot.radius * 0.2:
                self.player.grow(bot.area)
                self.score += int(bot.radius * 5)
                self.bots.remove(bot)
                # Новый бот возрождается небольшого размера
                self.bots.append(Bot(self.width, self.height, bot.name, max_start_radius=16.0))
            elif bot.radius > self.player.radius * 1.15 and dist < bot.radius - self.player.radius * 0.2:
                self.game_over = True
                return

        # Проверка поглощения ботов друг другом
        for i in range(len(self.bots)):
            for j in range(i + 1, len(self.bots)):
                b1, b2 = self.bots[i], self.bots[j]
                dist = math.hypot(b1.x - b2.x, b1.y - b2.y)
                if b1.radius > b2.radius * 1.15 and dist < b1.radius:
                    b1.grow(b2.area)
                    self.bots[j] = Bot(self.width, self.height, b2.name, max_start_radius=16.0)
                elif b2.radius > b1.radius * 1.15 and dist < b2.radius:
                    b2.grow(b1.area)
                    self.bots[i] = Bot(self.width, self.height, b1.name, max_start_radius=16.0)
