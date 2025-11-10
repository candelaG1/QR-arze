import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import threading
import time
import os
import sys

class SplashScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True) # Ventana sin bordes

        # --- Carga del GIF y manejo de errores ---
        # Asegúrate de que 'loader.gif' esté en la misma carpeta
        try:
            gif_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loader.gif")
            if not os.path.exists(gif_path):
                raise FileNotFoundError(f"El archivo 'loader.gif' no se encuentra en la ruta: {gif_path}")
                
            self.frames = []
            gif = Image.open(gif_path)
            self.delay = gif.info.get('duration', 100)
            for frame in ImageSequence.Iterator(gif):
                photo = ImageTk.PhotoImage(frame.copy().convert('RGBA'))
                self.frames.append(photo)
        except Exception as e:
            print(f"Error Crítico: {e}")
            parent.destroy()
            sys.exit(1)

        # --- Configuración de la transparencia para Linux/macOS ---
        # La ventana se crea inicialmente invisible
        self.attributes('-alpha', 0.0) 
        
        # Etiqueta para mostrar el GIF. El fondo no importa ya que la ventana es transparente
        self.gif_label = tk.Label(self, image=self.frames[0], borderwidth=0)
        self.gif_label.pack(padx=20, pady=20)

        # Centrar la ventana y empezar la animación
        self.center_window()
        self.frame_index = 0
        self.animate()

        # Hacer la ventana visible suavemente después de configurarla
        self.after(10, lambda: self.attributes('-alpha', 1.0))

    def animate(self):
        """Actualiza el fotograma del GIF para crear la animación."""
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.gif_label.config(image=self.frames[self.frame_index])
        self.after(self.delay, self.animate)

    def center_window(self):
        """Centra la ventana en la pantalla."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def close(self):
        """Cierra la ventana de carga."""
        self.destroy()

# --- Función que simula tu aplicación principal ---
def main_app_logic():
    root = tk.Tk()
    root.withdraw() # Ocultamos la ventana principal

    splash = SplashScreen(root)

    def heavy_task():
        """
        Esta es tu tarea de carga.
        Simulamos una espera de 6 segundos.
        """
        print("Iniciando tarea de carga...")
        time.sleep(6) # <--- REEMPLAZA ESTO CON TU CÓDIGO DE CARGA
        print("Tarea finalizada.")
        
        # Cuando la tarea termina, programamos el cierre del splash screen
        splash.after(0, splash.close)

    # Iniciar la tarea pesada en un hilo para no congelar la animación
    threading.Thread(target=heavy_task, daemon=True).start()

    root.mainloop()

# --- Ejecutar la aplicación ---
if __name__ == "__main__":
    main_app_logic()