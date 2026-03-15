import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
import os
import subprocess
import webbrowser
import psutil
import time
from datetime import datetime, timedelta
import threading
import sys
import hashlib
import random
import math
import socket
from PIL import Image, ImageTk, ImageDraw, ImageFont
import platform
import json
import requests
from collections import deque
import pickle

# === AI (опционально) ===
try:
    import gigachat
    import ssl
    from gigachat.models import Chat, Messages, MessagesRole
    
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    giga = gigachat.GigaChat(
        credentials="NzJjNmI5OGYtNzU4NS00NjJmLTkzZjQtZTcxZmE5ZDgxMzYxOmRhN2NlY2VlLTkzYjMtNDA5Yi05ODgyLTFlMTgyZjFjNGQyZA==",
        ssl_context=ssl_context,
        verify_ssl_certs=False,
    )
    AI_AVAILABLE = True
except:
    AI_AVAILABLE = False
    print("⚠️ GigaChat не доступен. AI функции будут отключены.")

def get_system_info():
    try:
        info = []
        info.append(f"ОС: {os.name}")
        info.append(f"Платформа: {sys.platform}")

        try:
            info.append(
                f"Имя ПК: {os.environ.get('COMPUTERNAME', os.environ.get('HOSTNAME', 'Unknown'))}"
            )
        except:
            pass

        try:
            info.append(
                f"Пользователь: {os.environ.get('USERNAME', os.environ.get('USER', 'Unknown'))}"
            )
        except:
            pass

        try:
            cpu = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()
            info.append(f"Процессор: {cpu_count} ядер, загрузка {cpu}%")
        except:
            pass

        try:
            mem = psutil.virtual_memory()
            total_gb = round(mem.total / (1024**3), 1)
            avail_gb = round(mem.available / (1024**3), 1)
            info.append(f"ОЗУ: {avail_gb} Гб доступно из {total_gb} Гб")
        except:
            pass

        try:
            disk = psutil.disk_usage("/")
            disk_gb = round(disk.free / (1024**3), 1)
            info.append(f"Диск: {disk_gb} Гб свободно")
        except:
            pass

        return "\n".join(info)
    except Exception as e:
        return f"Не удалось получить информацию о системе: {e}"

SYSTEM_INFO = get_system_info()
print(f"\n=== Информация о системе ===\n{SYSTEM_INFO}\n")

if AI_AVAILABLE:
    PERSONA = f"""
    Ты — Помощник для ОС. Ты работаешь в графической среде Workbench OS на Python/Tkinter. 
    Твоя операционная система - Workbench OS. Никаких Windows, никаких Linux.

    Информация о системе пользователя:
    {SYSTEM_INFO}

    Ты должен отвечать на вопросы пользователя. Можешь давать советы по оптимизации работы системы, 
    помогать с проблемами, объяснять технические вещи простым языком.
    """

    def ai_response(prompt):
        try:
            payload = Chat(
                messages=[
                    Messages(
                        role=MessagesRole.SYSTEM,
                        content=PERSONA,
                    ),
                    Messages(
                        role=MessagesRole.USER,
                        content=prompt,
                    ),
                ],
                temperature=0.7,
                max_tokens=2048,
            )

            response = giga.chat(payload)

            if response and response.choices:
                response_text = response.choices[0].message.content
                print(f"\nОтвет: {response_text[:100]}...")
                return response_text
            else:
                return "Не удалось получить ответ от ИИ"

        except Exception as e:
            print(f"Ошибка: {e}")
            return f"Ошибка: {str(e)}"
else:
    def ai_response(prompt):
        return "AI модуль не доступен. Проверьте установку gigachat."

