import tkinter as tk
from tkinter import messagebox
import random
import copy
import os
import subprocess
import sys

class CompactPerfectSudoku:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku")
        self.root.geometry("550x680")
        self.root.configure(bg="#ffffff")
        
        self.solution_grid = [[0]*9 for _ in range(9)]
        self.player_grid = [[0]*9 for _ in range(9)]
        self.fixed_clues = [[False]*9 for _ in range(9)]
        self.error_tracker = [[False]*9 for _ in range(9)]
        
        self.selected_row = None
        self.selected_col = None
        
        self.build_ui_layout()
        self.generate_puzzle("Medium")

    def build_ui_layout(self):
        self.main_frame = tk.Frame(self.root, bg="#ffffff")
        self.main_frame.pack(expand=True, fill="both", padx=15, pady=10)
        
        header = tk.Label(self.main_frame, text="SUDOKU", font=("Arial", 18, "bold"), fg="#000000", bg="#ffffff")
        header.pack(pady=(0, 10))
        
        self.board_canvas = tk.Canvas(self.main_frame, width=450, height=450, bg="#ffffff", highlightthickness=0)
        self.board_canvas.pack()
        
        self.board_canvas.bind("<Button-1>", self.on_canvas_click)
        self.root.bind("<Key>", self.on_keyboard_type)
        
        control_bar = tk.Frame(self.main_frame, bg="#ffffff")
        control_bar.pack(fill="x", pady=15)
        
        control_bar.columnconfigure((0, 1, 2, 3), weight=1, uniform="equal")
        
        self.diff_var = tk.StringVar(value="Medium")
        diff_dropdown = tk.OptionMenu(control_bar, self.diff_var, "Easy", "Medium", "Hard")
        diff_dropdown.configure(bg="#ffffff", fg="#000000", activebackground="#f0f0f0", font=("Arial", 9, "bold"), relief="solid", bd=1, highlightthickness=0)
        diff_dropdown["menu"].configure(bg="#ffffff", fg="#000000", font=("Arial", 9))
        diff_dropdown.grid(row=0, column=0, padx=3, sticky="ew")
        
        btn_opts = {"bg": "#000000", "fg": "#ffffff", "activebackground": "#333333", "activeforeground": "#ffffff", "font": ("Arial", 9, "bold"), "bd": 1, "relief": "solid", "pady": 6, "cursor": "hand2"}
        
        tk.Button(control_bar, text="New Game", command=lambda: self.generate_puzzle(self.diff_var.get()), **btn_opts).grid(row=0, column=1, padx=3, sticky="ew")
        tk.Button(control_bar, text="Check Board", command=self.run_validation_check, **btn_opts).grid(row=0, column=2, padx=3, sticky="ew")
        tk.Button(control_bar, text="Print Board", command=self.execute_silent_hardware_print, bg="#0066cc", fg="#ffffff", activebackground="#004499", font=("Arial", 9, "bold"), bd=1, relief="solid", pady=6, cursor="hand2").grid(row=0, column=3, padx=3, sticky="ew")

    def check_valid_placement(self, matrix, row, col, val):
        for i in range(9):
            if matrix[row][i] == val or matrix[i][col] == val:
                return False
        br, bc = row - row % 3, col - col % 3
        for r_idx in range(3):
            for c_idx in range(3):
                if matrix[br + r_idx][bc + c_idx] == val:
                    return False
        return True

    def recursive_solver(self, matrix):
        for r in range(9):
            for c in range(9):
                if matrix[r][c] == 0:
                    options = list(range(1, 10))
                    random.shuffle(options)
                    for val in options:
                        if self.check_valid_placement(matrix, r, c, val):
                            matrix[r][c] = val
                            if self.recursive_solver(matrix):
                                return True
                            matrix[r][c] = 0
                    return False
        return True

    def generate_puzzle(self, tier):
        base = [[0]*9 for _ in range(9)]
        self.recursive_solver(base)
        self.solution_grid = copy.deepcopy(base)
        self.player_grid = copy.deepcopy(base)
        
        masks = {"Easy": 32, "Medium": 45, "Hard": 54}
        removals = masks.get(tier, 45)
        
        positions = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(positions)
        
        for i in range(removals):
            r, c = positions[i]
            self.player_grid[r][c] = 0
            
        for r in range(9):
            for c in range(9):
                self.fixed_clues[r][c] = (self.player_grid[r][c] != 0)
                
        self.selected_row, self.selected_col = None, None
        self.error_tracker = [[False]*9 for _ in range(9)]
        self.render_canvas_graphics()

    def render_canvas_graphics(self):
        self.board_canvas.delete("all")
        cw = 50
        
        for r in range(9):
            for c in range(9):
                x1, y1 = c * cw, r * cw
                x2, y2 = x1 + cw, y1 + cw
                
                if self.error_tracker[r][c]:
                    bg = "#ffe6e6"
                elif r == self.selected_row and c == self.selected_col:
                    bg = "#e6f2ff"
                else:
                    bg = "#ffffff"
                    
                self.board_canvas.create_rectangle(x1, y1, x2, y2, fill=bg, outline="")
                
                num = self.player_grid[r][c]
                if num != 0:
                    if self.error_tracker[r][c]:
                        text_color = "#cc0000"
                        font_style = ("Arial", 15, "bold")
                    elif self.fixed_clues[r][c]:
                        text_color = "#000000"
                        font_style = ("Arial", 15, "bold")
                    else:
                        text_color = "#0066cc"
                        font_style = ("Arial", 15)
                        
                    self.board_canvas.create_text(x1 + 25, y1 + 25, text=str(num), font=font_style, fill=text_color)

        for i in range(10):
            w = 4 if i % 3 == 0 else 1
            color = "#000000" if i % 3 == 0 else "#cccccc"
            
            self.board_canvas.create_line(i * cw, 0, i * cw, 450, fill=color, width=w)
            self.board_canvas.create_line(0, i * cw, 450, i * cw, fill=color, width=w)

    def on_canvas_click(self, event):
        cw = 50
        r, c = event.y // cw, event.x // cw
        if 0 <= r < 9 and 0 <= c < 9:
            self.selected_row, self.selected_col = r, c
        self.render_canvas_graphics()

    def on_keyboard_type(self, event):
        if self.selected_row is None or self.selected_col is None:
            return
        r, c = self.selected_row, self.selected_col
        
        if self.fixed_clues[r][c]:
            return
            
        if event.char in "123456789":
            self.player_grid[r][c] = int(event.char)
            self.error_tracker[r][c] = False
        elif event.keysym in ["BackSpace", "Delete"]:
            self.player_grid[r][c] = 0
            self.error_tracker[r][c] = False
            
        self.render_canvas_graphics()

    def run_validation_check(self):
        incorrect_flag = False
        empty_flag = False
        self.error_tracker = [[False]*9 for _ in range(9)]
        
        for r in range(9):
            for c in range(9):
                val = self.player_grid[r][c]
                if val == 0:
                    empty_flag = True
                elif val != self.solution_grid[r][c]:
                    self.error_tracker[r][c] = True
                    incorrect_flag = True
                    
        self.render_canvas_graphics()
        
        if incorrect_flag:
            messagebox.showwarning("System Checker", "Incorrect!")
        elif empty_flag:
            messagebox.showinfo("System Checker", "Everything correct so far.")
        else:
            messagebox.showinfo("System Checker", "Congratulations! The puzzle has been solved!")

    def execute_silent_hardware_print(self):
        txt_file = os.path.abspath("sudoku_print.txt")
        with open(txt_file, "w") as f:
            f.write("  SUDOKU PUZZLE OUTPUT\n")
            f.write("  +-------+-------+-------+\n")
            for r in range(9):
                row_str = "  | "
                for c in range(9):
                    val = self.player_grid[r][c]
                    row_str += (str(val) if val != 0 else ".") + " "
                    if (c + 1) % 3 == 0:
                        row_str += "| "
                f.write(row_str + "\n")
                if (r + 1) % 3 == 0:
                    f.write("  +-------+-------+-------+\n")
        
        try:
            if sys.platform == "win32":
                os.startfile(txt_file, "print")
            elif sys.platform == "darwin":
                subprocess.run(["lp", txt_file], check=True)
            else:
                subprocess.run(["lpr", txt_file], check=True)
                
            messagebox.showinfo("Print Task", "Sent straight to your hardware printer queue successfully!")
        except Exception as e:
            messagebox.showerror("Print Error", f"Hardware communication failure:\n{str(e)}")

if __name__ == "__main__":
    main_root = tk.Tk()
    app = CompactPerfectSudoku(main_root)
    main_root.mainloop()
