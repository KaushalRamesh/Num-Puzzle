import tkinter as tk
from tkinter import messagebox
import random
import os

class PuzzleGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Wooden Puzzle")
        self.root.configure(bg="#8B5A2B")  # Wood-like background
        self.size, self.move_count = 3, 0
        self.high_scores = self.load_high_scores()
        self.tiles, self.buttons = [], []
        self.create_ui()
        self.start_game()

    def create_ui(self):
        style = {'bg': '#8B5A2B', 'fg': 'white', 'font': ('Georgia', 14, 'bold')}
        btn_style = {
            'bg': '#A0522D', 'fg': 'white',
            'activebackground': '#CD853F', 'activeforeground': 'white',
            'relief': 'raised', 'bd': 3, 'font': ('Georgia', 12, 'bold')
        }

        frame = tk.Frame(self.root, bg="#8B5A2B")
        frame.pack(pady=10)

        self.move_label = tk.Label(frame, **style)
        self.score_label = tk.Label(frame, **style)
        self.move_label.grid(row=0, column=0, padx=10)
        self.score_label.grid(row=0, column=1, padx=10)

        tk.Button(frame, text="Shuffle", command=self.shuffle_tiles, **btn_style).grid(row=0, column=2, padx=5)
        tk.Button(frame, text="Restart", command=self.start_game, **btn_style).grid(row=0, column=3, padx=5)

        self.grid_frame = tk.Frame(self.root, bg="#8B5A2B")
        self.grid_frame.pack()

    def start_game(self):
        self.tiles = list(range(1, self.size * self.size)) + [None]
        random.shuffle(self.tiles)
        self.move_count = 0
        self.update_labels()
        self.draw_grid()

    def shuffle_tiles(self):
        random.shuffle(self.tiles)
        self.move_count = 0
        self.update_buttons()
        self.update_labels()

    def draw_grid(self):
        for widget in self.grid_frame.winfo_children(): widget.destroy()
        self.buttons = []
        for i in range(self.size):
            row = []
            for j in range(self.size):
                val = self.tiles[i * self.size + j]
                btn = tk.Button(
                    self.grid_frame,
                    text=str(val) if val else '',
                    font=('Georgia', 20, 'bold'),
                    width=4, height=2,
                    bg='#DEB887', fg='black',
                    activebackground='#D2B48C', activeforeground='black',
                    relief='raised', bd=4,
                    command=lambda i=i, j=j: self.move_tile(i, j)
                )
                btn.grid(row=i, column=j, padx=3, pady=3)
                row.append(btn)
            self.buttons.append(row)

    def move_tile(self, i, j):
        idx, empty = i * self.size + j, self.tiles.index(None)
        ei, ej = divmod(empty, self.size)
        if abs(ei - i) + abs(ej - j) == 1:
            self.tiles[empty], self.tiles[idx] = self.tiles[idx], self.tiles[empty]
            self.move_count += 1
            self.update_buttons()
            self.update_labels()
            if self.tiles[:-1] == list(range(1, self.size * self.size)):
                self.animate_win(0)

    def update_buttons(self):
        for i in range(self.size):
            for j in range(self.size):
                val = self.tiles[i * self.size + j]
                self.buttons[i][j].config(text=str(val) if val else '')

    def update_labels(self):
        self.move_label.config(text=f"Moves: {self.move_count}")
        best = self.high_scores.get(self.size)
        self.score_label.config(text=f"High Score: {best if best is not None else '--'}")

    def animate_win(self, count):
        if count < 6:
            color = '#EEE8AA' if count % 2 == 0 else '#DEB887'
            for row in self.buttons:
                for btn in row:
                    btn.config(bg=color)
            self.root.after(150, lambda: self.animate_win(count + 1))
        else:
            for row in self.buttons:
                for btn in row:
                    btn.config(bg='#DEB887')
            self.show_win_message()

    def show_win_message(self):
        best = self.high_scores.get(self.size)
        new_record = best is None or self.move_count < best
        if new_record:
            self.high_scores[self.size] = self.move_count
            self.save_high_scores()
        self.update_labels()
        msg = f"Solved {self.size}x{self.size} in {self.move_count} moves!"
        msg += "\n🎉 New High Score!" if new_record else f"\n🏆 Best: {best} moves." if best else ""
        messagebox.showinfo("Well Done!", msg)
        if self.size == 3:
            self.size = 4
            self.start_game()

    def load_high_scores(self):
        if not os.path.exists("high_scores.txt"):
            return {3: None, 4: None}
        with open("high_scores.txt", "r") as f:
            lines = f.readlines()
        scores = {}
        for line in lines:
            try:
                size, score = map(int, line.strip().split(":"))
                scores[size] = score
            except:
                continue
        return {3: scores.get(3), 4: scores.get(4)}

    def save_high_scores(self):
        with open("high_scores.txt", "w") as f:
            for size in [3, 4]:
                score = self.high_scores.get(size)
                if score is not None:
                    f.write(f"{size}:{score}\n")

if __name__ == "__main__":
    root = tk.Tk()
    PuzzleGame(root)
    root.mainloop()
