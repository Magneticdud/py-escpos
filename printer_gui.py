import tkinter as tk
from tkinter import messagebox, ttk
from escpos.printer import Network, Dummy
import sys

class PrinterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ESC/POS Text Printer")
        self.root.geometry("500x600")
        self.root.configure(bg="#f0f0f0")

        # Font Fallbacks
        self.main_font = ("Segoe UI", 10)
        self.header_font = ("Segoe UI", 16, "bold")
        self.code_font = ("Consolas", 11)

        # Basic platform detection for fonts
        import platform
        current_os = platform.system()
        if current_os == "Darwin": # macOS
            self.main_font = ("Helvetica Neue", 12)
            self.header_font = ("Helvetica Neue", 18, "bold")
            self.code_font = ("Menlo", 12)
        elif current_os == "Linux":
            self.main_font = ("DejaVu Sans", 10)
            self.header_font = ("DejaVu Sans", 16, "bold")
            self.code_font = ("DejaVu Sans Mono", 11)

        # Style Configuration
        self.style = ttk.Style()
        self.style.configure("TButton", font=self.main_font)
        self.style.configure("TLabel", font=self.main_font, background="#f0f0f0")
        self.style.configure("TCheckbutton", background="#f0f0f0")

        self.setup_ui()

    def setup_ui(self):
        # Header
        header = tk.Label(self.root, text="Thermal Printer Control", font=self.header_font, bg="#2c3e50", fg="white", pady=10)
        header.pack(fill=tk.X)

        # Main Container
        container = tk.Frame(self.root, padx=20, pady=20, bg="#f0f0f0")
        container.pack(fill=tk.BOTH, expand=True)

        # Printer Settings
        settings_frame = tk.LabelFrame(container, text=" Printer Settings ", padx=10, pady=10, bg="#f0f0f0", font=self.main_font + ("bold",))
        settings_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(settings_frame, text="IP Address:", bg="#f0f0f0").grid(row=0, column=0, sticky=tk.W)
        self.ip_entry = ttk.Entry(settings_frame)
        self.ip_entry.insert(0, "192.168.10.9")
        self.ip_entry.grid(row=0, column=1, padx=10, sticky=tk.EW)

        self.dummy_var = tk.BooleanVar(value=False)
        self.dummy_check = ttk.Checkbutton(settings_frame, text="Dummy Mode", variable=self.dummy_var)
        self.dummy_check.grid(row=0, column=2, padx=10)

        settings_frame.columnconfigure(1, weight=1)

        # Text Input
        tk.Label(container, text="Text to Print (one line per row):", bg="#f0f0f0", font=self.main_font + ("bold",)).pack(anchor=tk.W)
        self.text_input = tk.Text(container, height=10, font=self.code_font, undo=True)
        self.text_input.pack(fill=tk.BOTH, expand=True, pady=(5, 15))
        self.text_input.insert("1.0", "LINE 1: Standard\nLINE 2: DOUBLE SIZE\nLINE 3: Standard")

        # Double Size Line Selection
        size_frame = tk.Frame(container, bg="#f0f0f0")
        size_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(size_frame, text="Line index for Double Size (1-based):", bg="#f0f0f0").pack(side=tk.LEFT)
        self.line_spin = tk.Spinbox(size_frame, from_=0, to=100, width=5)
        self.line_spin.delete(0, "end")
        self.line_spin.insert(0, "1")
        self.line_spin.pack(side=tk.LEFT, padx=10)
        tk.Label(size_frame, text="(0 = none)", bg="#f0f0f0", font=("Segoe UI", 8, "italic")).pack(side=tk.LEFT)

        # Action Buttons
        btn_frame = tk.Frame(container, bg="#f0f0f0")
        btn_frame.pack(fill=tk.X)

        self.print_btn = tk.Button(btn_frame, text="PRINT NOW", command=self.print_text, 
                                   bg="#27ae60", fg="white", font=self.main_font + ("bold",), 
                                   padx=20, pady=10, cursor="hand2", relief=tk.FLAT)
        self.print_btn.pack(side=tk.RIGHT)

    def print_text(self):
        ip = self.ip_entry.get().strip()
        is_dummy = self.dummy_var.get()
        text_content = self.text_input.get("1.0", tk.END).strip()
        
        try:
            line_to_double = int(self.line_spin.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid line index")
            return

        if not text_content:
            messagebox.showwarning("Warning", "Text is empty")
            return

        lines = text_content.split('\n')

        try:
            if is_dummy:
                p = Dummy()
            else:
                p = Network(ip, port=9100)

            # 1. Disable Chinese mode (FS .)
            p._raw(b'\x1c\x2e')

            # 2. Set code page to CP858 (Page 19)
            p.charcode('CP858')

            # Basic setup
            p.profile.media['width']['pixels'] = 576
            p.profile.media['width']['mm'] = 80

            for i, line in enumerate(lines, 1):
                if i == line_to_double:
                    # Method: Raw GS ! (Select character size)
                    # 0x11 = Double Width (1) and Double Height (1)
                    # 0x00 = Normal size
                    p._raw(b'\x1d\x21\x11') 
                    p.set(bold=True)
                    p.text(line + "\n")
                    p.set(bold=False)
                    p._raw(b'\x1d\x21\x00') # Reset to normal
                else:
                    p.text(line + "\n")

            p.cut()

            if is_dummy:
                print("\n--- Dummy Output ---")
                print(f"Generated {len(p.output)} bytes of commands.")
                messagebox.showinfo("Success", f"Print successful in Dummy Mode!\nCheck terminal for byte count.")
            else:
                messagebox.showinfo("Success", "Print job sent to printer!")

        except Exception as e:
            messagebox.showerror("Printer Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = PrinterGUI(root)
    root.mainloop()
