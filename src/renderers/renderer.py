"""Модуль графической отрисовки игры Agar.io.

Отвечает за рендеринг сетки поля, корма, клеток, счетов и экранов состояния.
"""

import tkinter as tk
from src.models.game_model import GameModel, Cell


class Renderer:
    """Класс отрисовки игровых объектов на холсте Canvas."""

    def __init__(self, canvas: tk.Canvas, model: GameModel):
        """Инициализирует рендерер.

        Args:
            canvas: Холст tkinter для отрисовки.
            model: Экземпляр игровой модели.
        """
        self.canvas = canvas
        self.model = model

    def _draw_grid(self) -> None:
        """Рисует фоновую координатную сетку игрового поля."""
        step = 40
        for x in range(0, self.model.width, step):
            self.canvas.create_line(x, 0, x, self.model.height, fill="#1E1E24")
        for y in range(0, self.model.height, step):
            self.canvas.create_line(0, y, self.model.width, y, fill="#1E1E24")

    def _draw_cell(self, cell: Cell) -> None:
        """Отрисовывает отдельную клетку с контуром и именем.

        Args:
            cell: Объект клетки для отрисовки.
        """
        r = cell.radius
        self.canvas.create_oval(
            cell.x - r, cell.y - r, cell.x + r, cell.y + r,
            fill=cell.color, outline="#FFFFFF", width=2
        )
        font_size = max(8, int(r * 0.35))
        self.canvas.create_text(
            cell.x, cell.y, text=cell.name,
            fill="#FFFFFF", font=("Helvetica", font_size, "bold")
        )

    def render(self, is_paused: bool) -> None:
        """Отрисовывает полный кадр текущего состояния игры.

        Args:
            is_paused: Флаг паузы для отображения соответствующего уведомления.
        """
        self.canvas.delete("all")
        self._draw_grid()

        # Отрисовка частиц корма
        for food in self.model.foods:
            r = food.radius
            self.canvas.create_oval(
                food.x - r, food.y - r, food.x + r, food.y + r,
                fill=food.color, outline=""
            )

        # Сортируем клетки по размеру, чтобы большие перекрывали меньшие при наложении
        cells = sorted([self.model.player] + self.model.bots, key=lambda c: c.radius)
        for cell in cells:
            self._draw_cell(cell)

        # Панель счета и подсказок
        mass = int(self.model.player.radius)
        self.canvas.create_text(
            15, 15, anchor="nw",
            text=f"Очки: {self.model.score}  |  Масса: {mass}",
            fill="#FFFFFF", font=("Helvetica", 13, "bold")
        )
        self.canvas.create_text(
            15, self.model.height - 15, anchor="sw",
            text="[Мышь] — Движение   [Space] — Пауза   [R] — Рестарт",
            fill="#9E9E9E", font=("Helvetica", 10)
        )

        # Экран проигрыша
        if self.model.game_over:
            self.canvas.create_rectangle(
                200, 260, 600, 440, fill="#121216", outline="#FF5252", width=2
            )
            self.canvas.create_text(
                400, 315, text="ИГРА ОКОНЧЕНА",
                fill="#FF5252", font=("Helvetica", 22, "bold")
            )
            self.canvas.create_text(
                400, 360, text=f"Итоговый счет: {self.model.score}",
                fill="#FFFFFF", font=("Helvetica", 14)
            )
            self.canvas.create_text(
                400, 400, text="Нажмите [R] для новой игры",
                fill="#BDBDBD", font=("Helvetica", 11)
            )
        # Экран паузы
        elif is_paused:
            self.canvas.create_text(
                self.model.width / 2, self.model.height / 2,
                text="ПАУЗА", fill="#FFD54F", font=("Helvetica", 28, "bold")
            )
