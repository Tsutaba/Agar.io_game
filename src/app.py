"""Модуль управления окном приложения и главным игровым циклом.

Обрабатывает перемещение курсора мыши, нажатия клавиш и обновление кадров.
"""

import tkinter as tk
from typing import Any
from src.models.game_model import GameModel
from src.renderers.renderer import Renderer


class App:
    """Главный класс приложения, связывающий ввод пользователя, модель и рендерер."""

    def __init__(self):
        """Инициализирует окно игры, модель, холст и обработчики событий."""
        self.width = 800
        self.height = 700
        self.root = tk.Tk()
        self.root.title("Лабораторная 3: Agar.io")
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.resizable(False, False)

        self.is_paused = False
        self.mouse_x = self.width / 2
        self.mouse_y = self.height / 2

        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg="#141418")
        self.canvas.pack()

        self.model = GameModel(self.width, self.height)
        self.renderer = Renderer(self.canvas, self.model)

        # Привязка событий мыши и клавиатуры
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.root.bind("<space>", self._toggle_pause)
        self.root.bind("<r>", self._restart_game)
        self.root.bind("<R>", self._restart_game)

        self._game_loop()

    def _on_mouse_move(self, event: Any) -> None:
        """Сохраняет текущие координаты курсора мыши на холсте."""
        self.mouse_x = float(event.x)
        self.mouse_y = float(event.y)

    def _toggle_pause(self, event: Any = None) -> None:
        """Переключает состояние паузы."""
        if not self.model.game_over:
            self.is_paused = not self.is_paused

    def _restart_game(self, event: Any = None) -> None:
        """Перезапускает игру и снимает паузу."""
        self.is_paused = False
        self.model.reset()

    def _game_loop(self) -> None:
        """Главный игровой цикл (обновление логики и отрисовка каждые 16 мс)."""
        if not self.is_paused:
            self.model.update(self.mouse_x, self.mouse_y)

        self.renderer.render(self.is_paused)
        self.root.after(16, self._game_loop)

    def run(self) -> None:
        """Запускает главный цикл обработки событий tkinter."""
        self.root.mainloop()
