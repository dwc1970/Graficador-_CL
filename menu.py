import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import resolucion # Importamos el módulo resolucion

class FunctionPlotterApp:
    def __init__(self, master):
        self.master = master
        master.title("Graficador de Funciones Simplificado")
        master.geometry("400x450") # Tamaño inicial más pequeño para el menú

        self.selected_option = tk.StringVar(master)

        self.function_options_map = {
            "1. Constante (y = c)": "1",
            "2. Lineal (y = mx + b)": "2",
            "3. Cuadrática (y = ax² + bx + c)": "3",
            "4. Cúbica (y = ax³ + bx² + cx + d)": "4",
            "5. Racional (y = k/x)": "5",
            "6. Radical (y = sqrt(x))": "6",
            "7. Exponencial (y = base^x)": "7",
            "8. Logarítmica (y = log_base(x))": "8",
            "9. Seno (y = sin(x))": "9",
            "10. Coseno (y = cos(x))": "10",
            "11. Tangente (y = tan(x))": "11",
        }
        self.selected_option.set("1")
        self.selected_option_text = tk.StringVar(master)
        self.selected_option_text.set("1. Constante (y = c)")

        self.create_menu_widgets()

        # Atributos para el gráfico, inicialmente no existen
        self.graph_window = None
        self.fig = None
        self.ax = None
        self.canvas = None # Este es el objeto FigureCanvasTkAgg de Matplotlib
        self.canvas_widget = None # Este es el widget de Tkinter obtenido del canvas de Matplotlib
        self.info_label_graph = None # Etiqueta para mensajes en la ventana del gráfico
        self.control_frame_graph = None # Para limpiar los parámetros al cambiar de función


    def create_menu_widgets(self):
        # Frame principal para entradas del menú
        menu_frame = tk.LabelFrame(self.master, text="Selección y Rangos", padx=15, pady=15)
        menu_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # Dropdown para seleccionar la función
        tk.Label(menu_frame, text="Función a graficar:").grid(row=0, column=0, sticky="w", pady=10)
        self.function_menu = tk.OptionMenu(menu_frame, self.selected_option_text,
                                           *self.function_options_map.keys(),
                                           command=self.on_function_selected)
        self.function_menu.grid(row=0, column=1, sticky="ew", pady=10, padx=5)
        self.function_menu.config(width=25) # Ajustar ancho del OptionMenu

        # Rangos de los Ejes
        tk.Label(menu_frame, text="Eje X (Negativo):").grid(row=1, column=0, sticky="w", pady=5)
        self.x_min_entry = tk.Entry(menu_frame)
        self.x_min_entry.insert(0, "-10")
        self.x_min_entry.grid(row=1, column=1, sticky="ew", pady="5", padx=5)

        tk.Label(menu_frame, text="Eje X (Positivo):").grid(row=2, column=0, sticky="w", pady=5)
        self.x_max_entry = tk.Entry(menu_frame)
        self.x_max_entry.insert(0, "10")
        self.x_max_entry.grid(row=2, column=1, sticky="ew", pady="5", padx=5)

        tk.Label(menu_frame, text="Eje Y (Negativo) (Opcional):").grid(row=3, column=0, sticky="w", pady=5)
        self.y_min_entry = tk.Entry(menu_frame)
        self.y_min_entry.grid(row=3, column=1, sticky="ew", pady="5", padx=5)

        tk.Label(menu_frame, text="Eje Y (Positivo) (Opcional):").grid(row=4, column=0, sticky="w", pady=5)
        self.y_max_entry = tk.Entry(menu_frame)
        self.y_max_entry.grid(row=4, column=1, sticky="ew", pady="5", padx=5)

        # Botón para mostrar el gráfico
        graph_button = tk.Button(menu_frame, text="Graficar Función", command=self.show_graph_window)
        graph_button.grid(row=5, column=0, columnspan=2, pady=20)

        # Etiqueta para mensajes de error en el menú principal
        self.menu_info_label = tk.Label(menu_frame, text="", fg="red", wraplength=300, justify="left")
        self.menu_info_label.grid(row=6, column=0, columnspan=2, pady=5)


    def on_function_selected(self, selection_text):
        """Actualiza el valor interno de la opción seleccionada y recrea los parámetros si la ventana del gráfico está abierta."""
        self.selected_option.set(self.function_options_map.get(selection_text, "1"))
        if self.graph_window and self.graph_window.winfo_exists():
            # Si la ventana del gráfico ya está abierta, actualiza los parámetros
            self.create_param_entries(self.control_frame_graph)
            # Y si es posible, intenta graficar con los nuevos parámetros (o valores por defecto)
            self.calculate_and_plot()


    def show_graph_window(self):
        """Crea una nueva ventana para mostrar los parámetros y el gráfico."""
        self.menu_info_label.config(text="") # Limpiar mensajes previos del menú

        # Validar rangos X e Y antes de abrir la ventana de graficación
        try:
            x_min = float(self.x_min_entry.get())
            x_max = float(self.x_max_entry.get())
            if x_min >= x_max:
                self.menu_info_label.config(text="Error: El valor del Eje X (Negativo) debe ser menor que el del Eje X (Positivo).")
                return

            y_min_str = self.y_min_entry.get().strip()
            y_max_str = self.y_max_entry.get().strip()

            y_min_plot = float(y_min_str) if y_min_str else None
            y_max_plot = float(y_max_str) if y_max_str else None

            if y_min_plot is not None and y_max_plot is not None and y_min_plot >= y_max_plot:
                self.menu_info_label.config(text="Error: El valor del Eje Y (Negativo) debe ser menor que el del Eje Y (Positivo).")
                return

        except ValueError:
            self.menu_info_label.config(text="Error: Ingrese números válidos para los rangos de los ejes X e Y (si los usa).")
            return

        # Si ya hay una ventana de gráfico abierta, la cerramos
        if self.graph_window and self.graph_window.winfo_exists():
            self.graph_window.destroy()

        self.graph_window = tk.Toplevel(self.master)
        self.graph_window.title(f"Gráfico de Función: {self.selected_option_text.get()}")
        self.graph_window.geometry("800x700")
        self.graph_window.protocol("WM_DELETE_WINDOW", self.on_graph_window_close) # Manejar el cierre de la ventana

        # Frame para parámetros y botón de graficar en la nueva ventana
        self.control_frame_graph = tk.LabelFrame(self.graph_window, text="Parámetros de la Función", padx=10, pady=10)
        self.control_frame_graph.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        self.param_labels = []
        self.param_entries = []
        self.create_param_entries(self.control_frame_graph) # Crear entradas de parámetros en la nueva ventana

        # Botón para graficar en la nueva ventana
        plot_button_graph = tk.Button(self.control_frame_graph, text="Actualizar Gráfico", command=self.calculate_and_plot)
        # Posiciona el botón debajo de los parámetros
        plot_button_graph.grid(row=len(self.param_entries), column=0, columnspan=2, pady=10)


        # Mensaje adicional (dominio, asíntotas, etc.) en la ventana del gráfico
        self.info_label_graph = tk.Label(self.control_frame_graph, text="", fg="darkgreen", wraplength=500, justify="left")
        self.info_label_graph.grid(row=len(self.param_entries) + 1, column=0, columnspan=2, pady=5)


        # Configuración del gráfico (Matplotlib)
        # Asegurarse de que el gráfico anterior se cierre correctamente
        if self.fig:
            plt.close(self.fig)
        self.fig, self.ax = plt.subplots(figsize=(7, 6))

        # IMPORTANT: Aquí se corrige el error de 'draw'
        # self.canvas es el objeto FigureCanvasTkAgg, que tiene el método .draw()
        # self.canvas_widget es el widget de Tkinter asociado, que NO tiene .draw()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_window)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Graficar la función al abrir la ventana (con valores por defecto si los hay)
        self.calculate_and_plot()

    def on_graph_window_close(self):
        """Maneja el cierre de la ventana del gráfico."""
        if self.fig:
            plt.close(self.fig) # Cierra la figura de Matplotlib para liberar memoria
        self.graph_window.destroy()
        self.graph_window = None # Reinicia la referencia para futuras aperturas

    def create_param_entries(self, parent_frame):
        """Borra las entradas de parámetros existentes y crea nuevas según la función."""
        # Limpiar cualquier widget previo en el frame
        for widget in parent_frame.winfo_children():
            widget.destroy()

        self.param_labels = []
        self.param_entries = []

        option_val = self.selected_option.get()
        params_info = {
            "1": ["c"],                  # Constante
            "2": ["m", "b"],             # Lineal
            "3": ["a", "b", "c"],        # Cuadrática
            "4": ["a", "b", "c", "d"],   # Cúbica
            "5": ["k"],                  # Racional
            "6": [],                     # Radical
            "7": ["base"],               # Exponencial
            "8": ["base"],               # Logarítmica
            "9": [],                     # Seno
            "10": [],                    # Coseno
            "11": [],                    # Tangente
        }

        row_idx = 0
        if option_val in params_info:
            if params_info.get(option_val): # Solo si hay parámetros para esta función
                for param_name in params_info.get(option_val):
                    label = tk.Label(parent_frame, text=f"Parámetro '{param_name}':")
                    label.grid(row=row_idx, column=0, sticky="w", pady=2)
                    entry = tk.Entry(parent_frame)
                    entry.grid(row=row_idx, column=1, sticky="ew", pady=2, padx=5)
                    self.param_labels.append(label)
                    self.param_entries.append(entry)
                    # Añadir valores por defecto
                    if param_name == 'c': entry.insert(0, "1")
                    elif param_name == 'm': entry.insert(0, "1")
                    elif param_name == 'b': entry.insert(0, "0")
                    elif param_name == 'a': entry.insert(0, "1")
                    elif param_name == 'k': entry.insert(0, "1")
                    elif param_name == 'base': entry.insert(0, "2")
                    row_idx += 1
            else: # Si la función no requiere parámetros
                tk.Label(parent_frame, text="Esta función no requiere\nparámetros adicionales.").grid(row=0, column=0, columnspan=2, pady=5)
        else:
            tk.Label(parent_frame, text="Función no reconocida.").grid(row=0, column=0, columnspan=2)

        # Re-posicionar el botón de graficar después de actualizar los parámetros
        # Primero, eliminamos el botón existente para evitar duplicados
        # No es necesario eliminar si lo creamos siempre de nuevo en show_graph_window
        # Solo asegúrate de que el botón se posicione correctamente.
        # Aquí, en `create_param_entries`, solo limpiamos y creamos las entradas de parámetros.
        # El botón de graficar se crea y se posiciona en `show_graph_window` una única vez,
        # o, si lo vas a mover, asegúrate de que su fila se calcule dinámicamente.
        # En este caso, el botón ya está fuera de este método en show_graph_window,
        # así que nos aseguramos de que los `row_idx` para los parámetros sean correctos.


    def calculate_and_plot(self):
        """Recoge los datos de la GUI, calcula y plotea la función."""
        # Asegúrate de que self.ax y self.canvas existan antes de intentar usarlos
        if not self.ax or not self.canvas: # **Corrección:** Verifica self.canvas, no self.canvas_widget
            messagebox.showerror("Error Interno", "El área de graficación no está inicializada correctamente.")
            return

        opcion = self.selected_option.get()
        params_str = [entry.get() for entry in self.param_entries]
        params = []
        try:
            # Intentar convertir todos los parámetros a float
            for p_str in params_str:
                params.append(float(p_str))
        except ValueError:
            messagebox.showerror("Error de Parámetros", "Por favor, ingrese números válidos para todos los parámetros de la función.")
            if self.info_label_graph:
                self.info_label_graph.config(text="Error: Ingrese números válidos para los parámetros.", fg="red")
            return

        try:
            x_min = float(self.x_min_entry.get())
            x_max = float(self.x_max_entry.get())
            # La validación x_min < x_max ya se hizo al abrir la ventana

            y_min_str = self.y_min_entry.get().strip()
            y_max_str = self.y_max_entry.get().strip()

            y_min_plot = float(y_min_str) if y_min_str else None
            y_max_plot = float(y_max_str) if y_max_str else None
            # La validación y_min < y_max ya se hizo al abrir la ventana

        except ValueError:
            # Este error ya debería ser capturado al validar la entrada principal, pero se deja por seguridad
            messagebox.showerror("Error de Entrada", "Por favor, ingrese números válidos para los rangos de los ejes X e Y (si los usa).")
            if self.info_label_graph:
                self.info_label_graph.config(text="Error: Ingrese números válidos para los rangos.", fg="red")
            return

        # Limpiar el gráfico actual antes de dibujar el nuevo
        self.ax.clear()
        self.ax.set_title("") # Limpiar título si el módulo resolucion lo establece
        self.ax.set_xlabel("")
        self.ax.set_ylabel("")

        # Llamar a la función de ploteo del módulo 'resolucion'
        # Es crucial que resolucion.plotear_funcion limpie y configure el ax,
        # y que NO intente llamar a .draw() o .show() en matplotlib,
        # ya que la GUI de Tkinter maneja el ciclo de eventos.
        success, message = resolucion.plotear_funcion(opcion, params, x_min, x_max, y_min_plot, y_max_plot, self.ax)

        if success:
            if self.info_label_graph:
                self.info_label_graph.config(text=message, fg="darkgreen")
            # **La corrección clave aquí:** Llama a draw() en el objeto FigureCanvasTkAgg
            self.canvas.draw()
        else:
            if self.info_label_graph:
                self.info_label_graph.config(text=message, fg="red")
            messagebox.showerror("Error de Graficación", message)
            # Asegúrate de limpiar el gráfico si hubo un error para que no se muestre nada incorrecto
            self.ax.clear()
            self.canvas.draw() # Redibuja el canvas vacío o con error

# --- Ejecución de la Aplicación ---
if __name__ == "__main__":
    root = tk.Tk()
    app = FunctionPlotterApp(root)
    root.mainloop()