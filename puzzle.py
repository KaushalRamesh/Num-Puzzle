import tkinter as tk
from tkinter import messagebox
import random
import os


class PuzzleGame:
    def __init__(self, root):
        """Initialize the Wooden Puzzle Game."""
        self.root = root
        self.root.title("Wooden Puzzle")
        self.root.configure(bg="#8B5A2B")  # Wood-like background

        # Game state
        self.size = 3
        self.move_count = 0
        self.tiles = []
        self.buttons = []

        # Load saved scores
        self.high_scores = self.load_high_scores()

        # Build UI and start the first game
        self.create_ui()
        self.start_game()

    def create_ui(self):
        """Set up the interface with labels, buttons, and puzzle grid."""
        # Label style
        label_style = {
            'bg': '#8B5A2B',
            'fg': 'white',
            'font': ('Georgia', 14, 'bold')
        }

        # Button style
        button_style = {
            'bg': '#A0522D',
            'fg': 'white',
            'activebackground': '#CD853F',
            'activeforeground': 'white',
            'relief': 'raised',
            'bd': 3,
            'font': ('Georgia', 12, 'bold')
        }

        # Top frame for controls and stats
        control_frame = tk.Frame(self.root, bg="#8B5A2B")
        control_frame.pack(pady=10)

        # Move counter and high score labels
        self.move_label = tk.Label(control_frame, **label_style)
        self.score_label = tk.Label(control_frame, **label_style)
        self.move_label.grid(row=0, column=0, padx=10)
        self.score_label.grid(row=0, column=1, padx=10)

        # Shuffle and Restart buttons
        tk.Button(control_frame, text="Shuffle", command=self.shuffle_tiles, **button_style).grid(row=0, column=2, padx=5)
        tk.Button(control_frame, text="Restart", command=self.start_game, **button_style).grid(row=0, column=3, padx=5)

        # Puzzle grid frame
        self.grid_frame = tk.Frame(self.root, bg="#8B5A2B")
        self.grid_frame.pack()

    def start_game(self):
        """Start a new puzzle game with randomized tiles."""
        # Tiles: numbers plus a blank space (None)
        self.tiles = list(range(1, self.size * self.size)) + [None]
        random.shuffle(self.tiles)

        self.move_count = 0
        self.update_labels()
        self.draw_grid()

    def shuffle_tiles(self):
        """Shuffle tiles without restarting the game."""
        random.shuffle(self.tiles)
        self.move_count = 0
        self.update_buttons()
        self.update_labels()

    def draw_grid(self):
        """Draw the grid of buttons representing puzzle tiles."""
        # Clear previous buttons
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.buttons = []

        # Create new buttons
        for row_index in range(self.size):
            row_buttons = []
            for col_index in range(self.size):
                value = self.tiles[row_index * self.size + col_index]
                tile_text = str(value) if value else ''

                # Create tile button
                btn = tk.Button(
                    self.grid_frame,
                    text=tile_text,
                    font=('Georgia', 20, 'bold'),
                    width=4, height=2,
                    bg='#DEB887', fg='black',
                    activebackground='#D2B48C', activeforeground='black',
                    relief='raised', bd=4,
                    command=lambda i=row_index, j=col_index: self.move_tile(i, j)
                )
                btn.grid(row=row_index, column=col_index, padx=3, pady=3)
                row_buttons.append(btn)

            self.buttons.append(row_buttons)

    def move_tile(self, row, col):
        """Attempt to move a tile if adjacent to the blank space."""
        tile_index = row * self.size + col
        empty_index = self.tiles.index(None)
        empty_row, empty_col = divmod(empty_index, self.size)

        # Check if the tile is next to the empty space
        if abs(empty_row - row) + abs(empty_col - col) == 1:
            # Swap tile and empty space
            self.tiles[empty_index], self.tiles[tile_index] = self.tiles[tile_index], self.tiles[empty_index]
            self.move_count += 1

            self.update_buttons()
            self.update_labels()

            # Check for win condition
            if self.tiles[:-1] == list(range(1, self.size * self.size)):
                self.animate_win(0)

    def update_buttons(self):
        """Refresh tile labels after a move."""
        for i in range(self.size):
            for j in range(self.size):
                value = self.tiles[i * self.size + j]
                self.buttons[i][j].config(text=str(value) if value else '')

    def update_labels(self):
        """Update move counter and high score labels."""
        self.move_label.config(text=f"Moves: {self.move_count}")
        best_score = self.high_scores.get(self.size)
        self.score_label.config(text=f"High Score: {best_score if best_score is not None else '--'}")

    def animate_win(self, step):
        """Flash tile colors when the puzzle is solved."""
        if step < 6:
            # Alternate colors for animation
            color = '#EEE8AA' if step % 2 == 0 else '#DEB887'
            for row in self.buttons:
                for btn in row:
                    btn.config(bg=color)
            self.root.after(150, lambda: self.animate_win(step + 1))
        else:
            # Reset colors and show message
            for row in self.buttons:
                for btn in row:
                    btn.config(bg='#DEB887')
            self.show_win_message()

    def show_win_message(self):
        """Display a congratulatory message when the puzzle is solved."""
        best_score = self.high_scores.get(self.size)
        new_record = best_score is None or self.move_count < best_score

        if new_record:
            self.high_scores[self.size] = self.move_count
            self.save_high_scores()

        self.update_labels()

        message = f"Solved {self.size}x{self.size} in {self.move_count} moves!"
        if new_record:
            message += "\n🎉 New High Score!"
        elif best_score:
            message += f"\n🏆 Best: {best_score} moves."

        messagebox.showinfo("Well Done!", message)

        # Increase difficulty automatically
        if self.size == 3:
            self.size = 4
            self.start_game()

    def load_high_scores(self):
        """Read high scores from file, return a dictionary."""
        if not os.path.exists("high_scores.txt"):
            return {3: None, 4: None}

        scores = {}
        with open("high_scores.txt", "r") as f:
            for line in f:
                try:
                    size, score = map(int, line.strip().split(":"))
                    scores[size] = score
                except ValueError:
                    continue

        return {3: scores.get(3), 4: scores.get(4)}

    def save_high_scores(self):
        """Save current high scores to a file."""
        with open("high_scores.txt", "w") as f:
            for size in [3, 4]:
                score = self.high_scores.get(size)
                if score is not None:
                    f.write(f"{size}:{score}\n")


if __name__ == "__main__":
    root = tk.Tk()
    PuzzleGame(root)
    root.mainloop()
