import tkinter as tk
from tkinter import messagebox

# --- Configuración de la Ventana y el Botón ---

def iniciar_accion():
    """
    Función que se ejecuta cuando el usuario presiona el botón "Iniciar".
    Aquí es donde pondrías el código principal de tu aplicación.
    Por ahora, solo mostrará un mensaje de confirmación.
    """
    messagebox.showinfo("Proceso Iniciado", "¡El botón 'Iniciar' ha sido presionado y la acción ha comenzado!")

# 1. Crear la ventana principal
ventana = tk.Tk()
ventana.title("Aplicación de Ventana Simple")

# Establecer un tamaño inicial y un color de fondo agradable
ventana.geometry("450x300")
ventana.configure(bg="#f0f0f0") # Un gris claro

# --- Configuración de Centrado ---
# Usamos el sistema de cuadrícula (grid) y pesos (weights) para asegurar el centrado
# 2. Dar peso a la fila 0 y a la columna 0. Esto hace que se expandan 
#    cuando la ventana se redimensiona, llevando el contenido al centro.
ventana.grid_rowconfigure(0, weight=1)
ventana.grid_columnconfigure(0, weight=1)

# 3. Crear el botón "Iniciar"
btn_iniciar = tk.Button(
    ventana,
    text="Iniciar",
    command=iniciar_accion,
    font=("Helvetica", 18, "bold"), # Fuente más grande y negrita
    bg="#4CAF50", # Color de fondo verde
    fg="white", # Color del texto blanco
    activebackground="#45a049", # Color al presionar
    relief=tk.RAISED, # Efecto 3D
    bd=5 # Borde
)

# 4. Colocar el botón en la única celda (0, 0)
#    Como la celda (0, 0) está configurada para expandirse, el botón queda centrado.
btn_iniciar.grid(row=0, column=0, padx=50, pady=50, sticky="nsew") 


# 5. Iniciar el bucle principal de la aplicación (esto mantiene la ventana abierta)
ventana.mainloop()