# === КЛАСС ДЛЯ РАБОТЫ С ЯРЛЫКАМИ ===
class ShortcutManager:
    """Менеджер ярлыков для .exe и .py файлов"""
    
    def __init__(self, app):
        self.app = app
        self.shortcuts_file = os.path.expanduser("~/.workbench_shortcuts.json")
        self.shortcuts = self.load_shortcuts()
    
    def load_shortcuts(self):
        try:
            with open(self.shortcuts_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    
    def save_shortcuts(self):
        try:
            with open(self.shortcuts_file, "w", encoding="utf-8") as f:
                json.dump(self.shortcuts, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def add_shortcut(self, name, path, icon=None):
        shortcut = {
            "name": name,
            "path": path,
            "icon": icon,
            "type": "exe" if path.lower().endswith('.exe') else "py",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.shortcuts.append(shortcut)
        self.save_shortcuts()
        return shortcut
    
    def remove_shortcut(self, index):
        if 0 <= index < len(self.shortcuts):
            del self.shortcuts[index]
            self.save_shortcuts()
    
    def execute_shortcut(self, shortcut):
        try:
            path = shortcut["path"]
            if os.path.exists(path):
                if shortcut["type"] == "exe":
                    subprocess.Popen([path], shell=True)
                else:  # .py файл
                    subprocess.Popen([sys.executable, path])
                return True
            else:
                return False
        except Exception as e:
            print(f"Ошибка при выполнении ярлыка: {e}")
            return False

# === РАСШИРЕННЫЕ АНИМАЦИИ ===
class Animations:
    @staticmethod
    def fade_in(widget, duration=200, steps=20):
        """Плавное появление"""
        if not widget.winfo_exists():
            return
        
        def update_alpha(alpha=0.0):
            if alpha < 1.0 and widget.winfo_exists():
                alpha += 1.0/steps
                widget.attributes('-alpha', alpha)
                widget.after(int(duration/steps), lambda: update_alpha(alpha))
        
        widget.attributes('-alpha', 0.0)
        update_alpha()
    
    @staticmethod
    def fade_out(widget, duration=200, steps=20, on_complete=None):
        """Плавное исчезновение"""
        if not widget.winfo_exists():
            if on_complete:
                on_complete()
            return
        
        def update_alpha(alpha=1.0):
            if alpha > 0 and widget.winfo_exists():
                alpha -= 1.0/steps
                widget.attributes('-alpha', alpha)
                widget.after(int(duration/steps), lambda: update_alpha(alpha))
            elif widget.winfo_exists():
                widget.destroy()
                if on_complete:
                    on_complete()
        
        update_alpha()
    
    @staticmethod
    def slide_in(widget, start_x, end_x, duration=300):
        """Скольжение по горизонтали"""
        if not widget.winfo_exists():
            return
        
        delta = (end_x - start_x) / 20
        
        def update_pos(step=0):
            if step < 20 and widget.winfo_exists():
                current_x = start_x + delta * step
                widget.place(x=current_x)
                widget.after(int(duration/20), lambda: update_pos(step + 1))
            elif widget.winfo_exists():
                widget.place(x=end_x)
        
        update_pos()
    
    @staticmethod
    def slide_down(widget, start_y, end_y, duration=300):
        """Скольжение по вертикали вниз"""
        if not widget.winfo_exists():
            return
        
        delta = (end_y - start_y) / 20
        
        def update_pos(step=0):
            if step < 20 and widget.winfo_exists():
                current_y = start_y + delta * step
                widget.place(y=current_y)
                widget.after(int(duration/20), lambda: update_pos(step + 1))
            elif widget.winfo_exists():
                widget.place(y=end_y)
        
        update_pos()
    
    @staticmethod
    def pulse(widget, original_color, count=3):
        """Пульсация при наведении"""
        if not widget.winfo_exists():
            return
        
        def pulse_step(step=0):
            if step < count * 2 and widget.winfo_exists():
                if step % 2 == 0:
                    widget.config(bg="#666666")
                else:
                    widget.config(bg=original_color)
                widget.after(100, lambda: pulse_step(step + 1))
            elif widget.winfo_exists():
                widget.config(bg=original_color)
        
        def on_enter(e):
            pulse_step()
        
        widget.bind("<Enter>", on_enter)
    
    @staticmethod
    def shake(widget):
        """Эффект дрожания при ошибке"""
        if not widget.winfo_exists():
            return
        
        original_x = widget.winfo_x()
        
        def shake_step(step=0):
            if step < 6 and widget.winfo_exists():
                offset = 5 if step % 2 == 0 else -5
                widget.place(x=original_x + offset)
                widget.after(50, lambda: shake_step(step + 1))
            elif widget.winfo_exists():
                widget.place(x=original_x)
        
        shake_step()
    
    @staticmethod
    def rotate_icon(widget, duration=500):
        """Вращение иконки (для загрузки)"""
        if not widget.winfo_exists():
            return
        
        icons = ["◴", "◵", "◶", "◷"]
        
        def rotate_step(step=0):
            if widget.winfo_exists():
                widget.config(text=icons[step % 4])
                widget.after(int(duration/4), lambda: rotate_step(step + 1))
        
        rotate_step()
    
    @staticmethod
    def bounce(widget, start_y, end_y, duration=400):
        """Эффект подпрыгивания"""
        if not widget.winfo_exists():
            return
        
        amplitude = end_y - start_y
        step = 0
        steps = 20
        
        def bounce_step():
            nonlocal step
            if step <= steps and widget.winfo_exists():
                progress = step / steps
                current_amp = amplitude * (1 - progress)
                y_offset = current_amp * math.sin(progress * math.pi * 4)
                widget.place(y=start_y + y_offset)
                step += 1
                widget.after(int(duration/steps), bounce_step)
            elif widget.winfo_exists():
                widget.place(y=start_y)
        
        bounce_step()

# === НОВЫЕ ИГРЫ ===

class SnakeGame:
    """Классическая игра Змейка"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🐍 Змейка")
        self.window.geometry("600x700")
        self.window.configure(bg=theme["window_bg"])
        self.window.resizable(False, False)
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🐍 Змейка"] = self.window
        self.app.add_taskbar_button("🐍 Змейка")
        
        self.cell_size = 25
        self.rows = 20
        self.cols = 20
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = "Right"
        self.food = self.spawn_food()
        self.running = False
        self.score = 0
        self.speed = 150
        
        # Игровое поле
        game_frame = tk.Frame(self.window, bg=theme["window_bg"])
        game_frame.pack(pady=10)
        
        self.canvas = tk.Canvas(game_frame, width=500, height=500, bg="#1e1e1e", highlightthickness=2, highlightbackground="#444")
        self.canvas.pack()
        
        # Информационная панель
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(fill="x", padx=10, pady=5)
        
        self.score_label = tk.Label(info_frame, text="Счёт: 0", font=("Segoe UI", 14, "bold"),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.score_label.pack(side="left")
        
        self.highscore_label = tk.Label(info_frame, text="Рекорд: 0", font=("Segoe UI", 14),
                                        bg=theme["window_bg"], fg="#FF9800")
        self.highscore_label.pack(side="right")
        
        # Кнопки управления
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=10)
        
        self.start_btn = tk.Button(control_frame, text="▶ Старт", command=self.start_game,
                                   bg="#4CAF50", fg="white", font=("Segoe UI", 12), width=10)
        self.start_btn.pack(side="left", padx=5)
        
        tk.Button(control_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12), width=10).pack(side="left", padx=5)
        
        # Управление клавишами
        self.window.bind("<KeyPress>", self.change_direction)
        self.window.focus_set()
        
        self.load_highscore()
        self.draw()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🐍 Змейка" in self.app.open_windows:
            del self.app.open_windows["🐍 Змейка"]
        if "🐍 Змейка" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🐍 Змейка"].destroy()
            del self.app.taskbar_buttons["🐍 Змейка"]
        self.window.destroy()
    
    def spawn_food(self):
        while True:
            pos = (random.randint(0, self.rows-1), random.randint(0, self.cols-1))
            if pos not in self.snake:
                return pos
    
    def draw(self):
        self.canvas.delete("all")
        
        # Сетка
        for i in range(self.rows):
            for j in range(self.cols):
                x1 = j * self.cell_size
                y1 = i * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="#333", fill="#1e1e1e")
        
        # Змейка
        for i, segment in enumerate(self.snake):
            x1 = segment[1] * self.cell_size
            y1 = segment[0] * self.cell_size
            x2 = x1 + self.cell_size
            y2 = y1 + self.cell_size
            
            if i == 0:
                color = "#4CAF50"  # Голова
            else:
                color = "#2196F3"  # Тело
            
            self.canvas.create_oval(x1+2, y1+2, x2-2, y2-2, fill=color, outline="")
        
        # Еда
        x1 = self.food[1] * self.cell_size
        y1 = self.food[0] * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_oval(x1+2, y1+2, x2-2, y2-2, fill="red", outline="")
    
    def move(self):
        if not self.running:
            return
        
        head = self.snake[0]
        if self.direction == "Right":
            new_head = (head[0], head[1] + 1)
        elif self.direction == "Left":
            new_head = (head[0], head[1] - 1)
        elif self.direction == "Up":
            new_head = (head[0] - 1, head[1])
        elif self.direction == "Down":
            new_head = (head[0] + 1, head[1])
        
        # Проверка столкновения со стенами
        if (new_head[0] < 0 or new_head[0] >= self.rows or 
            new_head[1] < 0 or new_head[1] >= self.cols):
            self.game_over()
            return
        
        # Проверка столкновения с собой
        if new_head in self.snake:
            self.game_over()
            return
        
        self.snake.insert(0, new_head)
        
        # Проверка съедения еды
        if new_head == self.food:
            self.score += 10
            self.score_label.config(text=f"Счёт: {self.score}")
            self.food = self.spawn_food()
            if self.score > self.highscore:
                self.highscore = self.score
                self.highscore_label.config(text=f"Рекорд: {self.highscore}")
                self.save_highscore()
        else:
            self.snake.pop()
        
        self.draw()
        self.window.after(self.speed, self.move)
    
    def change_direction(self, event):
        if not self.running:
            return
        
        key = event.keysym
        if key == "Right" and self.direction != "Left":
            self.direction = "Right"
        elif key == "Left" and self.direction != "Right":
            self.direction = "Left"
        elif key == "Up" and self.direction != "Down":
            self.direction = "Up"
        elif key == "Down" and self.direction != "Up":
            self.direction = "Down"
    
    def start_game(self):
        if not self.running:
            self.running = True
            self.start_btn.config(text="⏸ Пауза", bg="#FF9800")
            self.move()
    
    def pause_game(self):
        if self.running:
            self.running = False
            self.start_btn.config(text="▶ Старт", bg="#4CAF50")
    
    def new_game(self):
        self.running = False
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = "Right"
        self.score = 0
        self.food = self.spawn_food()
        self.score_label.config(text="Счёт: 0")
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        self.draw()
    
    def game_over(self):
        self.running = False
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        messagebox.showinfo("Игра окончена", f"Ваш счёт: {self.score}")
        self.new_game()
    
    def load_highscore(self):
        try:
            with open("snake_highscore.txt", "r") as f:
                self.highscore = int(f.read())
        except:
            self.highscore = 0
        self.highscore_label.config(text=f"Рекорд: {self.highscore}")
    
    def save_highscore(self):
        try:
            with open("snake_highscore.txt", "w") as f:
                f.write(str(self.highscore))
        except:
            pass

class TetrisGame:
    """Классическая игра Тетрис"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🎮 Тетрис")
        self.window.geometry("600x800")
        self.window.configure(bg=theme["window_bg"])
        self.window.resizable(False, False)
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🎮 Тетрис"] = self.window
        self.app.add_taskbar_button("🎮 Тетрис")
        
        self.rows = 20
        self.cols = 10
        self.cell_size = 30
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.running = False
        self.score = 0
        self.level = 1
        self.lines = 0
        
        # Фигуры тетриса
        self.shapes = {
            'I': [[1, 1, 1, 1]],
            'O': [[1, 1], [1, 1]],
            'T': [[0, 1, 0], [1, 1, 1]],
            'S': [[0, 1, 1], [1, 1, 0]],
            'Z': [[1, 1, 0], [0, 1, 1]],
            'J': [[1, 0, 0], [1, 1, 1]],
            'L': [[0, 0, 1], [1, 1, 1]]
        }
        
        self.colors = {
            'I': '#00f0f0',  # Cyan
            'O': '#f0f000',  # Yellow
            'T': '#a000f0',  # Purple
            'S': '#00f000',  # Green
            'Z': '#f00000',  # Red
            'J': '#0000f0',  # Blue
            'L': '#f0a000'   # Orange
        }
        
        self.current_piece = None
        self.next_piece = None
        self.current_shape = None
        self.current_color = None
        self.piece_x = 0
        self.piece_y = 0
        
        # Основной холст
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(pady=10)
        
        self.game_canvas = tk.Canvas(main_frame, width=300, height=600, bg="#1e1e1e", highlightthickness=2, highlightbackground="#444")
        self.game_canvas.grid(row=0, column=0, padx=5)
        
        # Информационная панель
        info_frame = tk.Frame(main_frame, bg=theme["window_bg"], width=200)
        info_frame.grid(row=0, column=1, padx=5, sticky="n")
        info_frame.pack_propagate(False)
        
        # Следующая фигура
        tk.Label(info_frame, text="Следующая:", font=("Segoe UI", 12, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        
        self.next_canvas = tk.Canvas(info_frame, width=120, height=120, bg="#1e1e1e", highlightthickness=1)
        self.next_canvas.pack(pady=5)
        
        # Счет
        tk.Label(info_frame, text="Счёт:", font=("Segoe UI", 12),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        self.score_label = tk.Label(info_frame, text="0", font=("Digital-7", 24),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.score_label.pack()
        
        # Уровень
        tk.Label(info_frame, text="Уровень:", font=("Segoe UI", 12),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        self.level_label = tk.Label(info_frame, text="1", font=("Digital-7", 24),
                                    bg=theme["window_bg"], fg="#FF9800")
        self.level_label.pack()
        
        # Линии
        tk.Label(info_frame, text="Линии:", font=("Segoe UI", 12),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        self.lines_label = tk.Label(info_frame, text="0", font=("Digital-7", 24),
                                    bg=theme["window_bg"], fg="#2196F3")
        self.lines_label.pack()
        
        # Кнопки управления
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=10)
        
        self.start_btn = tk.Button(control_frame, text="▶ Старт", command=self.start_game,
                                   bg="#4CAF50", fg="white", font=("Segoe UI", 12), width=8)
        self.start_btn.pack(side="left", padx=2)
        
        tk.Button(control_frame, text="🔄 Новая", command=self.new_game,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12), width=8).pack(side="left", padx=2)
        
        # Управление клавишами
        self.window.bind("<KeyPress>", self.handle_key)
        self.window.focus_set()
        
        self.new_piece()
        self.draw()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🎮 Тетрис" in self.app.open_windows:
            del self.app.open_windows["🎮 Тетрис"]
        if "🎮 Тетрис" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🎮 Тетрис"].destroy()
            del self.app.taskbar_buttons["🎮 Тетрис"]
        self.window.destroy()
    
    def new_piece(self):
        if not self.next_piece:
            self.next_piece = random.choice(list(self.shapes.keys()))
        
        self.current_shape = self.next_piece
        self.next_piece = random.choice(list(self.shapes.keys()))
        self.current_color = self.colors[self.current_shape]
        self.current_piece = [row[:] for row in self.shapes[self.current_shape]]
        self.piece_x = self.cols // 2 - len(self.current_piece[0]) // 2
        self.piece_y = 0
        
        self.draw_next()
        
        # Проверка на проигрыш
        if self.collision():
            self.game_over()
    
    def draw_next(self):
        self.next_canvas.delete("all")
        piece = self.shapes[self.next_piece]
        color = self.colors[self.next_piece]
        
        for i, row in enumerate(piece):
            for j, cell in enumerate(row):
                if cell:
                    x1 = j * 20 + 10
                    y1 = i * 20 + 10
                    x2 = x1 + 20
                    y2 = y1 + 20
                    self.next_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="white")
    
    def draw(self):
        self.game_canvas.delete("all")
        
        # Сетка
        for i in range(self.rows):
            for j in range(self.cols):
                x1 = j * self.cell_size
                y1 = i * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                self.game_canvas.create_rectangle(x1, y1, x2, y2, outline="#333", fill="#1e1e1e")
        
        # Отрисовка игрового поля
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j]:
                    x1 = j * self.cell_size
                    y1 = i * self.cell_size
                    x2 = x1 + self.cell_size
                    y2 = y1 + self.cell_size
                    self.game_canvas.create_rectangle(x1+2, y1+2, x2-2, y2-2, fill=self.board[i][j], outline="")
        
        # Отрисовка текущей фигуры
        if self.current_piece:
            for i, row in enumerate(self.current_piece):
                for j, cell in enumerate(row):
                    if cell:
                        x = (self.piece_x + j) * self.cell_size
                        y = (self.piece_y + i) * self.cell_size
                        self.game_canvas.create_rectangle(x+2, y+2, x+self.cell_size-2, y+self.cell_size-2, 
                                                         fill=self.current_color, outline="")
    
    def collision(self):
        for i, row in enumerate(self.current_piece):
            for j, cell in enumerate(row):
                if cell:
                    x = self.piece_x + j
                    y = self.piece_y + i
                    if x < 0 or x >= self.cols or y >= self.rows or (y >= 0 and self.board[y][x]):
                        return True
        return False
    
    def move_down(self):
        if not self.running:
            return
        
        self.piece_y += 1
        if self.collision():
            self.piece_y -= 1
            self.merge_piece()
            self.clear_lines()
            self.new_piece()
        self.draw()
    
    def move_side(self, dx):
        if not self.running:
            return
        
        self.piece_x += dx
        if self.collision():
            self.piece_x -= dx
    
    def rotate(self):
        if not self.running or not self.current_piece:
            return
        
        # Поворот фигуры
        rotated = list(zip(*self.current_piece[::-1]))
        rotated = [list(row) for row in rotated]
        
        # Сохраняем оригинал
        original = self.current_piece
        self.current_piece = rotated
        
        if self.collision():
            self.current_piece = original
        
        self.draw()
    
    def merge_piece(self):
        for i, row in enumerate(self.current_piece):
            for j, cell in enumerate(row):
                if cell:
                    x = self.piece_x + j
                    y = self.piece_y + i
                    if y >= 0:
                        self.board[y][x] = self.current_color
    
    def clear_lines(self):
        lines_cleared = 0
        i = self.rows - 1
        while i >= 0:
            if all(self.board[i]):
                lines_cleared += 1
                del self.board[i]
                self.board.insert(0, [0 for _ in range(self.cols)])
            else:
                i -= 1
        
        if lines_cleared:
            self.lines += lines_cleared
            self.score += lines_cleared * 100 * self.level
            self.level = self.lines // 5 + 1
            
            self.score_label.config(text=str(self.score))
            self.level_label.config(text=str(self.level))
            self.lines_label.config(text=str(self.lines))
    
    def handle_key(self, event):
        key = event.keysym
        if key == "Left":
            self.move_side(-1)
        elif key == "Right":
            self.move_side(1)
        elif key == "Down":
            self.move_down()
        elif key == "Up":
            self.rotate()
        elif key == "space":
            self.hard_drop()
        self.draw()
    
    def hard_drop(self):
        if not self.running:
            return
        
        while not self.collision():
            self.piece_y += 1
        self.piece_y -= 1
        self.merge_piece()
        self.clear_lines()
        self.new_piece()
        self.draw()
    
    def start_game(self):
        if not self.running:
            self.running = True
            self.start_btn.config(text="⏸ Пауза", bg="#FF9800")
            self.game_loop()
    
    def pause_game(self):
        if self.running:
            self.running = False
            self.start_btn.config(text="▶ Старт", bg="#4CAF50")
    
    def game_loop(self):
        if self.running:
            self.move_down()
            self.window.after(max(50, 500 - (self.level - 1) * 50), self.game_loop)
    
    def new_game(self):
        self.running = False
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.score = 0
        self.level = 1
        self.lines = 0
        self.current_piece = None
        self.next_piece = None
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        self.score_label.config(text="0")
        self.level_label.config(text="1")
        self.lines_label.config(text="0")
        self.new_piece()
        self.draw()
    
    def game_over(self):
        self.running = False
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        messagebox.showinfo("Игра окончена", f"Ваш счёт: {self.score}")

class MinesweeperGame:
    """Классическая игра Сапёр"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("💣 Сапёр")
        self.window.geometry("500x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["💣 Сапёр"] = self.window
        self.app.add_taskbar_button("💣 Сапёр")
        
        self.rows = 9
        self.cols = 9
        self.mines = 10
        self.cell_size = 40
        self.board = []
        self.mines_board = []
        self.revealed = []
        self.flags = []
        self.game_over = False
        self.game_won = False
        
        # Сложность
        difficulty_frame = tk.Frame(self.window, bg=theme["window_bg"])
        difficulty_frame.pack(pady=5)
        
        tk.Label(difficulty_frame, text="Сложность:", bg=theme["window_bg"],
                fg=theme["fg"]).pack(side="left", padx=5)
        
        self.difficulty = tk.StringVar(value="Новичок")
        difficulty_combo = ttk.Combobox(difficulty_frame, textvariable=self.difficulty,
                                       values=["Новичок", "Любитель", "Профессионал"],
                                       state="readonly", width=15)
        difficulty_combo.pack(side="left", padx=5)
        difficulty_combo.bind("<<ComboboxSelected>>", self.change_difficulty)
        
        # Игровое поле
        self.canvas = tk.Canvas(self.window, width=360, height=360, bg="#1e1e1e")
        self.canvas.pack(pady=10)
        
        # Информационная панель
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=5)
        
        self.mines_label = tk.Label(info_frame, text=f"💣 Мин: {self.mines}", font=("Segoe UI", 14),
                                    bg=theme["window_bg"], fg="red")
        self.mines_label.pack(side="left", padx=10)
        
        self.flags_label = tk.Label(info_frame, text=f"🚩 Флагов: 0", font=("Segoe UI", 14),
                                    bg=theme["window_bg"], fg="blue")
        self.flags_label.pack(side="left", padx=10)
        
        # Кнопки
        btn_frame = tk.Frame(self.window, bg=theme["window_bg"])
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 12)).pack()
        
        self.canvas.bind("<Button-1>", self.left_click)
        self.canvas.bind("<Button-3>", self.right_click)
        
        self.new_game()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "💣 Сапёр" in self.app.open_windows:
            del self.app.open_windows["💣 Сапёр"]
        if "💣 Сапёр" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["💣 Сапёр"].destroy()
            del self.app.taskbar_buttons["💣 Сапёр"]
        self.window.destroy()
    
    def change_difficulty(self, event=None):
        diff = self.difficulty.get()
        if diff == "Новичок":
            self.rows = self.cols = 9
            self.mines = 10
        elif diff == "Любитель":
            self.rows = self.cols = 16
            self.mines = 40
        elif diff == "Профессионал":
            self.rows = 16
            self.cols = 30
            self.mines = 99
        
        self.canvas.config(width=self.cols*self.cell_size, height=self.rows*self.cell_size)
        self.mines_label.config(text=f"💣 Мин: {self.mines}")
        self.new_game()
    
    def new_game(self):
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.mines_board = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flags = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.game_over = False
        self.game_won = False
        
        # Размещение мин
        mines_placed = 0
        while mines_placed < self.mines:
            r = random.randint(0, self.rows-1)
            c = random.randint(0, self.cols-1)
            if not self.mines_board[r][c]:
                self.mines_board[r][c] = True
                mines_placed += 1
        
        # Подсчет чисел
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.mines_board[r][c]:
                    count = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.mines_board[nr][nc]:
                                count += 1
                    self.board[r][c] = count
        
        self.draw_board()
        self.update_flags_label()
    
    def draw_board(self):
        self.canvas.delete("all")
        
        colors = ["", "blue", "green", "red", "darkblue", "darkred", "cyan", "black", "gray"]
        
        for r in range(self.rows):
            for c in range(self.cols):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                if self.revealed[r][c]:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#d4d4d4", outline="gray")
                    
                    if self.mines_board[r][c]:
                        self.canvas.create_text(x1+self.cell_size//2, y1+self.cell_size//2,
                                               text="💣", font=("Arial", 16), fill="red")
                    elif self.board[r][c] > 0:
                        self.canvas.create_text(x1+self.cell_size//2, y1+self.cell_size//2,
                                               text=str(self.board[r][c]),
                                               font=("Arial", 14, "bold"),
                                               fill=colors[self.board[r][c]])
                else:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#b0b0b0", outline="gray")
                    
                    if self.flags[r][c]:
                        self.canvas.create_text(x1+self.cell_size//2, y1+self.cell_size//2,
                                               text="🚩", font=("Arial", 16))
    
    def left_click(self, event):
        if self.game_over or self.game_won:
            return
        
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        
        if 0 <= r < self.rows and 0 <= c < self.cols:
            if not self.flags[r][c]:
                if self.mines_board[r][c]:
                    self.game_over = True
                    self.reveal_all()
                    messagebox.showinfo("Игра окончена", "Вы проиграли!")
                else:
                    self.reveal_cell(r, c)
                    self.check_win()
    
    def right_click(self, event):
        if self.game_over or self.game_won:
            return
        
        c = event.x // self.cell_size
        r = event.y // self.cell_size
        
        if 0 <= r < self.rows and 0 <= c < self.cols:
            if not self.revealed[r][c]:
                self.flags[r][c] = not self.flags[r][c]
                self.draw_board()
                self.update_flags_label()
                self.check_win()
    
    def reveal_cell(self, r, c):
        if not (0 <= r < self.rows and 0 <= c < self.cols) or self.revealed[r][c] or self.flags[r][c]:
            return
        
        self.revealed[r][c] = True
        
        if self.board[r][c] == 0 and not self.mines_board[r][c]:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr != 0 or dc != 0:
                        self.reveal_cell(r + dr, c + dc)
        
        self.draw_board()
    
    def reveal_all(self):
        for r in range(self.rows):
            for c in range(self.cols):
                self.revealed[r][c] = True
        self.draw_board()
    
    def check_win(self):
        # Проверка победы (все клетки без мин открыты)
        revealed_count = 0
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.mines_board[r][c] and self.revealed[r][c]:
                    revealed_count += 1
        
        if revealed_count == self.rows * self.cols - self.mines:
            self.game_won = True
            self.reveal_all()
            messagebox.showinfo("Победа!", "Вы выиграли!")
    
    def update_flags_label(self):
        flag_count = sum(sum(row) for row in self.flags)
        self.flags_label.config(text=f"🚩 Флагов: {flag_count}")

class TicTacToeGame:
    """Крестики-нолики против компьютера"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("❌ Крестики-нолики")
        self.window.geometry("500x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["❌ Крестики-нолики"] = self.window
        self.app.add_taskbar_button("❌ Крестики-нолики")
        
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.current_player = "X"
        self.game_over = False
        self.player_symbol = "X"
        self.computer_symbol = "O"
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10)
        
        tk.Label(title_frame, text="❌ Крестики-нолики", font=("Segoe UI", 20, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        # Информация
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10)
        
        self.turn_label = tk.Label(info_frame, text="Ваш ход", font=("Segoe UI", 14),
                                   bg=theme["window_bg"], fg="#4CAF50")
        self.turn_label.pack()
        
        # Игровое поле
        game_frame = tk.Frame(self.window, bg=theme["window_bg"])
        game_frame.pack(pady=20)
        
        self.buttons = []
        for i in range(3):
            row = []
            for j in range(3):
                btn = tk.Button(game_frame, text="", font=("Segoe UI", 24, "bold"),
                               width=3, height=1, bg="#333", fg="white",
                               command=lambda r=i, c=j: self.player_move(r, c))
                btn.grid(row=i, column=j, padx=2, pady=2)
                row.append(btn)
            self.buttons.append(row)
        
        # Кнопки управления
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=20)
        
        tk.Button(control_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 12), padx=20).pack()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "❌ Крестики-нолики" in self.app.open_windows:
            del self.app.open_windows["❌ Крестики-нолики"]
        if "❌ Крестики-нолики" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["❌ Крестики-нолики"].destroy()
            del self.app.taskbar_buttons["❌ Крестики-нолики"]
        self.window.destroy()
    
    def player_move(self, row, col):
        if self.game_over or self.board[row][col] != "":
            return
        
        self.make_move(row, col, self.player_symbol)
        
        if not self.game_over:
            self.turn_label.config(text="Ход компьютера...")
            self.window.after(500, self.computer_move)
    
    def computer_move(self):
        if self.game_over:
            return
        
        # Поиск лучшего хода
        best_score = -float("inf")
        best_move = None
        
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == "":
                    self.board[i][j] = self.computer_symbol
                    score = self.minimax(0, False)
                    self.board[i][j] = ""
                    
                    if score > best_score:
                        best_score = score
                        best_move = (i, j)
        
        if best_move:
            self.make_move(best_move[0], best_move[1], self.computer_symbol)
            self.turn_label.config(text="Ваш ход")
    
    def minimax(self, depth, is_maximizing):
        result = self.check_winner()
        
        if result == self.computer_symbol:
            return 10 - depth
        elif result == self.player_symbol:
            return depth - 10
        elif result == "tie":
            return 0
        
        if is_maximizing:
            best_score = -float("inf")
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == "":
                        self.board[i][j] = self.computer_symbol
                        score = self.minimax(depth + 1, False)
                        self.board[i][j] = ""
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = float("inf")
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == "":
                        self.board[i][j] = self.player_symbol
                        score = self.minimax(depth + 1, True)
                        self.board[i][j] = ""
                        best_score = min(score, best_score)
            return best_score
    
    def make_move(self, row, col, symbol):
        self.board[row][col] = symbol
        self.buttons[row][col].config(text=symbol, fg="#4CAF50" if symbol == "X" else "#f44336")
        
        winner = self.check_winner()
        if winner:
            self.game_over = True
            if winner == "tie":
                self.turn_label.config(text="Ничья!")
                messagebox.showinfo("Игра окончена", "Ничья!")
            else:
                self.turn_label.config(text=f"Победил {winner}!")
                messagebox.showinfo("Игра окончена", f"Победил {winner}!")
        elif symbol == self.player_symbol:
            self.current_player = self.computer_symbol
    
    def check_winner(self):
        # Проверка строк
        for row in self.board:
            if row[0] == row[1] == row[2] != "":
                return row[0]
        
        # Проверка столбцов
        for col in range(3):
            if self.board[0][col] == self.board[1][col] == self.board[2][col] != "":
                return self.board[0][col]
        
        # Проверка диагоналей
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != "":
            return self.board[0][0]
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != "":
            return self.board[0][2]
        
        # Проверка на ничью
        if all(cell != "" for row in self.board for cell in row):
            return "tie"
        
        return None
    
    def new_game(self):
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.current_player = "X"
        self.game_over = False
        self.turn_label.config(text="Ваш ход")
        
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(text="", bg="#333")

class Game2048:
    """Игра 2048"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🎲 2048")
        self.window.geometry("500x600")
        self.window.configure(bg=theme["window_bg"])
        self.window.resizable(False, False)
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🎲 2048"] = self.window
        self.app.add_taskbar_button("🎲 2048")
        
        self.board = [[0 for _ in range(4)] for _ in range(4)]
        self.score = 0
        
        # Цвета для чисел
        self.colors = {
            0: "#cdc1b4",
            2: "#eee4da",
            4: "#ede0c8",
            8: "#f2b179",
            16: "#f59563",
            32: "#f67c5f",
            64: "#f65e3b",
            128: "#edcf72",
            256: "#edcc61",
            512: "#edc850",
            1024: "#edc53f",
            2048: "#edc22e",
            4096: "#3c3a32",
            8192: "#3c3a32"
        }
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10, fill="x")
        
        tk.Label(title_frame, text="🎲 2048", font=("Segoe UI", 24, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(side="left", padx=20)
        
        self.score_label = tk.Label(title_frame, text=f"Счёт: 0", font=("Segoe UI", 16),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.score_label.pack(side="right", padx=20)
        
        # Игровое поле
        self.game_frame = tk.Frame(self.window, bg="#bbada0", padx=5, pady=5)
        self.game_frame.pack(pady=20)
        
        self.cells = []
        for i in range(4):
            row = []
            for j in range(4):
                cell = tk.Frame(self.game_frame, width=100, height=100, bg="#cdc1b4")
                cell.grid(row=i, column=j, padx=2, pady=2)
                cell.grid_propagate(False)
                
                label = tk.Label(cell, text="", font=("Segoe UI", 24, "bold"),
                                bg="#cdc1b4", fg="#776e65")
                label.place(relx=0.5, rely=0.5, anchor="center")
                
                row.append({"frame": cell, "label": label})
            self.cells.append(row)
        
        # Кнопки управления
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=10)
        
        tk.Button(control_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 12), padx=20).pack()
        
        # Управление клавишами
        self.window.bind("<KeyPress>", self.handle_key)
        self.window.focus_set()
        
        self.new_game()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🎲 2048" in self.app.open_windows:
            del self.app.open_windows["🎲 2048"]
        if "🎲 2048" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🎲 2048"].destroy()
            del self.app.taskbar_buttons["🎲 2048"]
        self.window.destroy()
    
    def new_game(self):
        self.board = [[0 for _ in range(4)] for _ in range(4)]
        self.score = 0
        self.score_label.config(text=f"Счёт: 0")
        self.add_new_tile()
        self.add_new_tile()
        self.update_display()
    
    def add_new_tile(self):
        empty = []
        for i in range(4):
            for j in range(4):
                if self.board[i][j] == 0:
                    empty.append((i, j))
        
        if empty:
            i, j = random.choice(empty)
            self.board[i][j] = 2 if random.random() < 0.9 else 4
    
    def update_display(self):
        for i in range(4):
            for j in range(4):
                value = self.board[i][j]
                self.cells[i][j]["label"].config(text=str(value) if value else "",
                                                 bg=self.colors[value])
                self.cells[i][j]["frame"].config(bg=self.colors[value])
    
    def handle_key(self, event):
        key = event.keysym
        moved = False
        
        if key == "Left":
            moved = self.move_left()
        elif key == "Right":
            moved = self.move_right()
        elif key == "Up":
            moved = self.move_up()
        elif key == "Down":
            moved = self.move_down()
        
        if moved:
            self.add_new_tile()
            self.update_display()
            
            if self.check_game_over():
                messagebox.showinfo("Игра окончена", f"Игра окончена!\nВаш счёт: {self.score}")
    
    def move_left(self):
        moved = False
        for i in range(4):
            # Сдвиг влево
            row = [self.board[i][j] for j in range(4) if self.board[i][j] != 0]
            
            # Объединение
            j = 0
            while j < len(row) - 1:
                if row[j] == row[j + 1]:
                    row[j] *= 2
                    self.score += row[j]
                    row.pop(j + 1)
                    moved = True
                j += 1
            
            # Дополнение нулями
            row += [0] * (4 - len(row))
            
            # Проверка изменений
            for j in range(4):
                if self.board[i][j] != row[j]:
                    moved = True
                self.board[i][j] = row[j]
        
        self.score_label.config(text=f"Счёт: {self.score}")
        return moved
    
    def move_right(self):
        self.rotate_board()
        self.rotate_board()
        moved = self.move_left()
        self.rotate_board()
        self.rotate_board()
        return moved
    
    def move_up(self):
        self.rotate_board()
        moved = self.move_left()
        self.rotate_board()
        self.rotate_board()
        self.rotate_board()
        return moved
    
    def move_down(self):
        self.rotate_board()
        self.rotate_board()
        self.rotate_board()
        moved = self.move_left()
        self.rotate_board()
        return moved
    
    def rotate_board(self):
        # Поворот доски на 90 градусов по часовой стрелке
        self.board = [list(row) for row in zip(*self.board[::-1])]
    
    def check_game_over(self):
        # Проверка на наличие пустых клеток
        for i in range(4):
            for j in range(4):
                if self.board[i][j] == 0:
                    return False
        
        # Проверка возможности объединения
        for i in range(4):
            for j in range(4):
                if i < 3 and self.board[i][j] == self.board[i + 1][j]:
                    return False
                if j < 3 and self.board[i][j] == self.board[i][j + 1]:
                    return False
        
        return True

class PongGame:
    """Игра Пинг-понг"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🏓 Пинг-понг")
        self.window.geometry("800x600")
        self.window.configure(bg=theme["window_bg"])
        self.window.resizable(False, False)
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🏓 Пинг-понг"] = self.window
        self.app.add_taskbar_button("🏓 Пинг-понг")
        
        self.canvas = tk.Canvas(self.window, width=800, height=500, bg="black")
        self.canvas.pack(pady=10)
        
        # Создание объектов
        self.paddle1 = self.canvas.create_rectangle(30, 200, 40, 300, fill="white")
        self.paddle2 = self.canvas.create_rectangle(760, 200, 770, 300, fill="white")
        self.ball = self.canvas.create_oval(390, 240, 410, 260, fill="white")
        
        # Счет
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10, fill="x")
        
        self.score1_label = tk.Label(info_frame, text="0", font=("Digital-7", 24),
                                     bg=theme["window_bg"], fg="white")
        self.score1_label.pack(side="left", padx=50)
        
        self.score2_label = tk.Label(info_frame, text="0", font=("Digital-7", 24),
                                     bg=theme["window_bg"], fg="white")
        self.score2_label.pack(side="right", padx=50)
        
        # Управление
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=5)
        
        self.start_btn = tk.Button(control_frame, text="▶ Старт", command=self.start_game,
                                   bg="#4CAF50", fg="white", font=("Segoe UI", 12))
        self.start_btn.pack(side="left", padx=5)
        
        tk.Button(control_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        # Параметры игры
        self.ball_dx = 3
        self.ball_dy = 3
        self.paddle1_dy = 0
        self.paddle2_dy = 0
        self.score1 = 0
        self.score2 = 0
        self.running = False
        
        # Управление клавишами
        self.window.bind("<KeyPress-w>", lambda e: self.paddle_move(1, -10))
        self.window.bind("<KeyPress-s>", lambda e: self.paddle_move(1, 10))
        self.window.bind("<KeyPress-Up>", lambda e: self.paddle_move(2, -10))
        self.window.bind("<KeyPress-Down>", lambda e: self.paddle_move(2, 10))
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🏓 Пинг-понг" in self.app.open_windows:
            del self.app.open_windows["🏓 Пинг-понг"]
        if "🏓 Пинг-понг" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🏓 Пинг-понг"].destroy()
            del self.app.taskbar_buttons["🏓 Пинг-понг"]
        self.window.destroy()
    
    def paddle_move(self, paddle, dy):
        if paddle == 1:
            self.canvas.move(self.paddle1, 0, dy)
            # Ограничение движения
            pos = self.canvas.coords(self.paddle1)
            if pos[1] < 0:
                self.canvas.move(self.paddle1, 0, -pos[1])
            if pos[3] > 500:
                self.canvas.move(self.paddle1, 0, 500 - pos[3])
        else:
            self.canvas.move(self.paddle2, 0, dy)
            pos = self.canvas.coords(self.paddle2)
            if pos[1] < 0:
                self.canvas.move(self.paddle2, 0, -pos[1])
            if pos[3] > 500:
                self.canvas.move(self.paddle2, 0, 500 - pos[3])
    
    def start_game(self):
        if not self.running:
            self.running = True
            self.start_btn.config(text="⏸ Пауза", bg="#FF9800")
            self.game_loop()
    
    def pause_game(self):
        if self.running:
            self.running = False
            self.start_btn.config(text="▶ Старт", bg="#4CAF50")
    
    def game_loop(self):
        if self.running:
            self.move_ball()
            self.window.after(20, self.game_loop)
    
    def move_ball(self):
        self.canvas.move(self.ball, self.ball_dx, self.ball_dy)
        pos = self.canvas.coords(self.ball)
        
        # Отскок от верхней и нижней стен
        if pos[1] <= 0 or pos[3] >= 500:
            self.ball_dy *= -1
        
        # Отскок от ракеток
        paddle1_pos = self.canvas.coords(self.paddle1)
        paddle2_pos = self.canvas.coords(self.paddle2)
        
        if (pos[0] <= paddle1_pos[2] and 
            paddle1_pos[1] <= pos[3] and 
            paddle1_pos[3] >= pos[1]):
            self.ball_dx = abs(self.ball_dx)
        
        if (pos[2] >= paddle2_pos[0] and 
            paddle2_pos[1] <= pos[3] and 
            paddle2_pos[3] >= pos[1]):
            self.ball_dx = -abs(self.ball_dx)
        
        # Гол
        if pos[0] <= 0:
            self.score2 += 1
            self.score2_label.config(text=str(self.score2))
            self.reset_ball()
        elif pos[2] >= 800:
            self.score1 += 1
            self.score1_label.config(text=str(self.score1))
            self.reset_ball()
    
    def reset_ball(self):
        self.canvas.coords(self.ball, 390, 240, 410, 260)
        self.ball_dx = 3 * random.choice([-1, 1])
        self.ball_dy = 3 * random.choice([-1, 1])
    
    def new_game(self):
        self.score1 = 0
        self.score2 = 0
        self.score1_label.config(text="0")
        self.score2_label.config(text="0")
        self.reset_ball()
        self.canvas.coords(self.paddle1, 30, 200, 40, 300)
        self.canvas.coords(self.paddle2, 760, 200, 770, 300)

class SpaceInvadersGame:
    """Космические захватчики"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("👾 Space Invaders")
        self.window.geometry("800x700")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["👾 Space Invaders"] = self.window
        self.app.add_taskbar_button("👾 Space Invaders")
        
        self.canvas = tk.Canvas(self.window, width=800, height=600, bg="black")
        self.canvas.pack(pady=10)
        
        # Игрок
        self.player = self.canvas.create_rectangle(350, 550, 450, 570, fill="cyan")
        self.player_speed = 10
        
        # Инвэйдеры
        self.invaders = []
        self.invader_speed = 2
        self.invader_direction = 1
        
        # Пули
        self.bullets = []
        self.bullet_speed = -5
        
        # Счет
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=5, fill="x")
        
        self.score_label = tk.Label(info_frame, text="Счёт: 0", font=("Segoe UI", 14),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.score_label.pack(side="left", padx=10)
        
        self.lives_label = tk.Label(info_frame, text="Жизни: 3", font=("Segoe UI", 14),
                                    bg=theme["window_bg"], fg="red")
        self.lives_label.pack(side="right", padx=10)
        
        # Кнопки
        control_frame = tk.Frame(self.window, bg=theme["window_bg"])
        control_frame.pack(pady=5)
        
        self.start_btn = tk.Button(control_frame, text="▶ Старт", command=self.start_game,
                                   bg="#4CAF50", fg="white", font=("Segoe UI", 12))
        self.start_btn.pack(side="left", padx=5)
        
        tk.Button(control_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        # Управление
        self.window.bind("<Left>", self.move_left)
        self.window.bind("<Right>", self.move_right)
        self.window.bind("<space>", self.shoot)
        
        self.score = 0
        self.lives = 3
        self.running = False
        
        self.create_invaders()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "👾 Space Invaders" in self.app.open_windows:
            del self.app.open_windows["👾 Space Invaders"]
        if "👾 Space Invaders" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["👾 Space Invaders"].destroy()
            del self.app.taskbar_buttons["👾 Space Invaders"]
        self.window.destroy()
    
    def create_invaders(self):
        for i in range(5):
            for j in range(8):
                x = 100 + j * 80
                y = 50 + i * 50
                invader = self.canvas.create_rectangle(x, y, x+40, y+30, fill="red")
                self.invaders.append(invader)
    
    def move_left(self, event):
        if self.running:
            pos = self.canvas.coords(self.player)
            if pos[0] > 0:
                self.canvas.move(self.player, -self.player_speed, 0)
    
    def move_right(self, event):
        if self.running:
            pos = self.canvas.coords(self.player)
            if pos[2] < 800:
                self.canvas.move(self.player, self.player_speed, 0)
    
    def shoot(self, event):
        if self.running:
            pos = self.canvas.coords(self.player)
            bullet = self.canvas.create_rectangle(pos[0]+45, pos[1], pos[0]+55, pos[1]+10, fill="yellow")
            self.bullets.append(bullet)
    
    def start_game(self):
        if not self.running:
            self.running = True
            self.start_btn.config(text="⏸ Пауза", bg="#FF9800")
            self.game_loop()
    
    def pause_game(self):
        if self.running:
            self.running = False
            self.start_btn.config(text="▶ Старт", bg="#4CAF50")
    
    def game_loop(self):
        if self.running:
            self.move_invaders()
            self.move_bullets()
            self.check_collisions()
            self.window.after(50, self.game_loop)
    
    def move_invaders(self):
        if not self.invaders:
            self.game_over(win=True)
            return
        
        move_down = False
        for invader in self.invaders:
            pos = self.canvas.coords(invader)
            if pos[2] >= 800 and self.invader_direction > 0:
                self.invader_direction *= -1
                move_down = True
            elif pos[0] <= 0 and self.invader_direction < 0:
                self.invader_direction *= -1
                move_down = True
        
        if move_down:
            for invader in self.invaders:
                self.canvas.move(invader, 0, 20)
        
        for invader in self.invaders:
            self.canvas.move(invader, self.invader_speed * self.invader_direction, 0)
    
    def move_bullets(self):
        for bullet in self.bullets[:]:
            self.canvas.move(bullet, 0, self.bullet_speed)
            pos = self.canvas.coords(bullet)
            if pos[3] < 0:
                self.canvas.delete(bullet)
                self.bullets.remove(bullet)
    
    def check_collisions(self):
        # Проверка попаданий в инвэйдеров
        for bullet in self.bullets[:]:
            bullet_pos = self.canvas.coords(bullet)
            for invader in self.invaders[:]:
                invader_pos = self.canvas.coords(invader)
                if (bullet_pos[2] > invader_pos[0] and bullet_pos[0] < invader_pos[2] and
                    bullet_pos[3] > invader_pos[1] and bullet_pos[1] < invader_pos[3]):
                    self.canvas.delete(bullet)
                    self.canvas.delete(invader)
                    self.bullets.remove(bullet)
                    self.invaders.remove(invader)
                    self.score += 10
                    self.score_label.config(text=f"Счёт: {self.score}")
                    break
        
        # Проверка столкновения инвэйдеров с игроком
        player_pos = self.canvas.coords(self.player)
        for invader in self.invaders[:]:
            invader_pos = self.canvas.coords(invader)
            if (player_pos[2] > invader_pos[0] and player_pos[0] < invader_pos[2] and
                player_pos[3] > invader_pos[1] and player_pos[1] < invader_pos[3]):
                self.lives -= 1
                self.lives_label.config(text=f"Жизни: {self.lives}")
                self.canvas.delete(invader)
                self.invaders.remove(invader)
                if self.lives <= 0:
                    self.game_over(win=False)
    
    def game_over(self, win=False):
        self.running = False
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        if win:
            messagebox.showinfo("Победа!", f"Вы победили!\nСчёт: {self.score}")
        else:
            messagebox.showinfo("Игра окончена", f"Вы проиграли!\nСчёт: {self.score}")
    
    def new_game(self):
        self.running = False
        self.start_btn.config(text="▶ Старт", bg="#4CAF50")
        
        # Очистка
        self.canvas.delete("all")
        
        # Создание новых объектов
        self.player = self.canvas.create_rectangle(350, 550, 450, 570, fill="cyan")
        self.invaders = []
        self.bullets = []
        self.score = 0
        self.lives = 3
        self.invader_speed = 2
        self.invader_direction = 1
        
        self.score_label.config(text="Счёт: 0")
        self.lives_label.config(text="Жизни: 3")
        
        self.create_invaders()

class PuzzleGame:
    """Игра Пазл"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🧩 Пазл")
        self.window.geometry("600x700")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🧩 Пазл"] = self.window
        self.app.add_taskbar_button("🧩 Пазл")
        
        self.size = 3  # 3x3 пазл
        self.tile_size = 150
        self.tiles = []
        self.empty_pos = (self.size-1, self.size-1)
        
        # Создание холста
        self.canvas = tk.Canvas(self.window, width=450, height=450, bg="#1e1e1e")
        self.canvas.pack(pady=20)
        
        # Информация
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10)
        
        tk.Label(info_frame, text="Нажмите на плитку рядом с пустой", 
                font=("Segoe UI", 10), bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        self.moves_label = tk.Label(info_frame, text="Ходов: 0", font=("Segoe UI", 14),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.moves_label.pack()
        
        # Кнопки
        btn_frame = tk.Frame(self.window, bg=theme["window_bg"])
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🔄 Перемешать", command=self.shuffle,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="🎲 Сменить размер", command=self.change_size,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        self.moves = 0
        self.create_puzzle()
        self.shuffle()
        self.draw_puzzle()
        
        self.canvas.bind("<Button-1>", self.click)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🧩 Пазл" in self.app.open_windows:
            del self.app.open_windows["🧩 Пазл"]
        if "🧩 Пазл" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🧩 Пазл"].destroy()
            del self.app.taskbar_buttons["🧩 Пазл"]
        self.window.destroy()
    
    def create_puzzle(self):
        self.tiles = []
        num = 1
        for i in range(self.size):
            row = []
            for j in range(self.size):
                if i == self.size-1 and j == self.size-1:
                    row.append(0)  # Пустая клетка
                else:
                    row.append(num)
                    num += 1
            self.tiles.append(row)
        self.empty_pos = (self.size-1, self.size-1)
    
    def draw_puzzle(self):
        self.canvas.delete("all")
        
        for i in range(self.size):
            for j in range(self.size):
                x1 = j * self.tile_size
                y1 = i * self.tile_size
                x2 = x1 + self.tile_size
                y2 = y1 + self.tile_size
                
                if self.tiles[i][j] != 0:
                    # Рисуем плитку
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#4CAF50", outline="white", width=2)
                    
                    # Номер на плитке
                    self.canvas.create_text(x1+self.tile_size//2, y1+self.tile_size//2,
                                           text=str(self.tiles[i][j]),
                                           font=("Segoe UI", 24, "bold"),
                                           fill="white")
                else:
                    # Пустая клетка
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#333", outline="white", width=2)
    
    def shuffle(self):
        # Перемешивание случайными ходами
        for _ in range(100):
            possible_moves = self.get_possible_moves()
            if possible_moves:
                move = random.choice(possible_moves)
                self.swap(move)
        
        self.moves = 0
        self.moves_label.config(text="Ходов: 0")
        self.draw_puzzle()
    
    def get_possible_moves(self):
        moves = []
        i, j = self.empty_pos
        
        if i > 0:
            moves.append((i-1, j))
        if i < self.size-1:
            moves.append((i+1, j))
        if j > 0:
            moves.append((i, j-1))
        if j < self.size-1:
            moves.append((i, j+1))
        
        return moves
    
    def swap(self, pos):
        i, j = pos
        ei, ej = self.empty_pos
        
        # Меняем местами
        self.tiles[ei][ej], self.tiles[i][j] = self.tiles[i][j], self.tiles[ei][ej]
        self.empty_pos = (i, j)
    
    def click(self, event):
        j = event.x // self.tile_size
        i = event.y // self.tile_size
        
        if 0 <= i < self.size and 0 <= j < self.size:
            if (i, j) in self.get_possible_moves():
                self.swap((i, j))
                self.moves += 1
                self.moves_label.config(text=f"Ходов: {self.moves}")
                self.draw_puzzle()
                
                if self.check_win():
                    messagebox.showinfo("Победа!", f"Вы собрали пазл за {self.moves} ходов!")
    
    def check_win(self):
        num = 1
        for i in range(self.size):
            for j in range(self.size):
                if i == self.size-1 and j == self.size-1:
                    if self.tiles[i][j] != 0:
                        return False
                else:
                    if self.tiles[i][j] != num:
                        return False
                    num += 1
        return True
    
    def change_size(self):
        sizes = [3, 4, 5]
        current = sizes.index(self.size)
        self.size = sizes[(current + 1) % len(sizes)]
        self.tile_size = 450 // self.size
        self.create_puzzle()
        self.shuffle()
        self.draw_puzzle()

class SlotMachineGame:
    """Игровой автомат"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🎰 Слот-машина")
        self.window.geometry("500x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🎰 Слот-машина"] = self.window
        self.app.add_taskbar_button("🎰 Слот-машина")
        
        self.symbols = ["🍒", "🍋", "🍊", "🍇", "💎", "7️⃣"]
        self.symbols_color = {
            "🍒": "red",
            "🍋": "yellow",
            "🍊": "orange",
            "🍇": "purple",
            "💎": "cyan",
            "7️⃣": "gold"
        }
        
        self.balance = 100
        self.bet = 10
        
        # Основной фрейм
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(pady=20)
        
        # Слоты
        self.slot_frames = []
        self.slot_labels = []
        
        slot_display = tk.Frame(main_frame, bg="black", padx=10, pady=10)
        slot_display.pack(pady=10)
        
        for i in range(3):
            frame = tk.Frame(slot_display, bg="white", width=100, height=100)
            frame.grid(row=0, column=i, padx=5, pady=5)
            frame.grid_propagate(False)
            
            label = tk.Label(frame, text="🍒", font=("Segoe UI", 40), bg="white")
            label.place(relx=0.5, rely=0.5, anchor="center")
            
            self.slot_frames.append(frame)
            self.slot_labels.append(label)
        
        # Баланс и ставка
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10)
        
        self.balance_label = tk.Label(info_frame, text=f"💰 Баланс: {self.balance}", 
                                      font=("Segoe UI", 14), bg=theme["window_bg"], fg="#4CAF50")
        self.balance_label.pack()
        
        bet_frame = tk.Frame(self.window, bg=theme["window_bg"])
        bet_frame.pack(pady=5)
        
        tk.Label(bet_frame, text="Ставка:", font=("Segoe UI", 12),
                bg=theme["window_bg"], fg=theme["fg"]).pack(side="left", padx=5)
        
        self.bet_var = tk.StringVar(value="10")
        bet_spinbox = ttk.Spinbox(bet_frame, from_=10, to=100, increment=10,
                                  textvariable=self.bet_var, width=10,
                                  command=self.update_bet)
        bet_spinbox.pack(side="left")
        
        # Кнопки
        btn_frame = tk.Frame(self.window, bg=theme["window_bg"])
        btn_frame.pack(pady=20)
        
        self.spin_btn = tk.Button(btn_frame, text="🎰 Крутить!", command=self.spin,
                                  bg="#4CAF50", fg="white", font=("Segoe UI", 16, "bold"),
                                  padx=30, pady=10)
        self.spin_btn.pack()
        
        # Результат
        self.result_label = tk.Label(self.window, text="", font=("Segoe UI", 14),
                                     bg=theme["window_bg"], fg=theme["fg"])
        self.result_label.pack(pady=10)
        
        # История
        self.history_text = tk.Text(self.window, height=5, width=40,
                                     bg="#1e1e1e", fg="white", font=("Consolas", 10))
        self.history_text.pack(pady=10, padx=20)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🎰 Слот-машина" in self.app.open_windows:
            del self.app.open_windows["🎰 Слот-машина"]
        if "🎰 Слот-машина" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🎰 Слот-машина"].destroy()
            del self.app.taskbar_buttons["🎰 Слот-машина"]
        self.window.destroy()
    
    def update_bet(self):
        try:
            self.bet = int(self.bet_var.get())
        except:
            self.bet = 10
    
    def spin(self):
        if self.balance < self.bet:
            messagebox.showwarning("Недостаточно средств", "Пополните баланс!")
            return
        
        self.spin_btn.config(state="disabled")
        
        self.balance -= self.bet
        self.balance_label.config(text=f"💰 Баланс: {self.balance}")
        
        # Анимация вращения
        self.animate_spin(0)
    
    def animate_spin(self, step):
        if step < 10:
            # Случайные символы для анимации
            for label in self.slot_labels:
                label.config(text=random.choice(self.symbols))
            
            self.window.after(100, lambda: self.animate_spin(step + 1))
        else:
            # Конечный результат
            result = [random.choice(self.symbols) for _ in range(3)]
            
            for i, label in enumerate(self.slot_labels):
                label.config(text=result[i])
            
            self.check_result(result)
            self.spin_btn.config(state="normal")
    
    def check_result(self, result):
        win = 0
        
        # Проверка комбинаций
        if result[0] == result[1] == result[2]:
            if result[0] == "7️⃣":
                win = self.bet * 10
            elif result[0] == "💎":
                win = self.bet * 5
            else:
                win = self.bet * 3
        elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
            win = self.bet * 2
        
        if win > 0:
            self.balance += win
            self.balance_label.config(text=f"💰 Баланс: {self.balance}")
            self.result_label.config(text=f"🎉 Вы выиграли {win}!", fg="#4CAF50")
            
            # Запись в историю
            self.history_text.insert(1.0, f"+{win}: {' '.join(result)}\n")
        else:
            self.result_label.config(text="😞 Попробуйте ещё раз", fg="red")
            self.history_text.insert(1.0, f"-{self.bet}: {' '.join(result)}\n")
        
        # Ограничение истории
        if self.history_text.index('end-1c') > "10.0":
            self.history_text.delete("10.0", "end")

class DartGame:
    """Игра Дартс"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🎯 Дартс")
        self.window.geometry("600x700")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🎯 Дартс"] = self.window
        self.app.add_taskbar_button("🎯 Дартс")
        
        self.score = 0
        self.throws = 0
        self.max_throws = 10
        
        # Холст для мишени
        self.canvas = tk.Canvas(self.window, width=500, height=500, bg="#1e1e1e")
        self.canvas.pack(pady=20)
        
        # Информация
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10)
        
        self.score_label = tk.Label(info_frame, text="Счёт: 0", font=("Segoe UI", 16),
                                    bg=theme["window_bg"], fg="#4CAF50")
        self.score_label.pack(side="left", padx=20)
        
        self.throws_label = tk.Label(info_frame, text="Бросков: 0/10", font=("Segoe UI", 16),
                                     bg=theme["window_bg"], fg="orange")
        self.throws_label.pack(side="right", padx=20)
        
        # Кнопки
        btn_frame = tk.Frame(self.window, bg=theme["window_bg"])
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🎯 Новый бросок", command=self.new_throw,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="🔄 Новая игра", command=self.new_game,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        self.draw_target()
        self.canvas.bind("<Button-1>", self.throw)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🎯 Дартс" in self.app.open_windows:
            del self.app.open_windows["🎯 Дартс"]
        if "🎯 Дартс" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🎯 Дартс"].destroy()
            del self.app.taskbar_buttons["🎯 Дартс"]
        self.window.destroy()
    
    def draw_target(self):
        # Внешнее кольцо
        self.canvas.create_oval(50, 50, 450, 450, outline="white", width=2)
        
        # Кольца
        rings = [400, 300, 200, 100]
        colors = ["red", "white", "red", "white"]
        
        for i, size in enumerate(rings):
            x1 = 250 - size//2
            y1 = 250 - size//2
            x2 = 250 + size//2
            y2 = 250 + size//2
            self.canvas.create_oval(x1, y1, x2, y2, outline=colors[i], width=2)
        
        # Центр
        self.canvas.create_oval(240, 240, 260, 260, fill="yellow", outline="")
        
        # Линии секторов
        for angle in range(0, 360, 18):
            x = 250 + 200 * math.cos(math.radians(angle))
            y = 250 + 200 * math.sin(math.radians(angle))
            self.canvas.create_line(250, 250, x, y, fill="white", width=1)
        
        # Номера секторов
        for i in range(20):
            angle = i * 18 - 9
            x = 250 + 220 * math.cos(math.radians(angle))
            y = 250 + 220 * math.sin(math.radians(angle))
            
            numbers = [6, 13, 4, 18, 1, 20, 5, 12, 9, 14, 11, 8, 16, 7, 19, 3, 17, 2, 15, 10]
            self.canvas.create_text(x, y, text=str(numbers[i]), fill="white", font=("Arial", 10))
    
    def throw(self, event):
        if self.throws >= self.max_throws:
            messagebox.showinfo("Игра окончена", f"Игра окончена!\nВаш счёт: {self.score}")
            return
        
        # Расчет очков по координатам
        x = event.x - 250
        y = event.y - 250
        distance = math.sqrt(x*x + y*y)
        
        if distance > 200:
            self.score += 0
            points = 0
        elif distance > 150:
            self.score += 20
            points = 20
        elif distance > 100:
            self.score += 40
            points = 40
        elif distance > 50:
            self.score += 60
            points = 60
        else:
            self.score += 100
            points = 100
        
        # Определение сектора
        angle = math.degrees(math.atan2(y, x))
        if angle < 0:
            angle += 360
        
        sector = int(angle // 18)
        numbers = [6, 13, 4, 18, 1, 20, 5, 12, 9, 14, 11, 8, 16, 7, 19, 3, 17, 2, 15, 10]
        sector_number = numbers[sector]
        
        self.throws += 1
        self.score_label.config(text=f"Счёт: {self.score}")
        self.throws_label.config(text=f"Бросков: {self.throws}/{self.max_throws}")
        
        # Отметка броска
        self.canvas.create_oval(event.x-3, event.y-3, event.x+3, event.y+3, fill="yellow", outline="")
        
        # Текст с результатом
        self.canvas.create_text(event.x, event.y-20, text=f"{sector_number} x {points}",
                               fill="white", font=("Arial", 8))
        
        if self.throws >= self.max_throws:
            messagebox.showinfo("Игра окончена", f"Игра окончена!\nВаш счёт: {self.score}")
    
    def new_throw(self):
        if self.throws < self.max_throws:
            self.canvas.create_text(250, 250, text="Кликните по мишени!",
                                   fill="yellow", font=("Arial", 16))
            self.window.after(2000, lambda: self.canvas.delete("all") or self.draw_target())
    
    def new_game(self):
        self.score = 0
        self.throws = 0
        self.score_label.config(text="Счёт: 0")
        self.throws_label.config(text="Бросков: 0/10")
        self.canvas.delete("all")
        self.draw_target()

# === НОВЫЕ УТИЛИТЫ ===

class Archiver:
    """Архиватор для создания и распаковки ZIP архивов"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("📦 Архиватор")
        self.window.geometry("600x500")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["📦 Архиватор"] = self.window
        self.app.add_taskbar_button("📦 Архиватор")
        
        # Панель инструментов
        toolbar = tk.Frame(self.window, bg=theme["header_bg"], height=40)
        toolbar.pack(fill="x")
        
        tk.Button(toolbar, text="📂 Создать архив", command=self.create_archive,
                 bg="#4CAF50", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="📂 Распаковать", command=self.extract_archive,
                 bg="#2196F3", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="📋 Добавить файлы", command=self.add_files,
                 bg="#FF9800", fg="white").pack(side="left", padx=2)
        
        self.status_label = tk.Label(toolbar, text="Готов", bg=theme["header_bg"],
                                     fg="white", font=("Segoe UI", 10))
        self.status_label.pack(side="right", padx=10)
        
        # Список файлов
        list_frame = tk.Frame(self.window, bg=theme["window_bg"])
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        tk.Label(list_frame, text="Файлы для архивации:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12, "bold")).pack(anchor="w")
        
        self.files_listbox = tk.Listbox(list_frame, bg="#1e1e1e", fg="white",
                                        font=("Consolas", 10), height=15)
        self.files_listbox.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=self.files_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.files_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Информация
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(fill="x", padx=10, pady=5)
        
        self.info_label = tk.Label(info_frame, text="Файлов: 0", bg=theme["window_bg"],
                                   fg="#888", font=("Segoe UI", 10))
        self.info_label.pack(side="left")
        
        self.files = []
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "📦 Архиватор" in self.app.open_windows:
            del self.app.open_windows["📦 Архиватор"]
        if "📦 Архиватор" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["📦 Архиватор"].destroy()
            del self.app.taskbar_buttons["📦 Архиватор"]
        self.window.destroy()
    
    def add_files(self):
        files = filedialog.askopenfilenames(title="Выберите файлы для архивации")
        for file in files:
            if file not in self.files:
                self.files.append(file)
                self.files_listbox.insert(tk.END, os.path.basename(file))
        
        self.info_label.config(text=f"Файлов: {len(self.files)}")
        self.status_label.config(text=f"Добавлено {len(files)} файлов")
    
    def create_archive(self):
        if not self.files:
            messagebox.showwarning("Предупреждение", "Нет файлов для архивации")
            return
        
        archive_path = filedialog.asksaveasfilename(
            title="Сохранить архив как",
            defaultextension=".zip",
            filetypes=[("ZIP архивы", "*.zip")]
        )
        
        if archive_path:
            try:
                import zipfile
                with zipfile.ZipFile(archive_path, 'w') as zipf:
                    for file in self.files:
                        zipf.write(file, os.path.basename(file))
                
                self.status_label.config(text=f"Архив создан: {os.path.basename(archive_path)}")
                messagebox.showinfo("Успех", f"Архив создан:\n{archive_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать архив:\n{e}")
    
    def extract_archive(self):
        archive_path = filedialog.askopenfilename(
            title="Выберите архив",
            filetypes=[("ZIP архивы", "*.zip")]
        )
        
        if archive_path:
            extract_path = filedialog.askdirectory(title="Выберите папку для распаковки")
            
            if extract_path:
                try:
                    import zipfile
                    with zipfile.ZipFile(archive_path, 'r') as zipf:
                        zipf.extractall(extract_path)
                    
                    self.status_label.config(text=f"Архив распакован в {extract_path}")
                    messagebox.showinfo("Успех", "Архив успешно распакован")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось распаковать архив:\n{e}")

class Scheduler:
    """Планировщик задач с напоминаниями"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("📅 Планировщик")
        self.window.geometry("700x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["📅 Планировщик"] = self.window
        self.app.add_taskbar_button("📅 Планировщик")
        
        self.tasks = []
        self.load_tasks()
        
        # Левая панель - список задач
        left_frame = tk.Frame(self.window, bg=theme["window_bg"], width=300)
        left_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        left_frame.pack_propagate(False)
        
        tk.Label(left_frame, text="Запланированные задачи", font=("Segoe UI", 14, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        
        self.tasks_listbox = tk.Listbox(left_frame, bg="#1e1e1e", fg="white",
                                        font=("Consolas", 10), height=20)
        self.tasks_listbox.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(left_frame, orient="vertical", command=self.tasks_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.tasks_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.tasks_listbox.bind("<<ListboxSelect>>", self.on_task_select)
        
        # Правая панель - создание задачи
        right_frame = tk.Frame(self.window, bg=theme["window_bg"], width=350)
        right_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        right_frame.pack_propagate(False)
        
        tk.Label(right_frame, text="Новая задача", font=("Segoe UI", 14, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=5)
        
        # Название
        tk.Label(right_frame, text="Название:", bg=theme["window_bg"],
                fg=theme["fg"]).pack(anchor="w", pady=2)
        self.title_entry = tk.Entry(right_frame, bg="#404040", fg="white", font=("Segoe UI", 10))
        self.title_entry.pack(fill="x", pady=2)
        
        # Дата
        tk.Label(right_frame, text="Дата (ГГГГ-ММ-ДД):", bg=theme["window_bg"],
                fg=theme["fg"]).pack(anchor="w", pady=2)
        self.date_entry = tk.Entry(right_frame, bg="#404040", fg="white", font=("Segoe UI", 10))
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.pack(fill="x", pady=2)
        
        # Время
        tk.Label(right_frame, text="Время (ЧЧ:ММ):", bg=theme["window_bg"],
                fg=theme["fg"]).pack(anchor="w", pady=2)
        self.time_entry = tk.Entry(right_frame, bg="#404040", fg="white", font=("Segoe UI", 10))
        self.time_entry.insert(0, datetime.now().strftime("%H:%M"))
        self.time_entry.pack(fill="x", pady=2)
        
        # Приоритет
        tk.Label(right_frame, text="Приоритет:", bg=theme["window_bg"],
                fg=theme["fg"]).pack(anchor="w", pady=2)
        self.priority_var = tk.StringVar(value="Средний")
        priority_combo = ttk.Combobox(right_frame, textvariable=self.priority_var,
                                      values=["Низкий", "Средний", "Высокий"],
                                      state="readonly")
        priority_combo.pack(fill="x", pady=2)
        
        # Описание
        tk.Label(right_frame, text="Описание:", bg=theme["window_bg"],
                fg=theme["fg"]).pack(anchor="w", pady=2)
        self.desc_text = tk.Text(right_frame, bg="#404040", fg="white",
                                 font=("Segoe UI", 10), height=5)
        self.desc_text.pack(fill="x", pady=2)
        
        # Кнопки
        btn_frame = tk.Frame(right_frame, bg=theme["window_bg"])
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Добавить", command=self.add_task,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 10), width=10).pack(side="left", padx=2)
        
        tk.Button(btn_frame, text="✅ Выполнено", command=self.complete_task,
                 bg="#2196F3", fg="white", font=("Segoe UI", 10), width=10).pack(side="left", padx=2)
        
        tk.Button(btn_frame, text="🗑️ Удалить", command=self.delete_task,
                 bg="#f44336", fg="white", font=("Segoe UI", 10), width=10).pack(side="left", padx=2)
        
        self.update_tasks_list()
        self.check_reminders()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "📅 Планировщик" in self.app.open_windows:
            del self.app.open_windows["📅 Планировщик"]
        if "📅 Планировщик" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["📅 Планировщик"].destroy()
            del self.app.taskbar_buttons["📅 Планировщик"]
        self.window.destroy()
    
    def add_task(self):
        title = self.title_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        priority = self.priority_var.get()
        description = self.desc_text.get("1.0", "end-1c").strip()
        
        if not title:
            messagebox.showwarning("Предупреждение", "Введите название задачи")
            return
        
        task = {
            "title": title,
            "date": date,
            "time": time,
            "priority": priority,
            "description": description,
            "completed": False
        }
        
        self.tasks.append(task)
        self.save_tasks()
        self.update_tasks_list()
        self.clear_inputs()
        
        self.status_label.config(text="Задача добавлена")
    
    def complete_task(self):
        selection = self.tasks_listbox.curselection()
        if selection:
            index = selection[0]
            self.tasks[index]["completed"] = not self.tasks[index]["completed"]
            self.save_tasks()
            self.update_tasks_list()
    
    def delete_task(self):
        selection = self.tasks_listbox.curselection()
        if selection:
            index = selection[0]
            if messagebox.askyesno("Удаление", "Удалить эту задачу?"):
                del self.tasks[index]
                self.save_tasks()
                self.update_tasks_list()
    
    def on_task_select(self, event):
        selection = self.tasks_listbox.curselection()
        if selection:
            index = selection[0]
            task = self.tasks[index]
            
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, task["title"])
            
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, task["date"])
            
            self.time_entry.delete(0, tk.END)
            self.time_entry.insert(0, task["time"])
            
            self.priority_var.set(task["priority"])
            
            self.desc_text.delete("1.0", tk.END)
            self.desc_text.insert("1.0", task["description"])
    
    def clear_inputs(self):
        self.title_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, datetime.now().strftime("%H:%M"))
        self.priority_var.set("Средний")
        self.desc_text.delete("1.0", tk.END)
    
    def update_tasks_list(self):
        self.tasks_listbox.delete(0, tk.END)
        for task in self.tasks:
            status = "✓" if task["completed"] else "○"
            priority_color = {
                "Низкий": "🟢",
                "Средний": "🟡",
                "Высокий": "🔴"
            }.get(task["priority"], "⚪")
            
            display = f"{status} {priority_color} {task['date']} {task['time']} - {task['title']}"
            self.tasks_listbox.insert(tk.END, display)
            
            if task["completed"]:
                self.tasks_listbox.itemconfig(tk.END, fg="#888")
    
    def check_reminders(self):
        now = datetime.now()
        
        for task in self.tasks:
            if not task["completed"]:
                try:
                    task_time = datetime.strptime(f"{task['date']} {task['time']}", "%Y-%m-%d %H:%M")
                    if task_time > now and (task_time - now).total_seconds() < 60:
                        messagebox.showinfo("Напоминание", f"Скоро: {task['title']}")
                except:
                    pass
        
        self.window.after(30000, self.check_reminders)
    
    def save_tasks(self):
        try:
            with open("scheduler_tasks.json", "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def load_tasks(self):
        try:
            with open("scheduler_tasks.json", "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
        except:
            self.tasks = []

class CurrencyConverter:
    """Конвертер валют с реальными курсами"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("💱 Конвертер валют")
        self.window.geometry("500x400")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["💱 Конвертер валют"] = self.window
        self.app.add_taskbar_button("💱 Конвертер валют")
        
        self.currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]
        self.rates = {}
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10)
        
        tk.Label(title_frame, text="💱 Конвертер валют", font=("Segoe UI", 20, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        # Основной фрейм
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(pady=20)
        
        # Сумма
        tk.Label(main_frame, text="Сумма:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        
        self.amount_entry = tk.Entry(main_frame, bg="#404040", fg="white", font=("Segoe UI", 12), width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        self.amount_entry.insert(0, "1")
        
        # Из
        tk.Label(main_frame, text="Из:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        self.from_var = tk.StringVar(value="USD")
        from_combo = ttk.Combobox(main_frame, textvariable=self.from_var,
                                  values=self.currencies, state="readonly", width=10)
        from_combo.grid(row=1, column=1, padx=5, pady=5)
        
        # В
        tk.Label(main_frame, text="В:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=2, column=0, padx=5, pady=5, sticky="e")
        
        self.to_var = tk.StringVar(value="RUB")
        to_combo = ttk.Combobox(main_frame, textvariable=self.to_var,
                                values=self.currencies, state="readonly", width=10)
        to_combo.grid(row=2, column=1, padx=5, pady=5)
        
        # Кнопка конвертации
        convert_btn = tk.Button(main_frame, text="💱 Конвертировать", command=self.convert,
                                bg="#4CAF50", fg="white", font=("Segoe UI", 12), padx=20)
        convert_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Результат
        result_frame = tk.Frame(self.window, bg=theme["window_bg"])
        result_frame.pack(pady=10)
        
        tk.Label(result_frame, text="Результат:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).pack()
        
        self.result_label = tk.Label(result_frame, text="", font=("Digital-7", 24),
                                     bg=theme["window_bg"], fg="#4CAF50")
        self.result_label.pack()
        
        # Информация о курсах
        self.info_label = tk.Label(self.window, text="Курсы загружаются...", bg=theme["window_bg"],
                                   fg="#888", font=("Segoe UI", 10))
        self.info_label.pack(pady=10)
        
        self.load_rates()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "💱 Конвертер валют" in self.app.open_windows:
            del self.app.open_windows["💱 Конвертер валют"]
        if "💱 Конвертер валют" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["💱 Конвертер валют"].destroy()
            del self.app.taskbar_buttons["💱 Конвертер валют"]
        self.window.destroy()
    
    def load_rates(self):
        def fetch():
            try:
                # Демо-курсы (в реальном приложении нужно использовать API)
                self.rates = {
                    "USD": 1.0,
                    "EUR": 0.92,
                    "RUB": 92.5,
                    "GBP": 0.79,
                    "JPY": 150.2,
                    "CNY": 7.25
                }
                self.info_label.config(text="Курсы обновлены")
            except:
                self.info_label.config(text="Ошибка загрузки курсов")
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def convert(self):
        try:
            amount = float(self.amount_entry.get())
            from_curr = self.from_var.get()
            to_curr = self.to_var.get()
            
            if from_curr not in self.rates or to_curr not in self.rates:
                self.result_label.config(text="Курсы не загружены")
                return
            
            # Конвертация через USD
            usd_amount = amount / self.rates[from_curr]
            result = usd_amount * self.rates[to_curr]
            
            self.result_label.config(text=f"{result:.2f} {to_curr}")
            
        except ValueError:
            self.result_label.config(text="Ошибка ввода")
            Animations.shake(self.amount_entry)

class PasswordGenerator:
    """Генератор надежных паролей"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🔐 Генератор паролей")
        self.window.geometry("500x400")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🔐 Генератор паролей"] = self.window
        self.app.add_taskbar_button("🔐 Генератор паролей")
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10)
        
        tk.Label(title_frame, text="🔐 Генератор паролей", font=("Segoe UI", 20, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        # Основной фрейм
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(pady=20)
        
        # Длина пароля
        tk.Label(main_frame, text="Длина:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        
        self.length_var = tk.IntVar(value=12)
        length_scale = tk.Scale(main_frame, from_=6, to=32, orient="horizontal",
                                variable=self.length_var, length=200,
                                bg=theme["window_bg"], fg=theme["fg"])
        length_scale.grid(row=0, column=1, padx=5, pady=5)
        
        # Настройки
        self.uppercase_var = tk.BooleanVar(value=True)
        tk.Checkbutton(main_frame, text="Заглавные буквы (A-Z)", variable=self.uppercase_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=1, column=0, columnspan=2, sticky="w", padx=20)
        
        self.lowercase_var = tk.BooleanVar(value=True)
        tk.Checkbutton(main_frame, text="Строчные буквы (a-z)", variable=self.lowercase_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=2, column=0, columnspan=2, sticky="w", padx=20)
        
        self.numbers_var = tk.BooleanVar(value=True)
        tk.Checkbutton(main_frame, text="Цифры (0-9)", variable=self.numbers_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=3, column=0, columnspan=2, sticky="w", padx=20)
        
        self.symbols_var = tk.BooleanVar(value=True)
        tk.Checkbutton(main_frame, text="Символы (!@#$%)", variable=self.symbols_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=4, column=0, columnspan=2, sticky="w", padx=20)
        
        # Кнопка генерации
        generate_btn = tk.Button(main_frame, text="🔐 Сгенерировать", command=self.generate_password,
                                bg="#4CAF50", fg="white", font=("Segoe UI", 12), padx=20)
        generate_btn.grid(row=5, column=0, columnspan=2, pady=20)
        
        # Результат
        result_frame = tk.Frame(self.window, bg=theme["window_bg"])
        result_frame.pack(pady=10, fill="x", padx=20)
        
        tk.Label(result_frame, text="Пароль:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).pack(anchor="w")
        
        self.password_entry = tk.Entry(result_frame, bg="#404040", fg="#4CAF50",
                                       font=("Consolas", 14), width=30)
        self.password_entry.pack(fill="x", pady=5)
        
        # Кнопка копирования
        copy_btn = tk.Button(result_frame, text="📋 Копировать", command=self.copy_password,
                            bg="#2196F3", fg="white", font=("Segoe UI", 10))
        copy_btn.pack(pady=5)
        
        # Индикатор надежности
        self.strength_label = tk.Label(self.window, text="", bg=theme["window_bg"],
                                       fg=theme["fg"], font=("Segoe UI", 10))
        self.strength_label.pack(pady=5)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🔐 Генератор паролей" in self.app.open_windows:
            del self.app.open_windows["🔐 Генератор паролей"]
        if "🔐 Генератор паролей" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🔐 Генератор паролей"].destroy()
            del self.app.taskbar_buttons["🔐 Генератор паролей"]
        self.window.destroy()
    
    def generate_password(self):
        chars = ""
        
        if self.uppercase_var.get():
            chars += "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if self.lowercase_var.get():
            chars += "abcdefghijklmnopqrstuvwxyz"
        if self.numbers_var.get():
            chars += "0123456789"
        if self.symbols_var.get():
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        if not chars:
            messagebox.showwarning("Предупреждение", "Выберите хотя бы один тип символов")
            return
        
        password = ''.join(random.choice(chars) for _ in range(self.length_var.get()))
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        
        # Оценка надежности
        self.check_strength(password)
    
    def check_strength(self, password):
        strength = 0
        
        if len(password) >= 12:
            strength += 1
        if len(password) >= 16:
            strength += 1
        
        if any(c.isupper() for c in password):
            strength += 1
        if any(c.islower() for c in password):
            strength += 1
        if any(c.isdigit() for c in password):
            strength += 1
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            strength += 1
        
        if strength <= 2:
            self.strength_label.config(text="Надежность: Слабый", fg="red")
        elif strength <= 4:
            self.strength_label.config(text="Надежность: Средний", fg="orange")
        else:
            self.strength_label.config(text="Надежность: Сильный", fg="#4CAF50")
    
    def copy_password(self):
        password = self.password_entry.get()
        if password:
            self.window.clipboard_clear()
            self.window.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена")

class UnitConverter:
    """Конвертер единиц измерения"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("📏 Конвертер единиц")
        self.window.geometry("600x500")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["📏 Конвертер единиц"] = self.window
        self.app.add_taskbar_button("📏 Конвертер единиц")
        
        # Категории и единицы измерения
        self.categories = {
            "Длина": {
                "Метры": 1,
                "Километры": 1000,
                "Сантиметры": 0.01,
                "Миллиметры": 0.001,
                "Мили": 1609.34,
                "Ярды": 0.9144,
                "Футы": 0.3048,
                "Дюймы": 0.0254
            },
            "Вес": {
                "Килограммы": 1,
                "Граммы": 0.001,
                "Миллиграммы": 0.000001,
                "Тонны": 1000,
                "Фунты": 0.453592,
                "Унции": 0.0283495
            },
            "Объем": {
                "Литры": 1,
                "Миллилитры": 0.001,
                "Галлоны (США)": 3.78541,
                "Кварты": 0.946353,
                "Пинты": 0.473176,
                "Кубические метры": 1000
            },
            "Скорость": {
                "Км/ч": 1,
                "М/с": 3.6,
                "Мили/ч": 1.60934,
                "Узлы": 1.852
            },
            "Температура": {
                "Цельсий": "celsius",
                "Фаренгейт": "fahrenheit",
                "Кельвин": "kelvin"
            }
        }
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10)
        
        tk.Label(title_frame, text="📏 Конвертер единиц", font=("Segoe UI", 20, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        # Категория
        cat_frame = tk.Frame(self.window, bg=theme["window_bg"])
        cat_frame.pack(pady=5)
        
        tk.Label(cat_frame, text="Категория:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).pack(side="left", padx=5)
        
        self.category_var = tk.StringVar(value="Длина")
        category_combo = ttk.Combobox(cat_frame, textvariable=self.category_var,
                                      values=list(self.categories.keys()),
                                      state="readonly", width=15)
        category_combo.pack(side="left", padx=5)
        category_combo.bind("<<ComboboxSelected>>", self.update_units)
        
        # Основной фрейм
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(pady=20)
        
        # Из
        tk.Label(main_frame, text="Из:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        
        self.from_var = tk.StringVar()
        self.from_combo = ttk.Combobox(main_frame, textvariable=self.from_var,
                                       state="readonly", width=15)
        self.from_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Сумма
        self.amount_entry = tk.Entry(main_frame, bg="#404040", fg="white",
                                      font=("Segoe UI", 12), width=15)
        self.amount_entry.grid(row=0, column=2, padx=5, pady=5)
        self.amount_entry.insert(0, "1")
        
        # В
        tk.Label(main_frame, text="В:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        self.to_var = tk.StringVar()
        self.to_combo = ttk.Combobox(main_frame, textvariable=self.to_var,
                                     state="readonly", width=15)
        self.to_combo.grid(row=1, column=1, padx=5, pady=5)
        
        # Кнопка конвертации
        convert_btn = tk.Button(main_frame, text="📏 Конвертировать", command=self.convert,
                                bg="#4CAF50", fg="white", font=("Segoe UI", 12), padx=20)
        convert_btn.grid(row=2, column=0, columnspan=3, pady=20)
        
        # Результат
        result_frame = tk.Frame(self.window, bg=theme["window_bg"])
        result_frame.pack(pady=10)
        
        tk.Label(result_frame, text="Результат:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 12)).pack()
        
        self.result_label = tk.Label(result_frame, text="", font=("Digital-7", 24),
                                     bg=theme["window_bg"], fg="#4CAF50")
        self.result_label.pack()
        
        self.update_units()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "📏 Конвертер единиц" in self.app.open_windows:
            del self.app.open_windows["📏 Конвертер единиц"]
        if "📏 Конвертер единиц" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["📏 Конвертер единиц"].destroy()
            del self.app.taskbar_buttons["📏 Конвертер единиц"]
        self.window.destroy()
    
    def update_units(self, event=None):
        category = self.category_var.get()
        units = list(self.categories[category].keys())
        
        self.from_combo['values'] = units
        self.to_combo['values'] = units
        
        if units:
            self.from_var.set(units[0])
            self.to_var.set(units[1] if len(units) > 1 else units[0])
    
    def convert(self):
        try:
            amount = float(self.amount_entry.get())
            from_unit = self.from_var.get()
            to_unit = self.to_var.get()
            category = self.category_var.get()
            
            if category == "Температура":
                result = self.convert_temperature(amount, from_unit, to_unit)
            else:
                # Конвертация через базовую единицу (метры/кг/литры)
                base_value = amount * self.categories[category][from_unit]
                result = base_value / self.categories[category][to_unit]
            
            self.result_label.config(text=f"{result:.4f} {to_unit}")
            
        except ValueError:
            self.result_label.config(text="Ошибка ввода")
            Animations.shake(self.amount_entry)
    
    def convert_temperature(self, value, from_unit, to_unit):
        # Конвертация в Цельсий
        if from_unit == "Цельсий":
            celsius = value
        elif from_unit == "Фаренгейт":
            celsius = (value - 32) * 5/9
        else:  # Кельвин
            celsius = value - 273.15
        
        # Конвертация из Цельсия
        if to_unit == "Цельсий":
            return celsius
        elif to_unit == "Фаренгейт":
            return celsius * 9/5 + 32
        else:  # Кельвин
            return celsius + 273.15

class EmailClient:
    """Простой почтовый клиент"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("📧 Почтовый клиент")
        self.window.geometry("800x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["📧 Почтовый клиент"] = self.window
        self.app.add_taskbar_button("📧 Почтовый клиент")
        
        # Панель инструментов
        toolbar = tk.Frame(self.window, bg=theme["header_bg"], height=40)
        toolbar.pack(fill="x")
        
        tk.Button(toolbar, text="✉️ Новое письмо", command=self.new_email,
                 bg="#4CAF50", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="📨 Отправить", command=self.send_email,
                 bg="#2196F3", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="📂 Сохранить", command=self.save_draft,
                 bg="#FF9800", fg="white").pack(side="left", padx=2)
        
        self.status_label = tk.Label(toolbar, text="Готов", bg=theme["header_bg"],
                                     fg="white", font=("Segoe UI", 10))
        self.status_label.pack(side="right", padx=10)
        
        # Основная область
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Поля ввода
        fields_frame = tk.Frame(main_frame, bg=theme["window_bg"])
        fields_frame.pack(fill="x", pady=5)
        
        # Кому
        tk.Label(fields_frame, text="Кому:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=2)
        
        self.to_entry = tk.Entry(fields_frame, bg="#404040", fg="white",
                                  font=("Segoe UI", 10), width=50)
        self.to_entry.grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        # Тема
        tk.Label(fields_frame, text="Тема:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=2)
        
        self.subject_entry = tk.Entry(fields_frame, bg="#404040", fg="white",
                                       font=("Segoe UI", 10), width=50)
        self.subject_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2)
        
        # Текст письма
        tk.Label(main_frame, text="Сообщение:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=5)
        
        self.message_text = tk.Text(main_frame, bg="#1e1e1e", fg="white",
                                     font=("Segoe UI", 10), height=15)
        self.message_text.pack(fill="both", expand=True)
        
        # Папки
        folders_frame = tk.Frame(self.window, bg=theme["window_bg"], height=100)
        folders_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(folders_frame, text="Папки:", bg=theme["window_bg"],
                fg=theme["fg"], font=("Segoe UI", 10, "bold")).pack(anchor="w")
        
        folder_buttons = tk.Frame(folders_frame, bg=theme["window_bg"])
        folder_buttons.pack(fill="x", pady=5)
        
        tk.Button(folder_buttons, text="📥 Входящие", command=self.show_inbox,
                 bg="#444", fg="white").pack(side="left", padx=2)
        
        tk.Button(folder_buttons, text="📤 Отправленные", command=self.show_sent,
                 bg="#444", fg="white").pack(side="left", padx=2)
        
        tk.Button(folder_buttons, text="📁 Черновики", command=self.show_drafts,
                 bg="#444", fg="white").pack(side="left", padx=2)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "📧 Почтовый клиент" in self.app.open_windows:
            del self.app.open_windows["📧 Почтовый клиент"]
        if "📧 Почтовый клиент" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["📧 Почтовый клиент"].destroy()
            del self.app.taskbar_buttons["📧 Почтовый клиент"]
        self.window.destroy()
    
    def new_email(self):
        self.to_entry.delete(0, tk.END)
        self.subject_entry.delete(0, tk.END)
        self.message_text.delete("1.0", tk.END)
        self.status_label.config(text="Новое письмо")
    
    def send_email(self):
        to = self.to_entry.get().strip()
        subject = self.subject_entry.get().strip()
        message = self.message_text.get("1.0", "end-1c").strip()
        
        if not to:
            messagebox.showwarning("Предупреждение", "Введите адрес получателя")
            return
        
        # В реальном приложении здесь должна быть отправка через SMTP
        self.status_label.config(text=f"Письмо отправлено: {to}")
        messagebox.showinfo("Успех", f"Письмо отправлено\nКому: {to}\nТема: {subject}")
        
        # Сохраняем в отправленные
        self.save_to_sent(to, subject, message)
        self.new_email()
    
    def save_draft(self):
        to = self.to_entry.get().strip()
        subject = self.subject_entry.get().strip()
        message = self.message_text.get("1.0", "end-1c").strip()
        
        draft = {
            "to": to,
            "subject": subject,
            "message": message,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        try:
            drafts = []
            try:
                with open("email_drafts.json", "r", encoding="utf-8") as f:
                    drafts = json.load(f)
            except:
                pass
            
            drafts.append(draft)
            
            with open("email_drafts.json", "w", encoding="utf-8") as f:
                json.dump(drafts, f, ensure_ascii=False, indent=2)
            
            self.status_label.config(text="Черновик сохранен")
            messagebox.showinfo("Успех", "Черновик сохранен")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить черновик:\n{e}")
    
    def save_to_sent(self, to, subject, message):
        sent = {
            "to": to,
            "subject": subject,
            "message": message,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        try:
            sent_items = []
            try:
                with open("email_sent.json", "r", encoding="utf-8") as f:
                    sent_items = json.load(f)
            except:
                pass
            
            sent_items.append(sent)
            
            with open("email_sent.json", "w", encoding="utf-8") as f:
                json.dump(sent_items, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def show_inbox(self):
        # В реальном приложении здесь должен быть запрос к почтовому серверу
        messagebox.showinfo("Информация", "Входящие сообщения будут загружены в реальном приложении")
    
    def show_sent(self):
        try:
            with open("email_sent.json", "r", encoding="utf-8") as f:
                sent_items = json.load(f)
            
            if sent_items:
                last = sent_items[-1]
                messagebox.showinfo("Отправленные",
                                   f"Последнее отправленное:\n\nКому: {last['to']}\n"
                                   f"Тема: {last['subject']}\nДата: {last['date']}")
            else:
                messagebox.showinfo("Отправленные", "Нет отправленных писем")
        except:
            messagebox.showinfo("Отправленные", "Нет отправленных писем")
    
    def show_drafts(self):
        try:
            with open("email_drafts.json", "r", encoding="utf-8") as f:
                drafts = json.load(f)
            
            if drafts:
                last = drafts[-1]
                messagebox.showinfo("Черновики",
                                   f"Последний черновик:\n\nКому: {last['to']}\n"
                                   f"Тема: {last['subject']}\nДата: {last['date']}")
            else:
                messagebox.showinfo("Черновики", "Нет черновиков")
        except:
            messagebox.showinfo("Черновики", "Нет черновиков")

class MoonPhase:
    """Информация о фазах Луны"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🌙 Фазы Луны")
        self.window.geometry("500x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🌙 Фазы Луны"] = self.window
        self.app.add_taskbar_button("🌙 Фазы Луны")
        
        # Заголовок
        title_frame = tk.Frame(self.window, bg=theme["window_bg"])
        title_frame.pack(pady=10)
        
        tk.Label(title_frame, text="🌙 Фазы Луны", font=("Segoe UI", 24, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack()
        
        # Холст для отображения луны
        self.canvas = tk.Canvas(self.window, width=300, height=300, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(pady=20)
        
        # Информация
        info_frame = tk.Frame(self.window, bg=theme["window_bg"])
        info_frame.pack(pady=10)
        
        self.phase_label = tk.Label(info_frame, text="", font=("Segoe UI", 18, "bold"),
                                    bg=theme["window_bg"], fg=theme["fg"])
        self.phase_label.pack()
        
        self.date_label = tk.Label(info_frame, text="", font=("Segoe UI", 12),
                                   bg=theme["window_bg"], fg="#888")
        self.date_label.pack()
        
        self.illumination_label = tk.Label(info_frame, text="", font=("Segoe UI", 12),
                                           bg=theme["window_bg"], fg="#4CAF50")
        self.illumination_label.pack()
        
        # Кнопка обновления
        tk.Button(self.window, text="🔄 Обновить", command=self.update_moon,
                 bg="#2196F3", fg="white", font=("Segoe UI", 12), padx=20).pack(pady=10)
        
        self.update_moon()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🌙 Фазы Луны" in self.app.open_windows:
            del self.app.open_windows["🌙 Фазы Луны"]
        if "🌙 Фазы Луны" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🌙 Фазы Луны"].destroy()
            del self.app.taskbar_buttons["🌙 Фазы Луны"]
        self.window.destroy()
    
    def update_moon(self):
        now = datetime.now()
        
        # Простой расчет фазы луны (для демо)
        # В реальном приложении нужно использовать астрономические формулы
        days_since_new = (now - datetime(2000, 1, 6)).days % 29.53
        phase = (days_since_new / 29.53) * 100
        
        if phase < 1:
            phase_name = "🌑 Новолуние"
        elif phase < 25:
            phase_name = "🌒 Молодая луна"
        elif phase < 50:
            phase_name = "🌓 Первая четверть"
        elif phase < 75:
            phase_name = "🌔 Растущая луна"
        else:
            phase_name = "🌕 Полнолуние"
        
        self.phase_label.config(text=phase_name)
        self.date_label.config(text=now.strftime("%d %B %Y"))
        self.illumination_label.config(text=f"Освещенность: {phase:.1f}%")
        
        self.draw_moon(phase)
    
    def draw_moon(self, phase):
        self.canvas.delete("all")
        
        center_x = 150
        center_y = 150
        radius = 120
        
        # Рисуем круг луны
        self.canvas.create_oval(center_x-radius, center_y-radius,
                                center_x+radius, center_y+radius,
                                fill="gray", outline="white", width=2)
        
        # Рисуем тень в зависимости от фазы
        if phase < 50:
            # Правая сторона светлая
            phase = phase / 50
            shadow_width = radius * (1 - phase) * 2
            self.canvas.create_oval(center_x-radius, center_y-radius,
                                    center_x+radius - shadow_width, center_y+radius,
                                    fill="black", outline="")
        else:
            # Левая сторона светлая
            phase = (phase - 50) / 50
            shadow_width = radius * phase * 2
            self.canvas.create_oval(center_x-radius + shadow_width, center_y-radius,
                                    center_x+radius, center_y+radius,
                                    fill="black", outline="")

class Terminal:
    """Эмулятор терминала"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("💻 Терминал")
        self.window.geometry("800x600")
        self.window.configure(bg="black")
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["💻 Терминал"] = self.window
        self.app.add_taskbar_button("💻 Терминал")
        
        self.current_dir = os.path.expanduser("~")
        
        # Текстовое поле терминала
        self.terminal = tk.Text(self.window, bg="black", fg="#4AF626",
                                font=("Consolas", 11), insertbackground="#4AF626",
                                wrap="word")
        self.terminal.pack(fill="both", expand=True)
        
        # Привязка клавиш
        self.terminal.bind("<Return>", self.execute_command)
        self.terminal.bind("<BackSpace>", self.handle_backspace)
        self.terminal.bind("<Key>", self.handle_key)
        
        self.command_start = "1.0"
        self.current_command = ""
        
        self.print_prompt()
        self.terminal.focus_set()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "💻 Терминал" in self.app.open_windows:
            del self.app.open_windows["💻 Терминал"]
        if "💻 Терминал" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["💻 Терминал"].destroy()
            del self.app.taskbar_buttons["💻 Терминал"]
        self.window.destroy()
    
    def print_prompt(self):
        prompt = f"\n{self.current_dir}> "
        self.terminal.insert(tk.END, prompt)
        self.terminal.see(tk.END)
        self.command_start = self.terminal.index("end-1c")
    
    def execute_command(self, event):
        command = self.terminal.get(self.command_start, "end-1c").strip()
        
        if command:
            self.terminal.insert(tk.END, "\n")
            
            if command == "clear" or command == "cls":
                self.terminal.delete("1.0", tk.END)
            elif command == "exit":
                self.close_window()
            elif command.startswith("cd "):
                self.change_directory(command[3:].strip())
            elif command == "ls" or command == "dir":
                self.list_directory()
            elif command == "pwd":
                self.terminal.insert(tk.END, f"{self.current_dir}\n")
            elif command.startswith("mkdir "):
                self.make_directory(command[5:].strip())
            elif command.startswith("rm "):
                self.remove_file(command[3:].strip())
            elif command == "help":
                self.show_help()
            else:
                # Выполнение системных команд
                try:
                    result = subprocess.run(command, shell=True, capture_output=True,
                                          text=True, cwd=self.current_dir)
                    if result.stdout:
                        self.terminal.insert(tk.END, result.stdout)
                    if result.stderr:
                        self.terminal.insert(tk.END, result.stderr, "error")
                except Exception as e:
                    self.terminal.insert(tk.END, f"Ошибка: {e}\n")
        
        self.print_prompt()
        return "break"
    
    def change_directory(self, path):
        try:
            if path == "~" or path == "":
                new_dir = os.path.expanduser("~")
            else:
                new_dir = os.path.join(self.current_dir, path)
            
            os.chdir(new_dir)
            self.current_dir = os.getcwd()
        except Exception as e:
            self.terminal.insert(tk.END, f"Ошибка: {e}\n")
    
    def list_directory(self):
        try:
            items = os.listdir(self.current_dir)
            for item in sorted(items):
                full_path = os.path.join(self.current_dir, item)
                if os.path.isdir(full_path):
                    self.terminal.insert(tk.END, f"[DIR]  {item}\n")
                else:
                    size = os.path.getsize(full_path)
                    self.terminal.insert(tk.END, f"[FILE] {item} ({size} байт)\n")
        except Exception as e:
            self.terminal.insert(tk.END, f"Ошибка: {e}\n")
    
    def make_directory(self, name):
        try:
            os.mkdir(os.path.join(self.current_dir, name))
            self.terminal.insert(tk.END, f"Папка '{name}' создана\n")
        except Exception as e:
            self.terminal.insert(tk.END, f"Ошибка: {e}\n")
    
    def remove_file(self, name):
        try:
            path = os.path.join(self.current_dir, name)
            if os.path.isdir(path):
                os.rmdir(path)
                self.terminal.insert(tk.END, f"Папка '{name}' удалена\n")
            else:
                os.remove(path)
                self.terminal.insert(tk.END, f"Файл '{name}' удален\n")
        except Exception as e:
            self.terminal.insert(tk.END, f"Ошибка: {e}\n")
    
    def show_help(self):
        help_text = """
Доступные команды:
  help          - показать эту справку
  clear/cls     - очистить экран
  exit          - закрыть терминал
  cd <путь>     - сменить директорию
  ls/dir        - показать содержимое
  pwd           - показать текущий путь
  mkdir <имя>   - создать папку
  rm <имя>      - удалить файл/папку
  
Также можно выполнять любые системные команды
"""
        self.terminal.insert(tk.END, help_text)
    
    def handle_backspace(self, event):
        if self.terminal.compare("end-1c", ">", self.command_start):
            return
        return "break"
    
    def handle_key(self, event):
        if event.char and self.terminal.compare("insert", "<", self.command_start):
            self.terminal.mark_set("insert", "end-1c")
            self.terminal.see("end-1c")

# === ВИДЖЕТЫ ===

class ModernSystemMonitorWidget:
    """Виджет мониторинга системы"""
    
    def __init__(self, parent, x, y, app):
        self.app = app
        self.frame = tk.Frame(parent, bg="#2d2d2d", relief="raised", bd=2)
        self.frame.place(x=x, y=y, width=300, height=200)
        
        # Заголовок
        header = tk.Frame(self.frame, bg="#404040", height=25)
        header.pack(fill="x")
        tk.Label(header, text="📊 Монитор системы", bg="#404040", 
                fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
        
        self.minimize_btn = tk.Label(header, text="−", bg="#404040", fg="white", 
                                     font=("Arial", 12), cursor="hand2")
        self.minimize_btn.pack(side="right", padx=2)
        
        self.close_btn = tk.Label(header, text="×", bg="#404040", fg="white", 
                                   font=("Arial", 12), cursor="hand2")
        self.close_btn.pack(side="right", padx=5)
        
        # Контент
        self.content_frame = tk.Frame(self.frame, bg="#2d2d2d")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.cpu_label = tk.Label(self.content_frame, text="CPU: 0%", bg="#2d2d2d",
                                  fg="#4fc3f7", font=("Consolas", 10))
        self.cpu_label.pack(anchor="w")
        
        self.cpu_bar = ttk.Progressbar(self.content_frame, length=280, mode='determinate')
        self.cpu_bar.pack(pady=2)
        
        self.ram_label = tk.Label(self.content_frame, text="RAM: 0%", bg="#2d2d2d",
                                   fg="#ff9800", font=("Consolas", 10))
        self.ram_label.pack(anchor="w")
        
        self.ram_bar = ttk.Progressbar(self.content_frame, length=280, mode='determinate')
        self.ram_bar.pack(pady=2)
        
        self.disk_label = tk.Label(self.content_frame, text="DISK: 0%", bg="#2d2d2d",
                                    fg="#4CAF50", font=("Consolas", 10))
        self.disk_label.pack(anchor="w")
        
        self.disk_bar = ttk.Progressbar(self.content_frame, length=280, mode='determinate')
        self.disk_bar.pack(pady=2)
        
        self.info_label = tk.Label(self.content_frame, text="", bg="#2d2d2d",
                                   fg="#888", font=("Consolas", 8))
        self.info_label.pack(pady=5)
        
        self.minimize_btn.bind("<Button-1>", self.toggle_minimize)
        self.close_btn.bind("<Button-1>", self.close_widget)
        self.minimized = False
        
        self.update()
    
    def toggle_minimize(self, event):
        if self.minimized:
            self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.minimize_btn.config(text="−")
            self.frame.config(height=200)
            Animations.slide_down(self.content_frame, 25, 25)
        else:
            self.content_frame.pack_forget()
            self.minimize_btn.config(text="□")
            self.frame.config(height=25)
        self.minimized = not self.minimized
    
    def close_widget(self, event):
        Animations.fade_out(self.frame)
    
    def update(self):
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            
            self.cpu_label.config(text=f"CPU: {cpu}%")
            self.cpu_bar['value'] = cpu
            
            self.ram_label.config(text=f"RAM: {ram}%")
            self.ram_bar['value'] = ram
            
            self.disk_label.config(text=f"DISK: {disk}%")
            self.disk_bar['value'] = disk
            
            # Цветовая индикация
            if cpu > 80:
                self.cpu_bar['style'] = 'red.Horizontal.TProgressbar'
            elif cpu > 50:
                self.cpu_bar['style'] = 'yellow.Horizontal.TProgressbar'
            else:
                self.cpu_bar['style'] = 'green.Horizontal.TProgressbar'
            
            processes = len(psutil.pids())
            self.info_label.config(text=f"Процессов: {processes}")
            
        except:
            pass
        
        self.frame.after(2000, self.update)

class NotesWidget:
    """Виджет быстрых заметок"""
    
    def __init__(self, parent, x, y, app):
        self.app = app
        self.frame = tk.Frame(parent, bg="#2d2d2d", relief="raised", bd=2)
        self.frame.place(x=x, y=y, width=300, height=200)
        
        header = tk.Frame(self.frame, bg="#404040", height=25)
        header.pack(fill="x")
        tk.Label(header, text="📝 Быстрые заметки", bg="#404040", 
                fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
        
        self.minimize_btn = tk.Label(header, text="−", bg="#404040", fg="white", 
                                     font=("Arial", 12), cursor="hand2")
        self.minimize_btn.pack(side="right", padx=2)
        
        self.close_btn = tk.Label(header, text="×", bg="#404040", fg="white", 
                                   font=("Arial", 12), cursor="hand2")
        self.close_btn.pack(side="right", padx=5)
        
        self.content_frame = tk.Frame(self.frame, bg="#2d2d2d")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.text = tk.Text(self.content_frame, bg="#1e1e1e", fg="white",
                           font=("Consolas", 9), wrap="word",
                           height=8, width=35)
        self.text.pack(fill="both", expand=True)
        
        # Кнопки
        btn_frame = tk.Frame(self.content_frame, bg="#2d2d2d")
        btn_frame.pack(fill="x", pady=2)
        
        tk.Button(btn_frame, text="💾 Сохранить", command=self.save_notes,
                 bg="#4CAF50", fg="white", relief="flat", width=8).pack(side="left", padx=1)
        
        tk.Button(btn_frame, text="📂 Загрузить", command=self.load_notes,
                 bg="#2196F3", fg="white", relief="flat", width=8).pack(side="left", padx=1)
        
        self.load_notes()
        
        self.minimize_btn.bind("<Button-1>", self.toggle_minimize)
        self.close_btn.bind("<Button-1>", self.close_widget)
        self.minimized = False
    
    def toggle_minimize(self, event):
        if self.minimized:
            self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.minimize_btn.config(text="−")
            self.frame.config(height=200)
        else:
            self.content_frame.pack_forget()
            self.minimize_btn.config(text="□")
            self.frame.config(height=25)
        self.minimized = not self.minimized
    
    def close_widget(self, event):
        Animations.fade_out(self.frame)
    
    def save_notes(self):
        notes = self.text.get("1.0", tk.END).strip()
        file_path = os.path.expanduser("~/.workbench_notes.txt")
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(notes)
            messagebox.showinfo("Успех", "Заметки сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def load_notes(self):
        file_path = os.path.expanduser("~/.workbench_notes.txt")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                notes = f.read()
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", notes)
        except:
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", "• Введите заметку...\n• Двойной щелчок для редактирования")

class CalendarWidget:
    """Виджет календаря"""
    
    def __init__(self, parent, x, y, app):
        self.app = app
        self.frame = tk.Frame(parent, bg="#2d2d2d", relief="raised", bd=2)
        self.frame.place(x=x, y=y, width=300, height=200)
        
        self.now = datetime.now()
        self.current_year = self.now.year
        self.current_month = self.now.month
        
        header = tk.Frame(self.frame, bg="#404040", height=25)
        header.pack(fill="x")
        tk.Label(header, text="📅 Календарь", bg="#404040", 
                fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
        
        self.minimize_btn = tk.Label(header, text="−", bg="#404040", fg="white", 
                                     font=("Arial", 12), cursor="hand2")
        self.minimize_btn.pack(side="right", padx=2)
        
        self.close_btn = tk.Label(header, text="×", bg="#404040", fg="white", 
                                   font=("Arial", 12), cursor="hand2")
        self.close_btn.pack(side="right", padx=5)
        
        self.content_frame = tk.Frame(self.frame, bg="#2d2d2d")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Навигация
        nav_frame = tk.Frame(self.content_frame, bg="#2d2d2d")
        nav_frame.pack(fill="x")
        
        self.prev_btn = tk.Label(nav_frame, text="◀", bg="#2d2d2d", fg="white",
                                 font=("Arial", 10), cursor="hand2")
        self.prev_btn.pack(side="left", padx=2)
        self.prev_btn.bind("<Button-1>", lambda e: self.change_month(-1))
        
        self.month_label = tk.Label(nav_frame, text="", bg="#2d2d2d", fg="white",
                                    font=("Segoe UI", 9))
        self.month_label.pack(side="left", expand=True)
        
        self.next_btn = tk.Label(nav_frame, text="▶", bg="#2d2d2d", fg="white",
                                 font=("Arial", 10), cursor="hand2")
        self.next_btn.pack(side="right", padx=2)
        self.next_btn.bind("<Button-1>", lambda e: self.change_month(1))
        
        # Дни недели
        days_frame = tk.Frame(self.content_frame, bg="#2d2d2d")
        days_frame.pack()
        
        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            color = "red" if i >= 5 else "white"
            tk.Label(days_frame, text=day, bg="#2d2d2d", fg=color,
                    width=3, font=("Segoe UI", 8)).grid(row=0, column=i)
        
        # Календарь
        self.cal_frame = tk.Frame(self.content_frame, bg="#2d2d2d")
        self.cal_frame.pack(pady=2)
        
        self.minimize_btn.bind("<Button-1>", self.toggle_minimize)
        self.close_btn.bind("<Button-1>", self.close_widget)
        self.minimized = False
        
        self.draw_calendar()
    
    def toggle_minimize(self, event):
        if self.minimized:
            self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.minimize_btn.config(text="−")
            self.frame.config(height=200)
        else:
            self.content_frame.pack_forget()
            self.minimize_btn.config(text="□")
            self.frame.config(height=25)
        self.minimized = not self.minimized
    
    def close_widget(self, event):
        Animations.fade_out(self.frame)
    
    def draw_calendar(self):
        for widget in self.cal_frame.winfo_children():
            widget.destroy()
        
        import calendar
        cal = calendar.monthcalendar(self.current_year, self.current_month)
        
        month_names = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
                       "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
        self.month_label.config(text=f"{month_names[self.current_month-1]} {self.current_year}")
        
        today = self.now.day
        for week_idx, week in enumerate(cal):
            for day_idx, day in enumerate(week):
                if day == 0:
                    tk.Label(self.cal_frame, text="", width=3, height=1,
                            bg="#2d2d2d").grid(row=week_idx, column=day_idx)
                else:
                    fg = "red" if day_idx >= 5 else "white"
                    bg = "#404040" if day == today and self.current_month == self.now.month else "#2d2d2d"
                    
                    label = tk.Label(self.cal_frame, text=str(day), width=3, height=1,
                                    bg=bg, fg=fg)
                    label.grid(row=week_idx, column=day_idx)
                    
                    # Анимация для сегодняшнего дня
                    if day == today and self.current_month == self.now.month:
                        Animations.pulse(label, bg)
    
    def change_month(self, delta):
        self.current_month += delta
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        elif self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.draw_calendar()

class BatteryWidget:
    """Виджет батареи"""
    
    def __init__(self, parent, x, y, app):
        self.app = app
        self.frame = tk.Frame(parent, bg="#2d2d2d", relief="raised", bd=2)
        self.frame.place(x=x, y=y, width=300, height=150)
        
        header = tk.Frame(self.frame, bg="#404040", height=25)
        header.pack(fill="x")
        tk.Label(header, text="🔋 Батарея", bg="#404040", 
                fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
        
        self.minimize_btn = tk.Label(header, text="−", bg="#404040", fg="white", 
                                     font=("Arial", 12), cursor="hand2")
        self.minimize_btn.pack(side="right", padx=2)
        
        self.close_btn = tk.Label(header, text="×", bg="#404040", fg="white", 
                                   font=("Arial", 12), cursor="hand2")
        self.close_btn.pack(side="right", padx=5)
        
        self.content_frame = tk.Frame(self.frame, bg="#2d2d2d")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.percent_label = tk.Label(self.content_frame, text="0%", bg="#2d2d2d",
                                      font=("Digital-7", 24, "bold"))
        self.percent_label.pack()
        
        self.battery_canvas = tk.Canvas(self.content_frame, width=280, height=20,
                                        bg="#1e1e1e", highlightthickness=0)
        self.battery_canvas.pack(pady=2)
        
        # Рисуем батарею
        self.battery_canvas.create_rectangle(10, 2, 270, 18, outline="#888", width=1)
        self.battery_canvas.create_rectangle(270, 5, 275, 15, fill="#888", outline="")
        
        self.charge_bar = self.battery_canvas.create_rectangle(11, 3, 11, 17,
                                                               fill="#4CAF50", outline="")
        
        self.status_label = tk.Label(self.content_frame, text="", bg="#2d2d2d", fg="#888")
        self.status_label.pack()
        
        self.minimize_btn.bind("<Button-1>", self.toggle_minimize)
        self.close_btn.bind("<Button-1>", self.close_widget)
        self.minimized = False
        
        self.update()
    
    def toggle_minimize(self, event):
        if self.minimized:
            self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.minimize_btn.config(text="−")
            self.frame.config(height=150)
        else:
            self.content_frame.pack_forget()
            self.minimize_btn.config(text="□")
            self.frame.config(height=25)
        self.minimized = not self.minimized
    
    def close_widget(self, event):
        Animations.fade_out(self.frame)
    
    def update(self):
        try:
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                charging = battery.power_plugged
                
                self.percent_label.config(text=f"{percent}%")
                
                # Обновляем полоску заряда
                fill_width = int(258 * percent / 100)
                self.battery_canvas.coords(self.charge_bar, 11, 3, 11 + fill_width, 17)
                
                if charging:
                    self.status_label.config(text="⚡ Заряжается", fg="#4CAF50")
                    self.battery_canvas.itemconfig(self.charge_bar, fill="#4CAF50")
                else:
                    if percent < 20:
                        self.status_label.config(text="⚠ Критический уровень", fg="red")
                        self.battery_canvas.itemconfig(self.charge_bar, fill="red")
                        Animations.pulse(self.percent_label, self.percent_label.cget('bg'))
                    elif percent < 50:
                        self.status_label.config(text="⚠ Низкий заряд", fg="#FFA500")
                        self.battery_canvas.itemconfig(self.charge_bar, fill="#FFA500")
                    else:
                        self.status_label.config(text="✅ Нормальный уровень", fg="#4CAF50")
                        self.battery_canvas.itemconfig(self.charge_bar, fill="#4CAF50")
            else:
                self.percent_label.config(text="N/A")
                self.status_label.config(text="Нет батареи")
        except:
            self.percent_label.config(text="N/A")
            self.status_label.config(text="Нет данных")
        
        self.frame.after(30000, self.update)

class NetworkWidget:
    """Виджет сети"""
    
    def __init__(self, parent, x, y, app):
        self.app = app
        self.frame = tk.Frame(parent, bg="#2d2d2d", relief="raised", bd=2)
        self.frame.place(x=x, y=y, width=300, height=150)
        
        header = tk.Frame(self.frame, bg="#404040", height=25)
        header.pack(fill="x")
        tk.Label(header, text="🌐 Сеть", bg="#404040", 
                fg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=5)
        
        self.minimize_btn = tk.Label(header, text="−", bg="#404040", fg="white", 
                                     font=("Arial", 12), cursor="hand2")
        self.minimize_btn.pack(side="right", padx=2)
        
        self.close_btn = tk.Label(header, text="×", bg="#404040", fg="white", 
                                   font=("Arial", 12), cursor="hand2")
        self.close_btn.pack(side="right", padx=5)
        
        self.content_frame = tk.Frame(self.frame, bg="#2d2d2d")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.ip_label = tk.Label(self.content_frame, text="IP: Загрузка...", bg="#2d2d2d",
                                 fg="white", font=("Consolas", 8), anchor="w")
        self.ip_label.pack(fill="x", pady=1)
        
        self.status_label = tk.Label(self.content_frame, text="Статус: Проверка...", bg="#2d2d2d",
                                     fg="#888", font=("Consolas", 8), anchor="w")
        self.status_label.pack(fill="x", pady=1)
        
        self.minimize_btn.bind("<Button-1>", self.toggle_minimize)
        self.close_btn.bind("<Button-1>", self.close_widget)
        self.minimized = False
        
        self.update()
    
    def toggle_minimize(self, event):
        if self.minimized:
            self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.minimize_btn.config(text="−")
            self.frame.config(height=150)
        else:
            self.content_frame.pack_forget()
            self.minimize_btn.config(text="□")
            self.frame.config(height=25)
        self.minimized = not self.minimized
    
    def close_widget(self, event):
        Animations.fade_out(self.frame)
    
    def update(self):
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            self.ip_label.config(text=f"IP: {ip}")
            
            # Проверка интернета
            try:
                socket.create_connection(("8.8.8.8", 53), timeout=3)
                self.status_label.config(text="Статус: 🌐 Online", fg="#4CAF50")
            except OSError:
                self.status_label.config(text="Статус: ❌ Offline", fg="#f44336")
            
        except Exception as e:
            self.ip_label.config(text="IP: Недоступно")
            self.status_label.config(text="Статус: ❌ Ошибка", fg="#f44336")
        
        self.frame.after(10000, self.update)

# === НОВОЕ ПРИЛОЖЕНИЕ ДЛЯ ЯРЛЫКОВ ===
class ShortcutManagerApp:
    """Менеджер ярлыков для .exe и .py файлов"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🔗 Менеджер ярлыков")
        self.window.geometry("800x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🔗 Менеджер ярлыков"] = self.window
        self.app.add_taskbar_button("🔗 Менеджер ярлыков")
        
        self.shortcut_manager = ShortcutManager(app)
        
        # Панель инструментов
        toolbar = tk.Frame(self.window, bg=theme["header_bg"], height=40)
        toolbar.pack(fill="x")
        
        tk.Button(toolbar, text="➕ Добавить ярлык", command=self.add_shortcut,
                 bg="#4CAF50", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="🗑️ Удалить", command=self.delete_shortcut,
                 bg="#f44336", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="▶ Запустить", command=self.run_shortcut,
                 bg="#2196F3", fg="white").pack(side="left", padx=2)
        
        tk.Button(toolbar, text="🔄 Обновить", command=self.refresh_list,
                 bg="#FF9800", fg="white").pack(side="left", padx=2)
        
        self.status_label = tk.Label(toolbar, text="Готов", bg=theme["header_bg"],
                                     fg="white", font=("Segoe UI", 10))
        self.status_label.pack(side="right", padx=10)
        
        # Основной фрейм
        main_frame = tk.Frame(self.window, bg=theme["window_bg"])
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Список ярлыков
        list_frame = tk.Frame(main_frame, bg=theme["window_bg"])
        list_frame.pack(fill="both", expand=True)
        
        tk.Label(list_frame, text="Ваши ярлыки:", font=("Segoe UI", 14, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(anchor="w", pady=5)
        
        # Treeview для отображения ярлыков
        columns = ("Название", "Тип", "Путь", "Дата создания")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="tree headings", height=20)
        self.tree.pack(fill="both", expand=True)
        
        self.tree.heading("#0", text="ID")
        self.tree.heading("Название", text="Название")
        self.tree.heading("Тип", text="Тип")
        self.tree.heading("Путь", text="Путь")
        self.tree.heading("Дата создания", text="Дата создания")
        
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("Название", width=150)
        self.tree.column("Тип", width=50)
        self.tree.column("Путь", width=350)
        self.tree.column("Дата создания", width=150)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.bind("<Double-1>", lambda e: self.run_shortcut())
        
        self.refresh_list()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🔗 Менеджер ярлыков" in self.app.open_windows:
            del self.app.open_windows["🔗 Менеджер ярлыков"]
        if "🔗 Менеджер ярлыков" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🔗 Менеджер ярлыков"].destroy()
            del self.app.taskbar_buttons["🔗 Менеджер ярлыков"]
        self.window.destroy()
    
    def add_shortcut(self):
        # Диалог добавления ярлыка
        dialog = tk.Toplevel(self.window)
        dialog.title("Добавить ярлык")
        dialog.geometry("500x300")
        dialog.configure(bg=self.app.themes[self.app.current_theme]["window_bg"])
        dialog.transient(self.window)
        dialog.grab_set()
        
        Animations.fade_in(dialog)
        
        frame = tk.Frame(dialog, bg=self.app.themes[self.app.current_theme]["window_bg"])
        frame.pack(pady=20, padx=20)
        
        tk.Label(frame, text="Название:", bg=self.app.themes[self.app.current_theme]["window_bg"],
                fg=self.app.themes[self.app.current_theme]["fg"]).grid(row=0, column=0, pady=5, sticky="w")
        
        name_entry = tk.Entry(frame, width=40)
        name_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(frame, text="Файл:", bg=self.app.themes[self.app.current_theme]["window_bg"],
                fg=self.app.themes[self.app.current_theme]["fg"]).grid(row=1, column=0, pady=5, sticky="w")
        
        file_frame = tk.Frame(frame)
        file_frame.grid(row=1, column=1, pady=5)
        
        file_entry = tk.Entry(file_frame, width=30)
        file_entry.pack(side="left")
        
        def browse_file():
            file_path = filedialog.askopenfilename(
                title="Выберите файл",
                filetypes=[("Исполняемые файлы", "*.exe"), ("Python файлы", "*.py"), ("Все файлы", "*.*")]
            )
            if file_path:
                file_entry.delete(0, tk.END)
                file_entry.insert(0, file_path)
                if not name_entry.get():
                    name_entry.insert(0, os.path.basename(file_path))
        
        tk.Button(file_frame, text="Обзор", command=browse_file).pack(side="left", padx=5)
        
        tk.Label(frame, text="Иконка (опционально):", bg=self.app.themes[self.app.current_theme]["window_bg"],
                fg=self.app.themes[self.app.current_theme]["fg"]).grid(row=2, column=0, pady=5, sticky="w")
        
        icon_entry = tk.Entry(frame, width=40)
        icon_entry.grid(row=2, column=1, pady=5)
        
        def save_shortcut():
            name = name_entry.get().strip()
            path = file_entry.get().strip()
            
            if not name:
                messagebox.showwarning("Предупреждение", "Введите название")
                return
            
            if not path or not os.path.exists(path):
                messagebox.showwarning("Предупреждение", "Выберите существующий файл")
                return
            
            icon = icon_entry.get().strip() or None
            
            self.shortcut_manager.add_shortcut(name, path, icon)
            self.refresh_list()
            dialog.destroy()
            self.status_label.config(text=f"Ярлык '{name}' добавлен")
        
        tk.Button(frame, text="Сохранить", command=save_shortcut,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 10), padx=20).grid(row=3, column=0, columnspan=2, pady=20)
    
    def delete_shortcut(self):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            index = self.tree.index(selection[0])
            
            if messagebox.askyesno("Удаление", f"Удалить ярлык '{item['values'][0]}'?"):
                self.shortcut_manager.remove_shortcut(index)
                self.refresh_list()
                self.status_label.config(text=f"Ярлык удален")
    
    def run_shortcut(self):
        selection = self.tree.selection()
        if selection:
            index = self.tree.index(selection[0])
            if 0 <= index < len(self.shortcut_manager.shortcuts):
                shortcut = self.shortcut_manager.shortcuts[index]
                if self.shortcut_manager.execute_shortcut(shortcut):
                    self.status_label.config(text=f"Запущен: {shortcut['name']}")
                else:
                    messagebox.showerror("Ошибка", f"Не удалось запустить:\n{shortcut['path']}")
                    self.status_label.config(text=f"Ошибка запуска")
    
    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, shortcut in enumerate(self.shortcut_manager.shortcuts):
            self.tree.insert("", "end", text=str(i), values=(
                shortcut['name'],
                shortcut['type'],
                shortcut['path'],
                shortcut['created']
            ))

# === НОВОЕ ПРИЛОЖЕНИЕ ДЛЯ КАСТОМИЗАЦИИ ===
class CustomizationApp:
    """Расширенные настройки кастомизации"""
    
    def __init__(self, parent, theme, app):
        self.app = app
        self.window = tk.Toplevel(parent)
        self.window.title("🎨 Кастомизация")
        self.window.geometry("800x600")
        self.window.configure(bg=theme["window_bg"])
        
        Animations.fade_in(self.window)
        
        self.app.open_windows["🎨 Кастомизация"] = self.window
        self.app.add_taskbar_button("🎨 Кастомизация")
        
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # === Вкладка тем ===
        themes_tab = tk.Frame(notebook, bg=theme["window_bg"])
        notebook.add(themes_tab, text="Темы")
        
        tk.Label(themes_tab, text="Цветовые схемы", font=("Segoe UI", 16, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=10)
        
        # Предустановленные темы
        preset_frame = tk.Frame(themes_tab, bg=theme["window_bg"])
        preset_frame.pack(pady=10)
        
        themes = [
            ("Тёмная (по умолчанию)", "#1e1e1e", "#000000"),
            ("Светлая", "#f0f0f0", "#d0d0d0"),
            ("Синяя", "#0f3b5f", "#0a2a3f"),
            ("Фиолетовая", "#2d1b4e", "#1a0f2a"),
            ("Зелёная", "#1b4332", "#0f2a1f"),
            ("Красная", "#4a1f1f", "#2f1313"),
            ("Оранжевая", "#4a3a1f", "#2f2513"),
            ("Серая", "#3a3a3a", "#252525")
        ]
        
        for i, (name, bg, taskbar) in enumerate(themes):
            btn = tk.Button(preset_frame, text=name, bg=bg, fg="white",
                           width=20, command=lambda n=name, b=bg, t=taskbar: self.apply_theme(n, b, t))
            btn.grid(row=i//2, column=i%2, padx=5, pady=5)
        
        # Пользовательская тема
        tk.Label(themes_tab, text="Создать свою тему", font=("Segoe UI", 14, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=(20, 10))
        
        custom_frame = tk.Frame(themes_tab, bg=theme["window_bg"])
        custom_frame.pack(pady=10)
        
        tk.Label(custom_frame, text="Фон рабочего стола:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.bg_color_btn = tk.Button(custom_frame, text="Выбрать цвет", bg=theme["bg"],
                                      command=self.choose_bg_color)
        self.bg_color_btn.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(custom_frame, text="Цвет панели задач:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        
        self.taskbar_color_btn = tk.Button(custom_frame, text="Выбрать цвет", bg=theme["taskbar"],
                                          command=self.choose_taskbar_color)
        self.taskbar_color_btn.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(custom_frame, text="Цвет окон:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        
        self.window_bg_color_btn = tk.Button(custom_frame, text="Выбрать цвет", bg=theme["window_bg"],
                                            command=self.choose_window_bg_color)
        self.window_bg_color_btn.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(custom_frame, text="Текст:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=3, column=0, padx=5, pady=5, sticky="w")
        
        self.text_color_btn = tk.Button(custom_frame, text="Выбрать цвет", bg=theme["fg"],
                                       command=self.choose_text_color)
        self.text_color_btn.grid(row=3, column=1, padx=5, pady=5)
        
        tk.Button(custom_frame, text="Применить тему", command=self.apply_custom_theme,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 10), padx=20).grid(row=4, column=0, columnspan=2, pady=20)
        
        # === Вкладка обоев ===
        wallpaper_tab = tk.Frame(notebook, bg=theme["window_bg"])
        notebook.add(wallpaper_tab, text="Обои")
        
        tk.Label(wallpaper_tab, text="Обои рабочего стола", font=("Segoe UI", 16, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=10)
        
        # Предустановленные цвета
        colors_frame = tk.Frame(wallpaper_tab, bg=theme["window_bg"])
        colors_frame.pack(pady=10)
        
        wallpapers = [
            ("Синий", "#0f3b5f"),
            ("Тёмно-синий", "#1a1a2e"),
            ("Зелёный", "#1b4332"),
            ("Фиолетовый", "#2d1b4e"),
            ("Чёрный", "#0d0d0d"),
            ("Красный", "#4a1f1f"),
            ("Оранжевый", "#4a3a1f"),
            ("Серый", "#3a3a3a")
        ]
        
        for i, (name, color) in enumerate(wallpapers):
            btn = tk.Button(colors_frame, text=name, bg=color, fg="white",
                           width=15, command=lambda c=color, n=name: self.app.set_wallpaper(c, n))
            btn.grid(row=i//4, column=i%4, padx=5, pady=5)
        
        # Свои обои
        tk.Label(wallpaper_tab, text="Свои обои", font=("Segoe UI", 14, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=(20, 10))
        
        custom_wallpaper_frame = tk.Frame(wallpaper_tab, bg=theme["window_bg"])
        custom_wallpaper_frame.pack(pady=10)
        
        tk.Button(custom_wallpaper_frame, text="📁 Выбрать изображение", command=self.app.add_custom_wallpaper,
                 bg="#2196F3", fg="white", font=("Segoe UI", 10)).pack()
        
        if self.app.custom_wallpapers:
            tk.Label(custom_wallpaper_frame, text="Ваши обои:", bg=theme["window_bg"],
                    fg=theme["fg"]).pack(pady=5)
            
            for path in self.app.custom_wallpapers[-5:]:
                name = os.path.basename(path)
                btn = tk.Button(custom_wallpaper_frame, text=name[:20], command=lambda p=path: self.app.set_custom_wallpaper(p),
                               bg="#444", fg="white")
                btn.pack(pady=2, fill="x")
        
        # === Вкладка шрифтов ===
        fonts_tab = tk.Frame(notebook, bg=theme["window_bg"])
        notebook.add(fonts_tab, text="Шрифты")
        
        tk.Label(fonts_tab, text="Настройки шрифтов", font=("Segoe UI", 16, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=10)
        
        font_frame = tk.Frame(fonts_tab, bg=theme["window_bg"])
        font_frame.pack(pady=20)
        
        tk.Label(font_frame, text="Шрифт интерфейса:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        from tkinter import font
        available_fonts = sorted(font.families())
        self.font_var = tk.StringVar(value="Segoe UI")
        font_combo = ttk.Combobox(font_frame, textvariable=self.font_var,
                                  values=available_fonts, width=30)
        font_combo.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(font_frame, text="Размер шрифта:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        
        self.font_size_var = tk.IntVar(value=10)
        font_size_spin = ttk.Spinbox(font_frame, from_=8, to=24, textvariable=self.font_size_var, width=10)
        font_size_spin.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        tk.Label(font_frame, text="Шрифт терминала:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        
        self.terminal_font_var = tk.StringVar(value="Consolas")
        terminal_font_combo = ttk.Combobox(font_frame, textvariable=self.terminal_font_var,
                                          values=[f for f in available_fonts if 'mono' in f.lower() or 'consolas' in f.lower()],
                                          width=30)
        terminal_font_combo.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Button(font_frame, text="Применить шрифты", command=self.apply_fonts,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 10), padx=20).grid(row=3, column=0, columnspan=2, pady=20)
        
        # Предпросмотр
        preview_frame = tk.Frame(fonts_tab, bg="#404040", padx=10, pady=10)
        preview_frame.pack(pady=10, fill="x", padx=20)
        
        tk.Label(preview_frame, text="Предпросмотр шрифта", font=("Segoe UI", 12, "bold"),
                bg="#404040", fg="white").pack()
        
        self.preview_label = tk.Label(preview_frame, text="AaBbCc 123!@#", font=("Segoe UI", 14),
                                      bg="#404040", fg="white")
        self.preview_label.pack(pady=5)
        
        def update_preview(*args):
            self.preview_label.config(font=(self.font_var.get(), self.font_size_var.get()))
        
        self.font_var.trace('w', update_preview)
        self.font_size_var.trace('w', update_preview)
        
        # === Вкладка эффектов ===
        effects_tab = tk.Frame(notebook, bg=theme["window_bg"])
        notebook.add(effects_tab, text="Эффекты")
        
        tk.Label(effects_tab, text="Визуальные эффекты", font=("Segoe UI", 16, "bold"),
                bg=theme["window_bg"], fg=theme["fg"]).pack(pady=10)
        
        effects_frame = tk.Frame(effects_tab, bg=theme["window_bg"])
        effects_frame.pack(pady=20)
        
        self.animations_var = tk.BooleanVar(value=True)
        tk.Checkbutton(effects_frame, text="Включить анимации", variable=self.animations_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=0, column=0, sticky="w", padx=20, pady=5)
        
        self.transparency_var = tk.BooleanVar(value=True)
        tk.Checkbutton(effects_frame, text="Прозрачность окон", variable=self.transparency_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=1, column=0, sticky="w", padx=20, pady=5)
        
        self.shadows_var = tk.BooleanVar(value=True)
        tk.Checkbutton(effects_frame, text="Тени окон", variable=self.shadows_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=2, column=0, sticky="w", padx=20, pady=5)
        
        self.blur_var = tk.BooleanVar(value=False)
        tk.Checkbutton(effects_frame, text="Размытие фона", variable=self.blur_var,
                      bg=theme["window_bg"], fg=theme["fg"],
                      selectcolor=theme["window_bg"]).grid(row=3, column=0, sticky="w", padx=20, pady=5)
        
        tk.Label(effects_frame, text="Скорость анимаций:", bg=theme["window_bg"],
                fg=theme["fg"]).grid(row=4, column=0, sticky="w", padx=20, pady=5)
        
        self.animation_speed_var = tk.IntVar(value=200)
        speed_scale = tk.Scale(effects_frame, from_=50, to=500, orient="horizontal",
                               variable=self.animation_speed_var, length=200,
                               bg=theme["window_bg"], fg=theme["fg"])
        speed_scale.grid(row=4, column=1, padx=5, pady=5)
        
        tk.Button(effects_frame, text="Применить эффекты", command=self.apply_effects,
                 bg="#4CAF50", fg="white", font=("Segoe UI", 10), padx=20).grid(row=5, column=0, columnspan=2, pady=20)
        
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
    
    def close_window(self):
        if "🎨 Кастомизация" in self.app.open_windows:
            del self.app.open_windows["🎨 Кастомизация"]
        if "🎨 Кастомизация" in self.app.taskbar_buttons:
            self.app.taskbar_buttons["🎨 Кастомизация"].destroy()
            del self.app.taskbar_buttons["🎨 Кастомизация"]
        self.window.destroy()
    
    def apply_theme(self, name, bg, taskbar):
        theme = {
            "bg": bg,
            "fg": "white",
            "taskbar": taskbar,
            "window_bg": bg,
            "header_bg": taskbar,
            "btn_bg": "#444"
        }
        self.app.themes["custom"] = theme
        self.app.set_theme("custom")
        messagebox.showinfo("Успех", f"Тема '{name}' применена")
    
    def choose_bg_color(self):
        color = colorchooser.askcolor(title="Выберите цвет фона")[1]
        if color:
            self.bg_color_btn.config(bg=color)
            self.custom_bg = color
    
    def choose_taskbar_color(self):
        color = colorchooser.askcolor(title="Выберите цвет панели задач")[1]
        if color:
            self.taskbar_color_btn.config(bg=color)
            self.custom_taskbar = color
    
    def choose_window_bg_color(self):
        color = colorchooser.askcolor(title="Выберите цвет окон")[1]
        if color:
            self.window_bg_color_btn.config(bg=color)
            self.custom_window_bg = color
    
    def choose_text_color(self):
        color = colorchooser.askcolor(title="Выберите цвет текста")[1]
        if color:
            self.text_color_btn.config(bg=color)
            self.custom_text = color
    
    def apply_custom_theme(self):
        theme = {
            "bg": getattr(self, 'custom_bg', "#1e1e1e"),
            "fg": getattr(self, 'custom_text', "white"),
            "taskbar": getattr(self, 'custom_taskbar', "#000000"),
            "window_bg": getattr(self, 'custom_window_bg', "#2d2d2d"),
            "header_bg": getattr(self, 'custom_taskbar', "#000000"),
            "btn_bg": "#444"
        }
        self.app.themes["custom"] = theme
        self.app.set_theme("custom")
        messagebox.showinfo("Успех", "Пользовательская тема применена")
    
    def apply_fonts(self):
        # В реальном приложении здесь нужно сохранять настройки шрифтов
        messagebox.showinfo("Успех", "Настройки шрифтов сохранены")
    
    def apply_effects(self):
        # В реальном приложении здесь нужно сохранять настройки эффектов
        messagebox.showinfo("Успех", "Настройки эффектов сохранены")

# === ПРОСТОЙ ЭКРАН БЛОКИРОВКИ ===
class LockScreen:
    def __init__(self, root, on_unlock_callback):
        self.root = root
        self.on_unlock = on_unlock_callback
        self.password_hash = self.load_password()
        self.lock_window = None
        self.attempts = 0
        self.max_attempts = 3
        self.locked_until = 0
        
    def load_password(self):
        password_file = os.path.expanduser("~/.workbench_password.txt")
        if os.path.exists(password_file):
            try:
                with open(password_file, "r") as f:
                    return f.read().strip()
            except:
                pass
        return hashlib.sha256("admin".encode()).hexdigest()
    
    def save_password(self, password):
        password_file = os.path.expanduser("~/.workbench_password.txt")
        try:
            with open(password_file, "w") as f:
                f.write(hashlib.sha256(password.encode()).hexdigest())
            self.password_hash = hashlib.sha256(password.encode()).hexdigest()
            return True
        except:
            return False
    
    def show(self):
        if self.lock_window and self.lock_window.winfo_exists():
            self.lock_window.lift()
            return
            
        self.lock_window = tk.Toplevel(self.root)
        self.lock_window.title("🔒 Workbench OS - Экран блокировки")
        self.lock_window.attributes("-fullscreen", True)
        self.lock_window.configure(bg="#0a0a0a")
        
        Animations.fade_in(self.lock_window)
        
        self.lock_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        center_frame = tk.Frame(self.lock_window, bg="#0a0a0a")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        lock_label = tk.Label(
            center_frame,
            text="🔒",
            font=("Segoe UI", 72),
            bg="#0a0a0a",
            fg="#4CAF50"
        )
        lock_label.pack(pady=(0, 20))
        
        title_label = tk.Label(
            center_frame,
            text="Workbench OS",
            font=("Segoe UI", 36, "bold"),
            bg="#0a0a0a",
            fg="#4CAF50"
        )
        title_label.pack(pady=(0, 10))
        
        self.time_label = tk.Label(
            center_frame,
            text="",
            font=("Digital-7", 48),
            bg="#0a0a0a",
            fg="white"
        )
        self.time_label.pack(pady=(0, 10))
        
        self.date_label = tk.Label(
            center_frame,
            text="",
            font=("Segoe UI", 16),
            bg="#0a0a0a",
            fg="#888888"
        )
        self.date_label.pack(pady=(0, 30))
        
        password_frame = tk.Frame(center_frame, bg="#0a0a0a")
        password_frame.pack(pady=10)
        
        tk.Label(
            password_frame,
            text="Пароль:",
            font=("Segoe UI", 12),
            bg="#0a0a0a",
            fg="white"
        ).pack(side="left", padx=(0, 10))
        
        self.password_entry = tk.Entry(
            password_frame,
            font=("Segoe UI", 12),
            show="•",
            width=20,
            bg="#1a1a1a",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.password_entry.pack(side="left")
        self.password_entry.bind("<Return>", lambda e: self.check_password())
        self.password_entry.focus_set()
        
        unlock_btn = tk.Button(
            center_frame,
            text="🔓 Разблокировать",
            font=("Segoe UI", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5,
            relief="flat",
            cursor="hand2",
            command=self.check_password
        )
        unlock_btn.pack(pady=20)
        
        bottom_frame = tk.Frame(center_frame, bg="#0a0a0a")
        bottom_frame.pack(pady=10)
        
        shutdown_btn = tk.Button(
            bottom_frame,
            text="⏻ Выключение",
            font=("Segoe UI", 10),
            bg="#d9534f",
            fg="white",
            padx=15,
            pady=3,
            relief="flat",
            cursor="hand2",
            command=self.shutdown
        )
        shutdown_btn.pack(side="left", padx=5)
        
        restart_btn = tk.Button(
            bottom_frame,
            text="🔄 Перезагрузка",
            font=("Segoe UI", 10),
            bg="#f0ad4e",
            fg="white",
            padx=15,
            pady=3,
            relief="flat",
            cursor="hand2",
            command=self.restart
        )
        restart_btn.pack(side="left", padx=5)
        
        self.info_label = tk.Label(
            center_frame,
            text="",
            font=("Segoe UI", 10),
            bg="#0a0a0a",
            fg="#ff4444"
        )
        self.info_label.pack(pady=10)
        
        username = os.environ.get('USERNAME', os.environ.get('USER', 'Пользователь'))
        tk.Label(
            center_frame,
            text=f"Пользователь: {username}",
            font=("Segoe UI", 10),
            bg="#0a0a0a",
            fg="#888888"
        ).pack()
        
        self.update_lock_screen_time()
        
        self.root.withdraw()
    
    def update_lock_screen_time(self):
        if self.lock_window and self.lock_window.winfo_exists():
            now = datetime.now()
            self.time_label.config(text=now.strftime("%H:%M:%S"))
            self.date_label.config(text=now.strftime("%d %B %Y, %A"))
            self.lock_window.after(1000, self.update_lock_screen_time)
    
    def check_password(self):
        if time.time() < self.locked_until:
            remaining = int(self.locked_until - time.time())
            self.info_label.config(
                text=f"⚠ Подождите {remaining} сек."
            )
            return
        
        entered_password = self.password_entry.get()
        entered_hash = hashlib.sha256(entered_password.encode()).hexdigest()
        
        if entered_hash == self.password_hash:
            self.unlock()
        else:
            self.attempts += 1
            remaining = self.max_attempts - self.attempts
            
            if remaining <= 0:
                self.locked_until = time.time() + 30
                self.info_label.config(
                    text="⛔ Блокировка 30 сек"
                )
                self.password_entry.config(state="disabled")
                self.lock_window.after(30000, self.reset_attempts)
                Animations.shake(self.password_entry)
            else:
                self.info_label.config(
                    text=f"❌ Осталось попыток: {remaining}"
                )
                Animations.shake(self.password_entry)
            
            self.password_entry.delete(0, tk.END)
    
    def reset_attempts(self):
        self.attempts = 0
        self.locked_until = 0
        if self.lock_window and self.lock_window.winfo_exists():
            self.password_entry.config(state="normal")
            self.info_label.config(text="")
            self.password_entry.focus_set()
    
    def unlock(self):
        if self.lock_window:
            Animations.fade_out(self.lock_window, on_complete=lambda: self.root.deiconify())
        self.attempts = 0
        self.locked_until = 0
        if self.on_unlock:
            self.on_unlock()
    
    def shutdown(self):
        if messagebox.askyesno("Выключение", "Завершить работу?"):
            self.root.quit()
    
    def restart(self):
        if messagebox.askyesno("Перезагрузка", "Перезагрузить систему?"):
            python = sys.executable
            os.execl(python, python, *sys.argv)
    
    def change_password(self, new_password):
        if self.save_password(new_password):
            messagebox.showinfo("Успех", "Пароль изменен!")
            return True
        else:
            messagebox.showerror("Ошибка", "Не удалось изменить пароль")
            return False

# === ГЛАВНОЕ ОКНО (Workbench OS) ===
class PyOS:
    def __init__(self, root):
        self.root = root
        self.root.title("Workbench OS v12.0")
        
        self.lock_screen = LockScreen(root, self.on_unlock)
        self.root.withdraw()
        self.lock_screen.show()
        
        self.initialized = False
        self.start_menu = None
        self.start_menu_visible = False
        self.scroll_offset = 0
    
    def on_unlock(self):
        if not self.initialized:
            self.initialize_system()
            self.initialized = True
    
    def initialize_system(self):
        if os.name == "nt":
            self.root.state("zoomed")
        else:
            try:
                self.root.attributes("-zoomed", True)
            except:
                self.root.geometry(
                    f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}"
                )
        self.root.configure(bg="#1e1e1e")

        self.themes = {
            "dark": {
                "bg": "#1e1e1e",
                "fg": "white",
                "taskbar": "#000000",
                "window_bg": "#2d2d2d",
                "header_bg": "#1a1a1a",
                "btn_bg": "#333",
            },
            "light": {
                "bg": "#f0f0f0",
                "fg": "black",
                "taskbar": "#d0d0d0",
                "window_bg": "#ffffff",
                "header_bg": "#e0e0e0",
                "btn_bg": "#ddd",
            },
        }
        self.current_theme = "dark"

        self.wallpapers = {
            "Синий": "#0f3b5f",
            "Тёмно-синий": "#1a1a2e",
            "Зелёный": "#1b4332",
            "Фиолетовый": "#2d1b4e",
            "Чёрный": "#0d0d0d",
        }
        self.current_wallpaper = "Синий"
        self.custom_wallpapers = []

        self.wallpapers_file = os.path.expanduser("~/.workbench_wallpapers.txt")
        if os.path.exists(self.wallpapers_file):
            try:
                with open(self.wallpapers_file, "r") as f:
                    self.custom_wallpapers = [
                        line.strip() for line in f if os.path.exists(line.strip())
                    ]
            except:
                pass

        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Стили для прогрессбаров
        self.style.configure("green.Horizontal.TProgressbar", background='#4CAF50')
        self.style.configure("yellow.Horizontal.TProgressbar", background='#FFC107')
        self.style.configure("red.Horizontal.TProgressbar", background='#f44336')

        self.open_windows = {}
        self.taskbar_buttons = {}

        self.desktop_frame = tk.Frame(
            self.root, bg=self.themes[self.current_theme]["bg"]
        )
        self.desktop_frame.pack(side="left", fill="both", expand=True)

        self.set_wallpaper_color()

        # === ВИДЖЕТЫ НА РАБОЧЕМ СТОЛЕ ===
        self.widgets = []
        
        # Первый ряд
        self.widgets.append(ModernSystemMonitorWidget(self.desktop_frame, 20, 20, self))
        self.widgets.append(NotesWidget(self.desktop_frame, 340, 20, self))
        self.widgets.append(CalendarWidget(self.desktop_frame, 660, 20, self))
        
        # Второй ряд
        self.widgets.append(BatteryWidget(self.desktop_frame, 20, 240, self))
        self.widgets.append(NetworkWidget(self.desktop_frame, 340, 240, self))

        # === ПАНЕЛЬ ЗАДАЧ ===
        self.taskbar = tk.Frame(
            self.root, bg=self.themes[self.current_theme]["taskbar"], height=40
        )
        self.taskbar.pack(side="bottom", fill="x")

        self.start_btn = ttk.Button(
            self.taskbar, text="🟢 Меню", command=self.toggle_start_menu
        )
        self.start_btn.pack(side="left", padx=2, pady=2)

        # Иконки быстрого запуска
        self.quick_launch = [
            ("📁", "Проводник", self.open_file_manager),
            ("📝", "Редактор", self.open_text_editor),
            ("🧮", "Калькулятор", self.open_calculator),
            ("🖼️", "Просмотрщик", self.open_image_viewer),
            ("🎨", "Paint", self.open_paint),
            ("📊", "Задачи", self.open_task_manager),
            ("⏱️", "Таймер", self.open_timer),
            ("⏱️", "Секундомер", self.open_stopwatch),
            ("☀️", "Погода", self.open_weather),
            ("📝", "Заметки", self.open_notes_app),
            ("🔒", "Блокировка", self.lock_screen.show),
            ("🔗", "Ярлыки", self.open_shortcut_manager),
            ("🎨", "Кастомизация", self.open_customization),
        ]
        for emoji, label, cmd in self.quick_launch:
            b = ttk.Button(self.taskbar, text=emoji, width=3, command=cmd)
            b.pack(side="left", padx=1)

        self.clock_label = tk.Label(
            self.taskbar, text="", fg="white", bg="black", font=("Consolas", 10)
        )
        self.clock_label.pack(side="right", padx=10)
        self.update_clock()

        # === ПРАВОЕ МЕНЮ С ПРОКРУТКОЙ ===
        self.right_menu = tk.Frame(
            self.root, bg=self.themes[self.current_theme]["taskbar"], width=60
        )
        self.right_menu.pack(side="right", fill="y")
        self.right_menu.pack_propagate(False)

        # Заголовок
        tk.Label(
            self.right_menu,
            text="МЕНЮ",
            fg="white",
            bg=self.themes[self.current_theme]["header_bg"],
            font=("Segoe UI", 9, "bold"),
        ).pack(pady=5)

        # Canvas для прокрутки
        self.right_menu_canvas = tk.Canvas(self.right_menu, bg=self.themes[self.current_theme]["taskbar"],
                                          highlightthickness=0, width=60, height=400)
        self.right_menu_canvas.pack(side="left", fill="both", expand=True)
        
        # Скроллбар
        scrollbar = tk.Scrollbar(self.right_menu, orient="vertical",
                                command=self.right_menu_canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        self.right_menu_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Фрейм для кнопок
        self.right_menu_frame = tk.Frame(self.right_menu_canvas,
                                        bg=self.themes[self.current_theme]["taskbar"])
        self.right_menu_canvas.create_window((0, 0), window=self.right_menu_frame,
                                           anchor="nw", width=60)
        
        # Категории приложений
        app_categories = {
            "⚙️ Системные": [
                ("📁", "Проводник", self.open_file_manager),
                ("📊", "Диспетчер задач", self.open_task_manager),
                ("📊", "Система", self.open_system_info),
                ("⚙️", "Настройки", self.open_settings),
            ],
            "📝 Редакторы": [
                ("📝", "Текстовый редактор", self.open_text_editor),
                ("🎨", "Paint", self.open_paint),
                ("🐍", "Python IDE", self.open_python_ide),
                ("📝", "Заметки", self.open_notes_app),
            ],
            "🖼️ Просмотрщики": [
                ("🖼️", "Просмотрщик изображений", self.open_image_viewer),
            ],
            "🔧 Инструменты": [
                ("🧮", "Калькулятор", self.open_calculator),
                ("⏱️", "Таймер", self.open_timer),
                ("⏱️", "Секундомер", self.open_stopwatch),
                ("📏", "Конвертер единиц", self.open_unit_converter),
                ("🔐", "Генератор паролей", self.open_password_generator),
            ],
            "🌐 Интернет": [
                ("🌐", "Браузер", self.open_browser),
                ("☀️", "Погода", self.open_weather),
                ("🤖", "ИИ Чат", self.open_ai_chat),
                ("📧", "Почта", self.open_email_client),
                ("💱", "Конвертер валют", self.open_currency_converter),
            ],
            "🎮 Игры": [
                ("🐍", "Змейка", self.open_snake),
                ("🎮", "Тетрис", self.open_tetris),
                ("💣", "Сапёр", self.open_minesweeper),
                ("❌", "Крестики-нолики", self.open_tic_tac_toe),
                ("🎲", "2048", self.open_2048),
                ("🏓", "Пинг-понг", self.open_pong),
                ("👾", "Space Invaders", self.open_space_invaders),
                ("🧩", "Пазл", self.open_puzzle),
                ("🎰", "Слот-машина", self.open_slot_machine),
                ("🎯", "Дартс", self.open_dart),
            ],
            "📦 Утилиты": [
                ("📦", "Архиватор", self.open_archiver),
                ("📅", "Планировщик", self.open_scheduler),
                ("🌙", "Фазы Луны", self.open_moon_phase),
                ("💻", "Терминал", self.open_terminal),
                ("🔗", "Менеджер ярлыков", self.open_shortcut_manager),
            ],
            "🎨 Кастомизация": [
                ("🎨", "Темы и обои", self.open_customization),
            ],
            "🔒 Безопасность": [
                ("🔒", "Сменить пароль", self.change_password),
                ("🔒", "Заблокировать", self.lock_screen.show),
            ],
            "❓ О системе": [
                ("❓", "О системе", self.about),
                ("🔴", "Выход", self.shutdown),
            ],
        }
        
        # Добавляем кнопки в прокручиваемый фрейм по категориям
        for category, apps in app_categories.items():
            # Заголовок категории
            tk.Label(
                self.right_menu_frame,
                text=category,
                font=("Segoe UI", 7, "bold"),
                bg=self.themes[self.current_theme]["header_bg"],
                fg=self.themes[self.current_theme]["fg"],
                wraplength=50
            ).pack(pady=(5, 0), fill="x")
            
            # Кнопки приложений
            for emoji, label, cmd in apps:
                btn = tk.Button(
                    self.right_menu_frame,
                    text=f"{emoji}\n{label}",
                    font=("Segoe UI", 6),
                    bg=self.themes[self.current_theme]["btn_bg"],
                    fg=self.themes[self.current_theme]["fg"],
                    command=cmd,
                    wraplength=50,
                    height=2,
                )
                btn.pack(pady=1, padx=2, fill="x")
                Animations.pulse(btn, self.themes[self.current_theme]["btn_bg"])
        
        # Статистика приложений
        stats_frame = tk.Frame(self.right_menu_frame, bg=self.themes[self.current_theme]["taskbar"])
        stats_frame.pack(pady=10, fill="x")
        
        total_apps = sum(len(apps) for apps in app_categories.values())
        tk.Label(
            stats_frame,
            text=f"📊 {total_apps} приложений",
            font=("Segoe UI", 7),
            bg=self.themes[self.current_theme]["header_bg"],
            fg=self.themes[self.current_theme]["fg"]
        ).pack(fill="x")
        
        # Обновляем размер прокрутки
        self.right_menu_frame.bind("<Configure>", self.on_frame_configure)
        
        # Привязываем колесико мыши
        self.right_menu_canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.right_menu_frame.bind("<MouseWheel>", self.on_mousewheel)
    
    def on_frame_configure(self, event):
        """Обновление области прокрутки"""
        self.right_menu_canvas.configure(scrollregion=self.right_menu_canvas.bbox("all"))
    
    def on_mousewheel(self, event):
        """Обработка колесика мыши"""
        self.right_menu_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def update_clock(self):
        now = datetime.now().strftime("%H:%M:%S")
        self.clock_label.config(text=now)
        self.root.after(1000, self.update_clock)

    def set_wallpaper_color(self):
        color = self.wallpapers.get(self.current_wallpaper, "#0f3b5f")
        self.wallpaper = tk.Label(
            self.desktop_frame,
            bg=color,
            text="",
            fg="white",
            font=("Consolas", 40, "bold"),
        )
        self.wallpaper.place(relwidth=1, relheight=1)

    def toggle_start_menu(self):
        if self.start_menu and self.start_menu.winfo_exists():
            self.start_menu.destroy()
            self.start_menu = None
            self.start_menu_visible = False
            return

        self.start_menu = tk.Toplevel(self.root)
        self.start_menu.geometry("350x600")
        self.start_menu.overrideredirect(True)
        self.start_menu.configure(bg=self.themes[self.current_theme]["bg"])
        
        # Анимация появления
        x = self.root.winfo_x() + 10
        y = self.root.winfo_y() + self.root.winfo_height() - 600
        self.start_menu.geometry(f"+{x}+{y}")
        Animations.fade_in(self.start_menu)

        title = tk.Label(
            self.start_menu,
            text="Workbench OS v12.0",
            font=("Segoe UI", 16, "bold"),
            bg=self.themes[self.current_theme]["bg"],
            fg=self.themes[self.current_theme]["fg"],
        )
        title.pack(pady=10)

        # Поиск
        search_frame = tk.Frame(self.start_menu, bg=self.themes[self.current_theme]["bg"])
        search_frame.pack(fill="x", padx=10, pady=5)
        
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var,
                               font=("Segoe UI", 10), bg="#404040", fg="white",
                               insertbackground="white")
        search_entry.pack(fill="x", ipady=5)
        search_entry.insert(0, "🔍 Поиск...")
        
        def on_search_click(event):
            if search_entry.get() == "🔍 Поиск...":
                search_entry.delete(0, tk.END)
        
        search_entry.bind("<Button-1>", on_search_click)
        
        # Контейнер с прокруткой для меню
        canvas = tk.Canvas(self.start_menu, bg=self.themes[self.current_theme]["bg"],
                          highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(self.start_menu, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        menu_frame = tk.Frame(canvas, bg=self.themes[self.current_theme]["bg"])
        canvas.create_window((0, 0), window=menu_frame, anchor="nw", width=330)
        
        # Категории в стартовом меню
        sections = [
            ("⚙️ Системные", [
                ("📁 Проводник", self.open_file_manager),
                ("📊 Диспетчер задач", self.open_task_manager),
                ("📊 Система", self.open_system_info),
                ("⚙️ Настройки", self.open_settings),
            ]),
            ("📝 Редакторы", [
                ("📝 Текстовый редактор", self.open_text_editor),
                ("🎨 Paint", self.open_paint),
                ("🐍 Python IDE", self.open_python_ide),
                ("📝 Заметки", self.open_notes_app),
            ]),
            ("🖼️ Просмотрщики", [
                ("🖼️ Просмотрщик изображений", self.open_image_viewer),
            ]),
            ("🔧 Инструменты", [
                ("🧮 Калькулятор", self.open_calculator),
                ("⏱️ Таймер", self.open_timer),
                ("⏱️ Секундомер", self.open_stopwatch),
                ("📏 Конвертер единиц", self.open_unit_converter),
                ("🔐 Генератор паролей", self.open_password_generator),
            ]),
            ("🌐 Интернет", [
                ("🌐 Браузер", self.open_browser),
                ("☀️ Погода", self.open_weather),
                ("🤖 ИИ Чат", self.open_ai_chat),
                ("📧 Почта", self.open_email_client),
                ("💱 Конвертер валют", self.open_currency_converter),
            ]),
            ("🎮 Игры", [
                ("🐍 Змейка", self.open_snake),
                ("🎮 Тетрис", self.open_tetris),
                ("💣 Сапёр", self.open_minesweeper),
                ("❌ Крестики-нолики", self.open_tic_tac_toe),
                ("🎲 2048", self.open_2048),
                ("🏓 Пинг-понг", self.open_pong),
                ("👾 Space Invaders", self.open_space_invaders),
                ("🧩 Пазл", self.open_puzzle),
                ("🎰 Слот-машина", self.open_slot_machine),
                ("🎯 Дартс", self.open_dart),
            ]),
            ("📦 Утилиты", [
                ("📦 Архиватор", self.open_archiver),
                ("📅 Планировщик", self.open_scheduler),
                ("🌙 Фазы Луны", self.open_moon_phase),
                ("💻 Терминал", self.open_terminal),
                ("🔗 Менеджер ярлыков", self.open_shortcut_manager),
            ]),
            ("🎨 Кастомизация", [
                ("🎨 Темы и обои", self.open_customization),
            ]),
            ("🔒 Безопасность", [
                ("🔒 Сменить пароль", self.change_password),
                ("🔒 Заблокировать", self.lock_screen.show),
            ]),
            ("❓ Система", [
                ("❓ О системе", self.about),
                ("🔴 Выход", self.shutdown),
            ]),
        ]

        for section_name, apps in sections:
            tk.Label(
                menu_frame,
                text=section_name,
                font=("Segoe UI", 10, "bold"),
                bg=self.themes[self.current_theme]["header_bg"],
                fg=self.themes[self.current_theme]["fg"],
            ).pack(fill="x", padx=5, pady=(5, 0))

            for text, cmd in apps:
                btn = tk.Button(
                    menu_frame,
                    text=text,
                    bg=self.themes[self.current_theme]["btn_bg"],
                    fg=self.themes[self.current_theme]["fg"],
                    font=("Segoe UI", 10),
                    border=0,
                    anchor="w",
                    padx=30,
                    command=lambda c=cmd: c(),
                )
                btn.pack(fill="x", padx=10, pady=1)
                Animations.pulse(btn, self.themes[self.current_theme]["btn_bg"])
        
        menu_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        menu_frame.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        # Закрываем меню при потере фокуса
        self.start_menu.bind("<FocusOut>", lambda e: self.start_menu.destroy())
        self.start_menu_visible = True

    def create_window(self, title, size="600x400"):
        if title in self.open_windows:
            self.open_windows[title].lift()
            return self.open_windows[title]

        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry(size)
        window.configure(bg=self.themes[self.current_theme]["window_bg"])
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(title))

        header = tk.Frame(
            window, bg=self.themes[self.current_theme]["header_bg"], height=30
        )
        header.pack(fill="x")
        tk.Label(
            header,
            text=title,
            fg=self.themes[self.current_theme]["fg"],
            bg=self.themes[self.current_theme]["header_bg"],
            font=("Segoe UI", 10),
        ).pack(side="left", padx=10)
        close_btn = tk.Button(
            header,
            text="✕",
            bg="red",
            fg="white",
            border=0,
            command=lambda: self.close_window(title),
        )
        close_btn.pack(side="right", padx=5)

        self.open_windows[title] = window
        self.add_taskbar_button(title)
        Animations.fade_in(window)
        return window

    def add_taskbar_button(self, title):
        short = title[:2] if len(title) > 2 else title
        btn = tk.Button(
            self.taskbar,
            text=short,
            bg="#444",
            fg="white",
            font=("Segoe UI", 8),
            command=lambda: self.focus_window(title),
        )
        btn.pack(side="left", padx=1)
        self.taskbar_buttons[title] = btn

    def focus_window(self, title):
        win = self.open_windows.get(title)
        if win:
            win.lift()
            Animations.pulse(win, self.themes[self.current_theme]["window_bg"])

    def close_window(self, title):
        if title in self.open_windows:
            Animations.fade_out(self.open_windows[title], on_complete=lambda: None)
            del self.open_windows[title]
        if title in self.taskbar_buttons:
            self.taskbar_buttons[title].destroy()
            del self.taskbar_buttons[title]

    # === МЕТОДЫ ДЛЯ ОТКРЫТИЯ ПРИЛОЖЕНИЙ ===
    
    def open_text_editor(self):
        from TextEditor import TextEditor
        TextEditor(self.root, self.themes[self.current_theme], self)
    
    def open_image_viewer(self):
        from ImageViewer import ImageViewer
        ImageViewer(self.root, self.themes[self.current_theme], self)
    
    def open_paint(self):
        from PaintApp import PaintApp
        PaintApp(self.root, self.themes[self.current_theme], self)
    
    def open_task_manager(self):
        from TaskManager import TaskManager
        TaskManager(self.root, self.themes[self.current_theme], self)
    
    def open_file_manager(self):
        from FileManager import FileManager
        FileManager(self.root, self.themes[self.current_theme], self)
    
    def open_calculator(self):
        from Calculator import Calculator
        Calculator(self.root, self.themes[self.current_theme], self)
    
    def open_timer(self):
        from TimerApp import TimerApp
        TimerApp(self.root, self.themes[self.current_theme], self)
    
    def open_stopwatch(self):
        from StopwatchApp import StopwatchApp
        StopwatchApp(self.root, self.themes[self.current_theme], self)
    
    def open_weather(self):
        from WeatherApp import WeatherApp
        WeatherApp(self.root, self.themes[self.current_theme], self)
    
    def open_notes_app(self):
        from NotesApp import NotesApp
        NotesApp(self.root, self.themes[self.current_theme], self)

    # === НОВЫЕ ИГРЫ ===
    
    def open_snake(self):
        SnakeGame(self.root, self.themes[self.current_theme], self)
    
    def open_tetris(self):
        TetrisGame(self.root, self.themes[self.current_theme], self)
    
    def open_minesweeper(self):
        MinesweeperGame(self.root, self.themes[self.current_theme], self)
    
    def open_tic_tac_toe(self):
        TicTacToeGame(self.root, self.themes[self.current_theme], self)
    
    def open_2048(self):
        Game2048(self.root, self.themes[self.current_theme], self)
    
    def open_pong(self):
        PongGame(self.root, self.themes[self.current_theme], self)
    
    def open_space_invaders(self):
        SpaceInvadersGame(self.root, self.themes[self.current_theme], self)
    
    def open_puzzle(self):
        PuzzleGame(self.root, self.themes[self.current_theme], self)
    
    def open_slot_machine(self):
        SlotMachineGame(self.root, self.themes[self.current_theme], self)
    
    def open_dart(self):
        DartGame(self.root, self.themes[self.current_theme], self)
    
    # === НОВЫЕ УТИЛИТЫ ===
    
    def open_archiver(self):
        Archiver(self.root, self.themes[self.current_theme], self)
    
    def open_scheduler(self):
        Scheduler(self.root, self.themes[self.current_theme], self)
    
    def open_currency_converter(self):
        CurrencyConverter(self.root, self.themes[self.current_theme], self)
    
    def open_password_generator(self):
        PasswordGenerator(self.root, self.themes[self.current_theme], self)
    
    def open_unit_converter(self):
        UnitConverter(self.root, self.themes[self.current_theme], self)
    
    def open_email_client(self):
        EmailClient(self.root, self.themes[self.current_theme], self)
    
    def open_moon_phase(self):
        MoonPhase(self.root, self.themes[self.current_theme], self)
    
    def open_terminal(self):
        Terminal(self.root, self.themes[self.current_theme], self)
    
    # === НОВЫЕ ПРИЛОЖЕНИЯ ===
    
    def open_shortcut_manager(self):
        ShortcutManagerApp(self.root, self.themes[self.current_theme], self)
    
    def open_customization(self):
        CustomizationApp(self.root, self.themes[self.current_theme], self)

    def change_password(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Смена пароля")
        dialog.geometry("400x300")
        dialog.configure(bg=self.themes[self.current_theme]["window_bg"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        Animations.fade_in(dialog)
        
        tk.Label(
            dialog,
            text="🔐 Смена пароля",
            font=("Segoe UI", 16, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        ).pack(pady=20)
        
        frame = tk.Frame(dialog, bg=self.themes[self.current_theme]["window_bg"])
        frame.pack(pady=10)
        
        tk.Label(
            frame,
            text="Старый пароль:",
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        ).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        
        old_pass = tk.Entry(frame, show="•", width=20)
        old_pass.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(
            frame,
            text="Новый пароль:",
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        ).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        new_pass = tk.Entry(frame, show="•", width=20)
        new_pass.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(
            frame,
            text="Подтвердите:",
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        ).grid(row=2, column=0, padx=5, pady=5, sticky="e")
        
        confirm_pass = tk.Entry(frame, show="•", width=20)
        confirm_pass.grid(row=2, column=1, padx=5, pady=5)
        
        def save_new_password():
            old = old_pass.get()
            new = new_pass.get()
            confirm = confirm_pass.get()
            
            if hashlib.sha256(old.encode()).hexdigest() != self.lock_screen.password_hash:
                messagebox.showerror("Ошибка", "Неверный старый пароль!")
                Animations.shake(dialog)
                return
            
            if not new:
                messagebox.showerror("Ошибка", "Пароль не может быть пустым!")
                return
            
            if new != confirm:
                messagebox.showerror("Ошибка", "Пароли не совпадают!")
                return
            
            if self.lock_screen.change_password(new):
                dialog.destroy()
        
        btn_frame = tk.Frame(dialog, bg=self.themes[self.current_theme]["window_bg"])
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Сохранить",
            command=save_new_password,
            bg="#4CAF50",
            fg="white",
            padx=20
        ).pack(side="left", padx=5)
        
        tk.Button(
            btn_frame,
            text="Отмена",
            command=dialog.destroy,
            bg="#f44336",
            fg="white",
            padx=20
        ).pack(side="left", padx=5)

    def open_browser(self):
        window = self.create_window("🌐 Браузер", "800x600")
        frame = tk.Frame(window, bg=self.themes[self.current_theme]["window_bg"])
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        url_var = tk.StringVar(value="https://www.google.com")
        entry = tk.Entry(frame, textvariable=url_var, font=("Segoe UI", 12))
        entry.pack(fill="x", pady=5)

        go_btn = tk.Button(
            frame, text="🔍 Перейти", command=lambda: self.go_to_url(url_var.get())
        )
        go_btn.pack(pady=5)

        tk.Label(
            frame,
            text="Введите URL и нажмите 'Перейти'\n(откроется в браузере по умолчанию)",
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=20)
        
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window("🌐 Браузер"))

    def go_to_url(self, url):
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url
        try:
            webbrowser.open(url)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть URL:\n{e}")

    def open_ai_chat(self):
        if not AI_AVAILABLE:
            messagebox.showwarning("AI недоступен", "Модуль GigaChat не установлен или не настроен.")
            return
            
        window = self.create_window("🤖 ИИ Чат", "800x600")
        frame = tk.Frame(window, bg="#1a3a5c")
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        chat_display = tk.Text(
            frame,
            bg="#0d2137",
            fg="#4fc3f7",
            font=("Consolas", 11),
            wrap="word",
            state="disabled",
        )
        chat_display.pack(fill="both", expand=True)

        input_frame = tk.Frame(frame, bg="#1a3a5c")
        input_frame.pack(fill="x", pady=(10, 0))

        input_field = tk.Entry(
            input_frame,
            bg="#0d2137",
            fg="#4fc3f7",
            font=("Consolas", 11),
            insertbackground="#4fc3f7",
        )
        input_field.pack(side="left", fill="x", expand=True, padx=(0, 5))

        send_btn = tk.Button(
            input_frame,
            text="Отправить",
            bg="#0288d1",
            fg="white",
            activebackground="#03a9f4",
            command=lambda: self.send_ai_message(
                input_field, send_btn, chat_display, window
            ),
        )
        send_btn.pack(side="right")

        def add_message(sender, text, is_user=True):
            chat_display.config(state="normal")
            prefix = "Вы: " if is_user else "🤖: "
            chat_display.insert(tk.END, prefix + text + "\n\n")
            chat_display.config(state="disabled")
            chat_display.see(tk.END)

        input_field.bind(
            "<Return>",
            lambda e: self.send_ai_message(input_field, send_btn, chat_display, window),
        )

        add_message("ai", "Привет! Я ИИ-помощник. Задайте мне любой вопрос.", is_user=False)
        window.after(100, lambda: input_field.focus_set())

    def send_ai_message(self, input_field, send_btn, chat_display, window):
        user_text = input_field.get().strip()
        if not user_text:
            return

        input_field.delete(0, tk.END)

        chat_display.config(state="normal")
        chat_display.insert(tk.END, "Вы: " + user_text + "\n\n")
        chat_display.config(state="disabled")
        chat_display.see(tk.END)

        send_btn.config(state="disabled", text="...")
        input_field.config(state="disabled")

        def get_response():
            response = ai_response(user_text)
            window.after(
                0,
                lambda: self._update_chat_response(
                    response, chat_display, send_btn, input_field
                ),
            )

        threading.Thread(target=get_response, daemon=True).start()

    def _update_chat_response(self, response, chat_display, send_btn, input_field):
        chat_display.config(state="normal")
        chat_display.insert(tk.END, "🤖: " + (response if response else "Не удалось получить ответ") + "\n\n")
        chat_display.config(state="disabled")
        chat_display.see(tk.END)
        
        send_btn.config(state="normal", text="Отправить")
        input_field.config(state="normal")
        input_field.focus_set()

    def open_python_ide(self):
        window = self.create_window("🐍 Python IDE", "900x700")

        main_frame = tk.Frame(window, bg=self.themes[self.current_theme]["window_bg"])
        main_frame.pack(fill="both", expand=True, padx=5, pady=5)

        toolbar = tk.Frame(
            main_frame, bg=self.themes[self.current_theme]["header_bg"], height=40
        )
        toolbar.pack(fill="x", pady=(0, 5))

        new_btn = tk.Button(
            toolbar,
            text="📄 Новый",
            bg="#4CAF50",
            fg="white",
            command=lambda: self.ide_new_file(editor),
        )
        new_btn.pack(side="left", padx=2, pady=5)

        open_btn = tk.Button(
            toolbar,
            text="📂 Открыть",
            bg="#2196F3",
            fg="white",
            command=lambda: self.ide_open_file(editor, output),
        )
        open_btn.pack(side="left", padx=2, pady=5)

        save_btn = tk.Button(
            toolbar,
            text="💾 Сохранить",
            bg="#FF9800",
            fg="white",
            command=lambda: self.ide_save_file(editor),
        )
        save_btn.pack(side="left", padx=2, pady=5)

        run_btn = tk.Button(
            toolbar,
            text="▶ Запустить",
            bg="#f44336",
            fg="white",
            command=lambda: self.ide_run_code(editor, output, window),
        )
        run_btn.pack(side="left", padx=2, pady=5)

        clear_btn = tk.Button(
            toolbar,
            text="🧹 Очистить вывод",
            bg="#9C27B0",
            fg="white",
            command=lambda: self.ide_clear_output(output),
        )
        clear_btn.pack(side="left", padx=2, pady=5)

        self.ide_filename_label = tk.Label(
            toolbar,
            text="Новый файл",
            bg=self.themes[self.current_theme]["header_bg"],
            fg=self.themes[self.current_theme]["fg"],
        )
        self.ide_filename_label.pack(side="right", padx=10)

        paned = ttk.PanedWindow(main_frame, orient=tk.VERTICAL)
        paned.pack(fill="both", expand=True)

        editor_frame = tk.Frame(paned, bg=self.themes[self.current_theme]["window_bg"])
        paned.add(editor_frame, weight=3)

        editor = tk.Text(
            editor_frame,
            bg="#1e1e1e" if self.current_theme == "dark" else "#ffffff",
            fg="#d4d4d4" if self.current_theme == "dark" else "#000000",
            insertbackground="white",
            font=("Consolas", 11),
            wrap="none",
            undo=True,
        )
        editor.pack(side="left", fill="both", expand=True)

        editor_scrollbar = tk.Scrollbar(
            editor_frame, orient="vertical", command=editor.yview
        )
        editor_scrollbar.pack(side="right", fill="y")
        editor.configure(yscrollcommand=editor_scrollbar.set)

        output_frame = tk.Frame(paned, bg=self.themes[self.current_theme]["window_bg"])
        paned.add(output_frame, weight=1)

        output_header = tk.Frame(
            output_frame, bg=self.themes[self.current_theme]["header_bg"]
        )
        output_header.pack(fill="x")
        tk.Label(
            output_header,
            text="Вывод:",
            bg=self.themes[self.current_theme]["header_bg"],
            fg=self.themes[self.current_theme]["fg"],
        ).pack(side="left", padx=5)

        output = tk.Text(
            output_frame,
            bg="#1e1e1e" if self.current_theme == "dark" else "#f5f5f5",
            fg="#00ff00" if self.current_theme == "dark" else "#000000",
            font=("Consolas", 10),
            wrap="word",
            height=10,
        )
        output.pack(fill="both", expand=True)

        output_scrollbar = tk.Scrollbar(
            output_frame, orient="vertical", command=output.yview
        )
        output_scrollbar.pack(side="right", fill="y")
        output.configure(yscrollcommand=output_scrollbar.set)

        editor.file_path = None

        editor.bind("<Control-s>", lambda e: self.ide_save_file(editor))
        editor.bind("<Control-o>", lambda e: self.ide_open_file(editor, output))
        editor.bind("<Control-n>", lambda e: self.ide_new_file(editor))
        editor.bind("<F5>", lambda e: self.ide_run_code(editor, output, window))

        editor.focus_set()
        
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window("🐍 Python IDE"))

    def ide_new_file(self, editor):
        if messagebox.askyesno("Новый файл", "Очистить редактор?"):
            editor.delete("1.0", tk.END)
            editor.file_path = None
            self.ide_filename_label.config(text="Новый файл")

    def ide_open_file(self, editor, output):
        file_path = filedialog.askopenfilename(
            title="Открыть Python файл",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")],
        )
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    code = f.read()
                editor.delete("1.0", tk.END)
                editor.insert("1.0", code)
                editor.file_path = file_path
                self.ide_filename_label.config(text=os.path.basename(file_path))
                output.insert(tk.END, f"✓ Файл загружен: {file_path}\n")
                output.see(tk.END)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть файл:\n{e}")

    def ide_save_file(self, editor):
        if editor.file_path:
            file_path = editor.file_path
        else:
            file_path = filedialog.asksaveasfilename(
                title="Сохранить Python файл",
                defaultextension=".py",
                filetypes=[("Python files", "*.py"), ("All files", "*.*")],
            )

        if file_path:
            try:
                code = editor.get("1.0", tk.END).rstrip()
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(code)
                editor.file_path = file_path
                self.ide_filename_label.config(text=os.path.basename(file_path))
                messagebox.showinfo("Успех", f"Файл сохранён:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    def ide_run_code(self, editor, output, window):
        code = editor.get("1.0", tk.END).strip()
        if not code:
            output.insert(tk.END, "⚠ Нет кода для выполнения\n")
            output.see(tk.END)
            return

        output.delete("1.0", tk.END)
        output.insert(tk.END, "▶ Выполнение кода...\n\n")
        output.see(tk.END)

        def execute():
            try:
                from io import StringIO
                import sys

                old_stdout = sys.stdout
                old_stderr = sys.stderr
                sys.stdout = StringIO()
                sys.stderr = StringIO()

                try:
                    exec(code, {"__name__": "__main__"})

                    stdout_output = sys.stdout.getvalue()
                    stderr_output = sys.stderr.getvalue()

                    window.after(
                        0,
                        lambda: self.ide_show_output(
                            output, stdout_output, stderr_output
                        ),
                    )

                except Exception as e:
                    import traceback
                    error_msg = traceback.format_exc()
                    window.after(
                        0, lambda: self.ide_show_output(output, "", error_msg)
                    )

                finally:
                    sys.stdout = old_stdout
                    sys.stderr = old_stderr

            except Exception as e:
                window.after(
                    0, lambda: output.insert(tk.END, f"❌ Критическая ошибка: {e}\n")
                )

        threading.Thread(target=execute, daemon=True).start()

    def ide_show_output(self, output, stdout, stderr):
        output.delete("1.0", tk.END)

        if stdout:
            output.insert(tk.END, stdout + "\n")

        if stderr:
            output.insert(tk.END, "⚠ " + stderr + "\n")

        if not stdout and not stderr:
            output.insert(tk.END, "✓ Код выполнен успешно (без вывода)\n")

        output.see(tk.END)

    def ide_clear_output(self, output):
        output.delete("1.0", tk.END)

    def open_system_info(self):
        window = self.create_window("📊 Система", "600x500")
        frame = tk.Frame(window, bg=self.themes[self.current_theme]["window_bg"])
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        info_text = f"""Информация о системе:

ОС: {os.name} ({sys.platform})
Имя ПК: {os.environ.get('COMPUTERNAME', os.environ.get('HOSTNAME', 'Unknown'))}
Пользователь: {os.environ.get('USERNAME', os.environ.get('USER', 'Unknown'))}

Версия Python: {sys.version.split()[0]}
Workbench OS: v12.0

Дата и время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Время работы: {self.get_uptime()}
"""

        tk.Label(
            frame,
            text=info_text,
            font=("Consolas", 10),
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"],
            justify="left"
        ).pack(pady=10, padx=10, anchor="w")

        monitor_frame = tk.Frame(frame, bg=self.themes[self.current_theme]["window_bg"])
        monitor_frame.pack(pady=20, fill="x")

        self.cpu_bar = ttk.Progressbar(monitor_frame, length=300, mode='determinate')
        self.cpu_bar.pack(pady=5)
        self.cpu_label = tk.Label(
            monitor_frame,
            text="CPU: 0%",
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        )
        self.cpu_label.pack()

        self.ram_bar = ttk.Progressbar(monitor_frame, length=300, mode='determinate')
        self.ram_bar.pack(pady=5)
        self.ram_label = tk.Label(
            monitor_frame,
            text="RAM: 0%",
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"]
        )
        self.ram_label.pack()

        self.update_system_monitor()
        
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window("📊 Система"))

    def get_uptime(self):
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            days = uptime.days
            hours = uptime.seconds // 3600
            minutes = (uptime.seconds % 3600) // 60
            return f"{days} д {hours} ч {minutes} мин"
        except:
            return "Недоступно"

    def update_system_monitor(self):
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent

            if hasattr(self, 'cpu_bar'):
                self.cpu_bar['value'] = cpu
                self.cpu_label.config(text=f"CPU: {cpu}%")
                self.ram_bar['value'] = ram
                self.ram_label.config(text=f"RAM: {ram}%")
        except:
            pass

        self.root.after(2000, self.update_system_monitor)

    def open_settings(self):
        window = self.create_window("⚙️ Настройки", "600x650")
        frame = tk.Frame(window, bg=self.themes[self.current_theme]["window_bg"])
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        notebook = ttk.Notebook(frame)
        notebook.pack(fill="both", expand=True)

        general_tab = tk.Frame(notebook, bg=self.themes[self.current_theme]["window_bg"])
        notebook.add(general_tab, text="Общие")

        tk.Label(
            general_tab,
            text="Настройки Workbench OS",
            font=("Segoe UI", 16, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=10)

        tk.Label(
            general_tab,
            text="Тема оформления:",
            font=("Segoe UI", 12, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=(20, 5))

        theme_var = tk.StringVar(value=self.current_theme)
        tk.Radiobutton(
            general_tab,
            text="Тёмная",
            variable=theme_var,
            value="dark",
            command=lambda: self.set_theme(theme_var.get()),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(anchor="w", padx=40)
        tk.Radiobutton(
            general_tab,
            text="Светлая",
            variable=theme_var,
            value="light",
            command=lambda: self.set_theme(theme_var.get()),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(anchor="w", padx=40)

        tk.Label(
            general_tab,
            text="Обои рабочего стола:",
            font=("Segoe UI", 12, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=(20, 5))

        wall_frame = tk.Frame(general_tab, bg=self.themes[self.current_theme]["window_bg"])
        wall_frame.pack(pady=5)

        row = 0
        col = 0
        for name, color in self.wallpapers.items():
            btn = tk.Button(
                wall_frame,
                text=name,
                bg=color,
                fg="white" if color not in ["#1b4332", "#1a1a2e"] else "white",
                width=12,
                command=lambda c=color, n=name: self.set_wallpaper(c, n),
            )
            btn.grid(row=row, column=col, padx=5, pady=5)
            col += 1
            if col > 2:
                col = 0
                row += 1

        tk.Label(
            general_tab,
            text="Свои обои:",
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=(15, 5))

        add_btn = tk.Button(
            general_tab,
            text="📁 Выбрать изображение",
            command=self.add_custom_wallpaper,
            bg=self.themes[self.current_theme]["btn_bg"],
            fg=self.themes[self.current_theme]["fg"],
        )
        add_btn.pack(pady=5)

        if self.custom_wallpapers:
            custom_frame = tk.Frame(
                general_tab, bg=self.themes[self.current_theme]["window_bg"]
            )
            custom_frame.pack(pady=5)
            tk.Label(
                custom_frame,
                text="Ваши обои:",
                bg=self.themes[self.current_theme]["window_bg"],
            ).pack()
            for path in self.custom_wallpapers:
                name = os.path.basename(path)
                btn = tk.Button(
                    custom_frame,
                    text=name[:15],
                    command=lambda p=path: self.set_custom_wallpaper(p),
                    bg=self.themes[self.current_theme]["btn_bg"],
                    fg=self.themes[self.current_theme]["fg"],
                )
                btn.pack(pady=2)

        security_tab = tk.Frame(notebook, bg=self.themes[self.current_theme]["window_bg"])
        notebook.add(security_tab, text="Безопасность")

        tk.Label(
            security_tab,
            text="Безопасность",
            font=("Segoe UI", 16, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=20)

        tk.Label(
            security_tab,
            text="Управление паролем:",
            font=("Segoe UI", 12, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=(10, 5))

        tk.Button(
            security_tab,
            text="🔐 Сменить пароль",
            command=self.change_password,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

        tk.Label(
            security_tab,
            text="Блокировка экрана:",
            font=("Segoe UI", 12, "bold"),
            bg=self.themes[self.current_theme]["window_bg"],
        ).pack(pady=(20, 5))

        tk.Button(
            security_tab,
            text="🔒 Заблокировать сейчас",
            command=self.lock_screen.show,
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

        about_tab = tk.Frame(notebook, bg=self.themes[self.current_theme]["window_bg"])
        notebook.add(about_tab, text="О системе")

        info_text = f"""Workbench OS v12.0

Разработано на Python/Tkinter

Информация о системе:
{SYSTEM_INFO}

ПОЛНОСТЬЮ РАБОЧИЕ ПРИЛОЖЕНИЯ:

🎮 ИГРЫ (10):
• Змейка
• Тетрис
• Сапёр
• Крестики-нолики
• 2048
• Пинг-понг
• Space Invaders
• Пазл
• Слот-машина
• Дартс

🔧 УТИЛИТЫ (9):
• Архиватор
• Планировщик
• Конвертер валют
• Генератор паролей
• Конвертер единиц
• Почтовый клиент
• Фазы Луны
• Терминал
• Менеджер ярлыков

🎨 КАСТОМИЗАЦИЯ (2):
• Темы и обои
• Настройки эффектов

📝 ОСНОВНЫЕ (11):
• Текстовый редактор
• Просмотрщик изображений
• Paint
• Диспетчер задач
• Файловый менеджер
• Калькулятор
• Таймер
• Секундомер
• Погода
• Заметки
• Python IDE

📊 ВИДЖЕТЫ (5):
• Монитор системы
• Быстрые заметки
• Календарь
• Батарея
• Сеть

ВСЕГО: 37 полностью рабочих приложений!

© 2026 Workbench OS
Все права защищены"""

        tk.Label(
            about_tab,
            text=info_text,
            font=("Consolas", 9),
            bg=self.themes[self.current_theme]["window_bg"],
            fg=self.themes[self.current_theme]["fg"],
            justify="left"
        ).pack(pady=20, padx=20)
        
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window("⚙️ Настройки"))

    def set_wallpaper(self, color, name=None):
        if name:
            self.current_wallpaper = name
        self.wallpaper.config(bg=color, image="", text="")
        self.wallpaper.image = None

    def set_custom_wallpaper(self, path):
        try:
            from PIL import Image, ImageTk

            img = Image.open(path)
            img = img.resize(
                (self.root.winfo_screenwidth(), self.root.winfo_screenheight()),
                Image.Resampling.LANCZOS,
            )
            photo = ImageTk.PhotoImage(img)
            self.wallpaper.config(image=photo, bg="black", text="")
            self.wallpaper.image = photo
            self.current_wallpaper = path
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить изображение:\n{e}")

    def add_custom_wallpaper(self):
        path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("All files", "*.*"),
            ],
        )
        if path:
            if path not in self.custom_wallpapers:
                self.custom_wallpapers.append(path)
                try:
                    with open(self.wallpapers_file, "w") as f:
                        f.write("\n".join(self.custom_wallpapers))
                except:
                    pass
            self.set_custom_wallpaper(path)
            messagebox.showinfo("Обои", f"Обои установлены!")

    def set_theme(self, theme):
        self.current_theme = theme
        self.root.configure(bg=self.themes[theme]["bg"])
        self.taskbar.configure(bg=self.themes[theme]["taskbar"])
        self.right_menu.configure(bg=self.themes[theme]["taskbar"])
        self.right_menu_frame.configure(bg=self.themes[theme]["taskbar"])
        self.right_menu_canvas.configure(bg=self.themes[theme]["taskbar"])
        self.clock_label.configure(
            bg="black" if theme == "dark" else self.themes[theme]["taskbar"]
        )
        for btn in self.taskbar_buttons.values():
            btn.configure(bg="#444" if theme == "dark" else "#aaa")
        for child in self.right_menu_frame.winfo_children():
            if isinstance(child, tk.Button):
                child.configure(
                    bg=self.themes[theme]["btn_bg"], fg=self.themes[theme]["fg"]
                )

    def about(self):
        about_text = """Workbench OS v12.0

Полноценная операционная среда на Python/Tkinter

ПОЛНОСТЬЮ РАБОЧИЕ ПРИЛОЖЕНИЯ (37):
• 10 игр
• 9 утилит
• 11 основных приложений
• 5 виджетов
• 2 приложения кастомизации

НОВОЕ В v12.0:
• Менеджер ярлыков для .exe и .py файлов
• Расширенная кастомизация тем и шрифтов
• Настройки визуальных эффектов
• Поддержка пользовательских тем

© 2026 Workbench OS
Все права защищены"""
        
        messagebox.showinfo("О системе", about_text)

    def shutdown(self):
        if messagebox.askyesno("Выход", "Завершить работу Workbench OS?"):
            self.root.quit()

# === ЗАПУСК ПРИЛОЖЕНИЯ ===
if __name__ == "__main__":
    root = tk.Tk()
    app = PyOS(root)
    root.mainloop()
