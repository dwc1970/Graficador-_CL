# resolucion.py
import numpy as np
import matplotlib.pyplot as plt


def plotear_funcion(opcion, params, x_min, x_max, y_min_plot, y_max_plot, ax):
    """
    Plotea una función dada una opción y parámetros.
    Modifica el objeto 'ax' de Matplotlib.
    NO debe llamar a plt.show() ni ax.clear() ni canvas.draw().
    Retorna (True, "Mensaje de éxito") o (False, "Mensaje de error").
    """
    x = np.linspace(x_min, x_max, 500)
    y = None
    title = ""
    info_message = ""
    domain_issue = False

    try:
        if opcion == "1":  # Constante (y = c)
            c = params[0]
            y = np.full_like(x, c)
            title = f"Función Constante: y = {c}"
            info_message = "Dominio: Todos los reales. Rango: {y | y = c}"
        elif opcion == "2":  # Lineal (y = mx + b)
            m = params[0]
            b = params[1]
            y = m * x + b
            title = f"Función Lineal: y = {m}x + {b}"
            info_message = "Dominio y Rango: Todos los reales."
        elif opcion == "3":  # Cuadrática (y = ax² + bx + c)
            a = params[0]
            b = params[1]
            c = params[2]
            y = a * x ** 2 + b * x + c
            title = f"Función Cuadrática: y = {a}x² + {b}x + {c}"
            if a == 0:
                info_message = "Esta es una función lineal, no cuadrática."
            else:
                xv = -b / (2 * a)
                yv = a * xv ** 2 + b * xv + c
                info_message = f"Dominio: Todos los reales.\nVértice: ({xv:.2f}, {yv:.2f})."
                if a > 0:
                    info_message += f"\nRango: [ {yv:.2f}, ∞)"
                else:
                    info_message += f"\nRango: (-∞, {yv:.2f} ]"
        elif opcion == "4":  # Cúbica (y = ax³ + bx² + cx + d)
            a = params[0]
            b = params[1]
            c = params[2]
            d = params[3]
            y = a * x ** 3 + b * x ** 2 + c * x + d
            title = f"Función Cúbica: y = {a}x³ + {b}x² + {c}x + {d}"
            info_message = "Dominio y Rango: Todos los reales."
        elif opcion == "5":  # Racional (y = k/x)
            k = params[0]
            if k == 0:
                return False, "Error: El parámetro 'k' no puede ser cero para la función racional k/x."

            # Manejo de la asíntota vertical en x=0
            # Evita divisiones por cero y puntos que causen líneas verticales incorrectas
            x_plot = x[x != 0]  # Elimina el 0 si está presente
            if 0 > x_min and 0 < x_max:
                # Si el 0 está en el rango, dividimos el array para evitar la asíntota
                x_neg = x[x < 0]
                x_pos = x[x > 0]
                y_neg = k / x_neg
                y_pos = k / x_pos
                ax.plot(x_neg, y_neg, color='blue')
                ax.plot(x_pos, y_pos, color='blue')
                ax.axvline(x=0, color='gray', linestyle='--', label='As. Vertical x=0')  # Asíntota vertical
            else:
                y = k / x
                ax.plot(x, y, color='blue')

            title = f"Función Racional: y = {k}/x"
            info_message = "Dominio: Todos los reales excepto x=0.\nAsintota Vertical: x=0. Asintota Horizontal: y=0."
            y = None  # Ya se graficó por separado
        elif opcion == "6":  # Radical (y = sqrt(x))
            # numpy.sqrt maneja bien los negativos, pero los convierte en NaN,
            # lo que matplotlib ignorará. Podríamos filtrar explícitamente.
            if x_min < 0:
                x_valid = x[x >= 0]
                y = np.sqrt(x_valid)
                if x_valid.size < len(x):
                    domain_issue = True
            else:
                y = np.sqrt(x)
            title = "Función Radical: y = sqrt(x)"
            info_message = "Dominio: x ≥ 0. Rango: y ≥ 0."
            if domain_issue:
                info_message += "\nAdvertencia: El dominio de la función empieza en x=0. La parte negativa del eje X no se graficará."
        elif opcion == "7":  # Exponencial (y = base^x)
            base = params[0]
            if base <= 0 or base == 1:
                return False, "Error: La base debe ser un número positivo diferente de 1 para la función exponencial."
            y = base ** x
            title = f"Función Exponencial: y = {base}^x"
            info_message = "Dominio: Todos los reales. Rango: y > 0.\nAsintota Horizontal: y=0."
        elif opcion == "8":  # Logarítmica (y = log_base(x))
            base = params[0]
            if base <= 0 or base == 1:
                return False, "Error: La base debe ser un número positivo diferente de 1 para la función logarítmica."

            # Manejar el dominio de log(x) > 0
            x_valid = x[x > 0]
            if x_valid.size == 0:
                return False, "Error: El rango de X seleccionado no incluye valores positivos para la función logarítmica (dominio x > 0)."

            y = np.log(x_valid) / np.log(base)  # Fórmula para log_base(x)
            title = f"Función Logarítmica: y = log_{base}(x)"
            info_message = "Dominio: x > 0. Rango: Todos los reales.\nAsintota Vertical: x=0."
            if x_min < 0:
                info_message += "\nAdvertencia: El dominio de la función empieza en x>0. La parte negativa del eje X no se graficará."
        elif opcion == "9":  # Seno (y = sin(x))
            y = np.sin(x)
            title = "Función Seno: y = sin(x)"
            info_message = "Dominio: Todos los reales. Rango: [-1, 1]."
        elif opcion == "10":  # Coseno (y = cos(x))
            y = np.cos(x)
            title = "Función Coseno: y = cos(x)"
            info_message = "Dominio: Todos los reales. Rango: [-1, 1]."
        elif opcion == "11":  # Tangente (y = tan(x))
            # Manejar las asíntotas verticales de la tangente
            # np.tan puede devolver valores muy grandes cerca de las asíntotas
            # Se deben filtrar los valores inmanejables para evitar líneas de conexión
            y = np.tan(x)
            y[y > 1000] = np.nan  # Filtra valores muy grandes
            y[y < -1000] = np.nan  # Filtra valores muy pequeños
            title = "Función Tangente: y = tan(x)"
            info_message = "Dominio: Todos los reales excepto (π/2 + nπ).\nRango: Todos los reales."
            # Se podría añadir lógica para dibujar asíntotas verticales en el gráfico
            for n in range(int(np.floor((x_min - np.pi / 2) / np.pi)), int(np.ceil((x_max - np.pi / 2) / np.pi)) + 1):
                asymptote_x = np.pi / 2 + n * np.pi
                if x_min <= asymptote_x <= x_max:
                    ax.axvline(x=asymptote_x, color='gray', linestyle='--', linewidth=0.7)

        # Configurar el gráfico
        ax.set_title(title)
        ax.set_xlabel("Eje X")
        ax.set_ylabel("Eje Y")
        ax.grid(True)
        ax.axhline(0, color='black', linewidth=0.5)
        ax.axvline(0, color='black', linewidth=0.5)
        ax.set_xlim(x_min, x_max)

        # Si no es la función racional o la tangente que se grafican por segmentos
        if opcion != "5" and opcion != "11":
            ax.plot(x if y is not None and len(x) == len(y) else x_valid, y,
                    color='blue')  # Usa x_valid para funciones como log o sqrt

        # Establecer límites Y si fueron proporcionados
        if y_min_plot is not None and y_max_plot is not None:
            ax.set_ylim(y_min_plot, y_max_plot)
        else:
            ax.autoscale_view()  # Ajusta automáticamente si no hay límites Y fijos

        return True, info_message

    except IndexError:
        return False, "Error: Faltan parámetros para la función seleccionada."
    except ValueError as e:
        return False, f"Error en los parámetros o rangos: {e}. Asegúrese de usar números."
    except Exception as e:
        return False, f"Ocurrió un error inesperado al calcular la función: {e}"