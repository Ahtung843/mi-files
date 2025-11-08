import tkinter as tk
from tkinter import ttk  # Для стилизованных виджетов
from tkinter import simpledialog, messagebox

class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("My Awesome App")
        self.geometry("600x800")
        self.resizable(False, False)  # Запрет изменения размера окна
        self.configure(bg="#f0f0f0") # Light grey background

        self.style = ttk.Style(self)
        self.style.theme_use("clam")  # Или "alt", "default", "classic" для другого вида

        self.create_widgets()

    def create_widgets(self):
        # Style
        self.style.configure("TButton",
                             padding=6,
                             relief="raised",
                             background="#4CAF50", # Green
                             foreground="white",
                             font=("Arial", 12))
        self.style.map("TButton",
                       background=[("active", "#388E3C")]) # Darker green on hover
        self.style.configure("TLabel", background="#f0f0f0", font=("Arial", 12))
        self.style.configure("TEntry", padding=5, font=("Arial", 12))


        # Input Field
        self.input_label = ttk.Label(self, text="Enter your data:")
        self.input_label.pack(pady=(50, 10))

        self.input_var = tk.StringVar()
        self.input_entry = ttk.Entry(self, textvariable=self.input_var, width=40)
        self.input_entry.pack(pady=10)

        # Run Button
        self.run_button = ttk.Button(self, text="Run", command=self.run_process)
        self.run_button.pack(pady=30)

        # Пример Label для placeholder (его закроем, когда откроем окно вывода)
        self.placeholder_label = ttk.Label(self, text="Click 'Run' to see the output.")
        self.placeholder_label.pack(pady=20)


    def run_process(self):
        input_data = self.input_var.get()
        # Здесь должна быть логика обработки введенных данных
        # Например, вызов какой-то функции
        processed_data = self.process_data(input_data) # Замените на вашу функцию!

        self.show_output_window(processed_data)


    def process_data(self, data):
      """
      Замените этот метод своей логикой обработки данных.
      В данном примере, просто возвращает введенные данные в верхнем регистре.
      """
      return data.upper()

    def show_output_window(self, output_data):
        # Create a Toplevel window (a new window independent of the main window)
        self.output_window = tk.Toplevel(self)  # Attach to the main window for better management
        self.output_window.title("Output")
        self.output_window.geometry("400x300")  # Smaller window size
        self.output_window.configure(bg="#e0e0e0") # Lighter grey background

        # Output Text (using a Text widget for potentially multi-line output)
        self.output_text = tk.Text(self.output_window, wrap=tk.WORD, height=10, width=40,
                                    bg="white", fg="black", font=("Arial", 12))
        self.output_text.insert(tk.END, output_data)  # Insert the output
        self.output_text.config(state=tk.DISABLED) # Make it read-only
        self.output_text.pack(padx=20, pady=20)

        # Style the Scrollbar (optional, but good practice)
        scrollbar = ttk.Scrollbar(self.output_window, orient="vertical", command=self.output_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text["yscrollcommand"] = scrollbar.set

        # Close button (optional)
        close_button = ttk.Button(self.output_window, text="Close", command=self.output_window.destroy)
        close_button.pack(pady=10)
        self.placeholder_label.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()
