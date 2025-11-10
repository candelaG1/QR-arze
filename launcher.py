# -*- coding: utf-8 -*- 

"""
SELECTOR DE PERFILES
--------------------
Interfaz gráfica para seleccionar, crear y lanzar diferentes perfiles de una aplicación.
Cada perfil corresponde a una instancia separada de la aplicación con su propia configuración.

Estilo inspirado en interfaces de streaming (Netflix) con una paleta de colores pasteles.
"""

# -----------------------------------------------------------------------------
# 1. IMPORTACIONES NECESARIAS
# -----------------------------------------------------------------------------
import sys
import os
import json
import subprocess
import shutil
import qtawesome as qta
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QMessageBox, QScrollArea, QPushButton, QMenu
)
from PySide6.QtCore import (
    Qt, QSize, Signal, QPropertyAnimation, QRect, QEasingCurve, QEvent, QProcess, QTimer
)
from PySide6.QtGui import QFont, QColor, QAction

# Forzar la inclusión de librerías que PyInstaller podría omitir
try:
    from PySide6 import QtSvg, QtNetwork
except ImportError:
    pass

# Asumimos que este diálogo existe y está accesible.
# Es la ventana emergente para crear un nuevo perfil.
from dialogs.new_profile_dialog import NewProfileDialog
from dialogs.loading_screen import LoadingScreen # Importar LoadingScreen

# -----------------------------------------------------------------------------
# 2. CONSTANTES Y CONFIGURACIÓN
# -----------------------------------------------------------------------------
def get_base_path():
    """ Obtiene la ruta base para los recursos, funciona para desarrollo y para PyInstaller """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Corriendo en un paquete de PyInstaller
        return sys._MEIPASS
    else:
        # Corriendo en un entorno normal de Python
        return os.path.dirname(os.path.abspath(__file__))

# --- NUEVA FUNCIÓN PARA ACCESO DIRECTO ---
def create_desktop_shortcut():
    """
    Crea un acceso directo del ejecutable en el escritorio si no existe.
    Funciona de manera robusta en Windows.
    """
    # Solo se ejecuta si el programa está compilado (congelado)
    if not getattr(sys, 'frozen', False):
        return

    try:
        desktop_path = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        exe_path = sys.executable  # sys.executable apunta al .exe en ejecución
        shortcut_name = "Gestion Academica QR.lnk"
        shortcut_path = os.path.join(desktop_path, shortcut_name)

        if not os.path.exists(shortcut_path):
            # Usar PowerShell para crear el acceso directo es más fiable
            ps_command = f'''
            $WshShell = New-Object -ComObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
            $Shortcut.TargetPath = "{exe_path}"
            $Shortcut.Save()
            '''
            # Ejecutar en segundo plano para no bloquear la UI
            subprocess.run(["powershell", "-Command", ps_command], check=True, shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            print("Acceso directo creado en el escritorio.")

    except Exception as e:
        # No es un error crítico, solo imprimirlo en la consola
        print(f"No se pudo crear el acceso directo: {e}")
# ------------------------------------------

# Rutas del directorio actual y el directorio padre para la creación de nuevos perfiles.
CURRENT_DIR = get_base_path()

# Archivo donde se guardan las configuraciones de los perfiles.
PROFILES_FILE = os.path.join(CURRENT_DIR, "profiles.json")

# Paleta de colores pasteles para asignar a cada perfil.
PASTEL_COLORS = [
    "#f8c5c5", "#c5d4f8", "#c5f8ce", "#f8e2c5", "#f7c5f8",
    "#c5f8f3", "#e8f8c5", "#f8c5e0"
]


# -----------------------------------------------------------------------------
# 3. WIDGET PERSONALIZADO: TARJETA DE PERFIL
# -----------------------------------------------------------------------------
class ProfileCard(QFrame):
    """
    Widget que representa la tarjeta de un perfil, con una animación al pasar el ratón.
    Es un QFrame para permitir un estilo más avanzado con hojas de estilo.
    """
    clicked = Signal()

    def __init__(self, name, subject="", is_add_button=False, parent=None):
        super().__init__(parent)
        self.is_add_button = is_add_button
        self.name = name
        self.subject = subject
        self._animation = None
        self.setFixedSize(160, 200)
        self.setCursor(Qt.PointingHandCursor)
        self._init_ui()
        self._init_animation()

    def _init_ui(self):
        """Inicializa los componentes visuales de la tarjeta."""
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(8)
        self.main_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        avatar_container = QFrame()
        avatar_container.setFixedSize(120, 120)
        avatar_layout = QVBoxLayout(avatar_container)
        avatar_layout.setContentsMargins(0, 0, 0, 0)

        self.avatar_label = QLabel()
        self.avatar_label.setAlignment(Qt.AlignCenter)
        avatar_layout.addWidget(self.avatar_label)

        if self.is_add_button:
            self.setObjectName("AddCard")
            self.avatar_label.setText("+")
            avatar_container.setStyleSheet('''
                QFrame {
                    background-color: #f0f0f0;
                    border: 2px dashed #bdc3c7;
                    border-radius: 12px;
                }
            ''')
            self.avatar_label.setStyleSheet("color: #7f8c8d; font-size: 60px; font-weight: 300;")
        else:
            self.setObjectName("ProfileCard")
            initial = self.name[0].upper() if self.name else "?"
            self.avatar_label.setText(initial)
            color = self._get_pastel_color_for_text(self.name)
            avatar_container.setStyleSheet(f"QFrame {{ background-color: {color}; border-radius: 12px; }}")
            self.avatar_label.setStyleSheet("color: #2c3e50; font-size: 60px; font-weight: bold;")

        self.name_label = QLabel(self.name)
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet("color: #34495e; font-size: 16px; font-weight: bold;")
        
        self.subject_label = QLabel(self.subject)
        self.subject_label.setAlignment(Qt.AlignCenter)
        self.subject_label.setWordWrap(True)
        self.subject_label.setStyleSheet("color: #7f8c8d; font-size: 13px;")

        self.main_layout.addWidget(avatar_container)
        self.main_layout.addWidget(self.name_label)
        self.main_layout.addWidget(self.subject_label)

    def _get_pastel_color_for_text(self, text):
        if not text:
            return PASTEL_COLORS[0]
        hash_value = sum(ord(c) for c in text)
        return PASTEL_COLORS[hash_value % len(PASTEL_COLORS)]

    def _init_animation(self):
        self.installEventFilter(self)
        self._animation = QPropertyAnimation(self, b"geometry", self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.OutQuad)

    def eventFilter(self, watched, event):
        if watched == self and self._animation:
            if event.type() == QEvent.Enter:
                self._animate_scale(1.1)
            elif event.type() == QEvent.Leave:
                self._animate_scale(1.0)
        return super().eventFilter(watched, event)

    def _animate_scale(self, factor):
        if factor > 1.0:
            self.raise_()
        new_width = self.original_geometry.width() * factor
        new_height = self.original_geometry.height() * factor
        new_x = self.original_geometry.x() - (new_width - self.original_geometry.width()) / 2
        new_y = self.original_geometry.y() - (new_height - self.original_geometry.height()) / 2
        self._animation.setEndValue(QRect(new_x, new_y, new_width, new_height))
        self._animation.start()
        
    def showEvent(self, event):
        self.original_geometry = self.geometry()
        super().showEvent(event)

    def mousePressEvent(self, event):
        # El clic izquierdo emite la señal 'clicked', el derecho se maneja en el contenedor
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

# -----------------------------------------------------------------------------
# 3.5 WIDGET CONTENEDOR PARA LA TARJETA DE PERFIL
# -----------------------------------------------------------------------------
class ProfileCardContainer(QWidget):
    """
    Contenedor que maneja los eventos de la tarjeta, incluyendo el menú contextual.
    """
    clicked = Signal()
    # ---- NUEVA SEÑAL ----
    # Se emitirá cuando el usuario seleccione "Eliminar" en el menú
    deleteRequested = Signal()
    # --------------------

    def __init__(self, name, subject="", is_add_button=False, parent=None):
        super().__init__(parent)
        self.setFixedSize(160, 200)
        self.card = ProfileCard(name, subject, is_add_button, parent=self)
        
        card_x = (self.width() - self.card.width()) / 2
        card_y = (self.height() - self.card.height()) / 2
        self.card.move(card_x, card_y)
        
        self.card.clicked.connect(self.clicked.emit)

    # ---- NUEVO MÉTODO ----
    def contextMenuEvent(self, event):
        """
        Este método se activa con el clic derecho y muestra el menú de opciones.
        """
        # No mostrar el menú en la tarjeta de "Agregar Perfil"
        if self.card.is_add_button:
            return

        # Crear el menú
        menu = QMenu(self)
        
        # Crear la acción de eliminar
        delete_action = QAction("Eliminar", self)
        delete_action.triggered.connect(self.deleteRequested.emit) # Emitir la señal al hacer clic
        
        menu.addAction(delete_action)
        
        # Mostrar el menú en la posición del cursor
        menu.exec(event.globalPos())
    # ----------------------

# -----------------------------------------------------------------------------
# 4. VENTANA PRINCIPAL DEL SELECTOR DE PERFILES
# -----------------------------------------------------------------------------
class ProfileSelector(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Selector de Perfiles")
        self.setGeometry(100, 100, 1000, 480)
        self.setStyleSheet("background-color: #ffffff;")
        self.loading_screen = None
        self.current_process = None
        self.init_ui()
        self.load_profiles()

    def init_ui(self):
        """Configura la interfaz gráfica principal."""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(50, 30, 50, 30)
        main_layout.setSpacing(20)

        title = QLabel("Selecciona tu Perfil")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('''
            color: #2c3e50; font-size: 32px;
            font-weight: 300; margin-bottom: 20px;
        ''')
        main_layout.addWidget(title)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setFrameShape(QFrame.NoFrame)

        self.profiles_widget = QWidget()
        self.profiles_layout = QHBoxLayout(self.profiles_widget)
        self.profiles_layout.setAlignment(Qt.AlignCenter)
        self.profiles_layout.setSpacing(30)
        self.profiles_layout.setContentsMargins(20, 20, 20, 20)

        self.scroll_area.setWidget(self.profiles_widget)
        main_layout.addWidget(self.scroll_area)

        # Botón "Acerca de"
        about_btn = QPushButton(qta.icon('fa5s.info-circle', color='#2c3e50'), "", self)
        about_btn.setToolTip("Acerca de la aplicación")
        about_btn.setCursor(Qt.PointingHandCursor)
        about_btn.setIconSize(QSize(28, 28))
        about_btn.setStyleSheet("background-color: transparent; border: none;")
        # Posicionarlo en la esquina superior derecha. Requiere ajuste si la ventana cambia de tamaño.
        about_btn.setGeometry(self.width() - 50, 20, 32, 32)
        about_btn.clicked.connect(self._show_about_dialog)

    def _show_about_dialog(self):
        """Lee el archivo about.txt y muestra su contenido en un QMessageBox."""
        about_file = os.path.join(CURRENT_DIR, "about.txt")
        try:
            with open(about_file, 'r', encoding='utf-8') as f:
                about_text = f.read()
            QMessageBox.information(self, "Acerca de EduGestión", about_text)
        except FileNotFoundError:
            QMessageBox.warning(self, "Error", "No se encontró el archivo 'about.txt'.")

    def load_profiles(self):
        """Carga los perfiles desde el archivo JSON y los muestra en la interfaz."""
        while self.profiles_layout.count():
            child = self.profiles_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        if not os.path.exists(PROFILES_FILE):
            with open(PROFILES_FILE, "w") as f: json.dump([], f)

        try:
            with open(PROFILES_FILE, "r") as f: profiles = json.load(f)
        except json.JSONDecodeError:
            profiles = []
            QMessageBox.warning(self, "Archivo Corrupto", "El archivo de perfiles está dañado. Se ha creado uno nuevo.")
            with open(PROFILES_FILE, "w") as f: json.dump([], f)

        self.profiles_layout.addStretch()
        for profile in profiles:
            self.add_profile_card(profile)
        self.add_new_profile_card()
        self.profiles_layout.addStretch()

    def add_profile_card(self, profile):
        """Añade una tarjeta para un perfil existente."""
        container = ProfileCardContainer(profile["name"], profile.get("subject", ""))
        container.clicked.connect(lambda: self.launch_profile(profile))
        
        # ---- LÍNEA MODIFICADA ----
        # Conectar la nueva señal de borrado a la función de lógica de borrado
        container.deleteRequested.connect(lambda: self.delete_profile(profile))
        # --------------------------
        
        self.profiles_layout.addWidget(container)

    def add_new_profile_card(self):
        """Añade la tarjeta especial para crear un nuevo perfil."""
        add_container = ProfileCardContainer("Agregar Perfil", subject="", is_add_button=True)
        add_container.clicked.connect(self.create_new_profile)
        self.profiles_layout.addWidget(add_container)

    # ---- NUEVO MÉTODO ----
    def delete_profile(self, profile_to_delete):
        """
        Vacía la base de datos de un perfil y lo elimina de la lista,
        dejando el directorio disponible.
        """
        name = profile_to_delete.get("name", "N/A")
        path = profile_to_delete.get("path")

        reply = QMessageBox.question(self, "Confirmar Eliminación",
                                     f"¿Estás seguro de que quieres eliminar el perfil '{name}'?\n"
                                     "Se borrarán todos los datos de su base de datos, pero los archivos no. "
                                     "El espacio del perfil quedará disponible.",
                                     QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.Cancel)

        if reply == QMessageBox.StandardButton.Cancel:
            return

        try:
            # 1. Vaciar la base de datos
            config_path = os.path.join(path, 'config.json')
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                db_path = config.get('db_path')

                if db_path and os.path.exists(db_path):
                    # Esta importación es necesaria para esta función
                    import sqlite3
                    conn = sqlite3.connect(db_path)
                    cursor = conn.cursor()
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
                    tables = cursor.fetchall()
                    for table_name in tables:
                        cursor.execute(f"DELETE FROM {table_name[0]};")
                    conn.commit()
                    conn.close()

            # 2. Eliminar el perfil de profiles.json
            with open(PROFILES_FILE, "r+") as f:
                profiles = json.load(f)
                updated_profiles = [p for p in profiles if p.get("path") != path]
                f.seek(0)
                f.truncate()
                json.dump(updated_profiles, f, indent=4)
            
            QMessageBox.information(self, "Éxito", f"Los datos del perfil '{name}' han sido borrados. El espacio está libre.")
            
            self.load_profiles()

        except Exception as e:
            QMessageBox.critical(self, "Error al Eliminar", f"No se pudo eliminar el perfil:\n{e}")
    # ----------------------

    def launch_profile(self, profile):
        """Inicia la aplicación correspondiente al perfil seleccionado."""
        path = profile.get("path")
        # --- MODIFICACIÓN PARA PYINSTALLER ---
        # La ruta del perfil debe ser relativa a la ruta base
        if not os.path.isabs(path):
            path = os.path.join(CURRENT_DIR, path)
        # -------------------------------------

        if not path or not os.path.isdir(path):
            QMessageBox.critical(self, "Error de Configuración", f"La ruta del perfil no es válida:\n{path}")
            return

        # Mostrar pantalla de carga
        self.hide()
        gif_path = os.path.join(path, 'assets', 'loader.gif')
        self.loading_screen = LoadingScreen(gif_path)
        self.loading_screen.show()
        self.loading_screen.move(self.mapToGlobal(self.rect().center() - self.loading_screen.rect().center()))
        QApplication.processEvents() # Forzar actualización de la UI

        # Añadir la ruta del perfil a sys.path para poder importar sus módulos
        sys.path.insert(0, path)

        try:
            # Importar dinámicamente los módulos necesarios del perfil
            from database import Database
            from ui.main_window import MainWindow

            # Cargar la configuración del perfil
            config_file = os.path.join(path, 'config.json')
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # Inicializar la base de datos
            db_path = config.get('db_path')
            if not os.path.isabs(db_path):
                db_path = os.path.join(path, db_path)
            
            db_dir = os.path.dirname(db_path)
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            
            db = Database(db_path)

            # Comprobar si es la primera ejecución y añadir la clase si es necesario
            if not db.get_all_classes():
                terciario = config.get('terciario')
                materia = config.get('materia')
                if terciario and materia:
                    db.add_class(terciario, materia)

            # Crear y mostrar la ventana principal del perfil
            self.profile_window = MainWindow(db, CURRENT_DIR)
            self.profile_window.setAttribute(Qt.WA_DeleteOnClose)
            self.profile_window.destroyed.connect(self.show) # Volver a mostrar el launcher cuando se cierre
            
            # Cerrar la pantalla de carga y mostrar la ventana
            self.loading_screen.close()
            self.profile_window.showMaximized()

        except Exception as e:
            if self.loading_screen:
                self.loading_screen.close()
            QMessageBox.critical(self, "Error al Lanzar Perfil", f"No se pudo iniciar el perfil:\n{e}")
            self.show() # Mostrar el launcher de nuevo si hay un error

        finally:
            # Limpiar la ruta añadida a sys.path
            if path in sys.path:
                sys.path.remove(path)

    def _read_stdout(self):
        """Lee y imprime la salida estándar del proceso hijo."""
        if self.current_process:
            data = self.current_process.readAllStandardOutput().data().decode()
            print("STDOUT (Proceso del Perfil):", data)

    def _read_stderr(self):
        """Lee y imprime la salida de error estándar del proceso hijo."""
        if self.current_process:
            data = self.current_process.readAllStandardError().data().decode()
            print("STDERR (Proceso del Perfil):", data)

    def _profile_app_finished(self, exit_code, exit_status):
        """Slot para manejar el cierre de la aplicación del perfil."""
        if self.loading_screen:
            self.loading_screen.movie.stop()
            QTimer.singleShot(200, self._close_loading_screen)
        self.current_process = None
        if exit_code != 123:
            self.show() # Mostrar el selector de perfiles de nuevo

    def _close_loading_screen(self):
        """Cierra y elimina la pantalla de carga."""
        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen.deleteLater()
            self.loading_screen = None

    def closeEvent(self, event):
        """Maneja el evento de cierre de la ventana principal."""
        if self.current_process and self.current_process.state() == QProcess.Running:
            reply = QMessageBox.question(self, "Cerrar Launcher",
                                         "Hay un perfil de aplicación ejecutándose. ¿Desea cerrarlo también?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.current_process.terminate()
                self.current_process.waitForFinished(5000) # Wait up to 5 seconds
            else:
                event.ignore() # Don't close the launcher
                return

        if self.loading_screen:
            self.loading_screen.close()
            self.loading_screen.deleteLater()
            self.loading_screen = None

        event.accept()
        QApplication.instance().quit() # Ensure the application quits

    def create_new_profile(self):
        """
        Asocia un nuevo perfil con un directorio de perfil existente y vacío.
        """
        dialog = NewProfileDialog(self)
        if not dialog.exec():
            return

        name = dialog.terciario
        subject = dialog.materia

        try:
            with open(PROFILES_FILE, "r") as f:
                profiles = json.load(f)
        except (IOError, json.JSONDecodeError):
            profiles = []

        used_paths = {p.get("path") for p in profiles}
        
        # Encuentra todos los directorios 'perfil-N' en el directorio actual
        all_profile_dirs = sorted([
            os.path.join(CURRENT_DIR, d) for d in os.listdir(CURRENT_DIR)
            if os.path.isdir(os.path.join(CURRENT_DIR, d)) and d.startswith("perfil-")
        ])

        available_dirs = [d for d in all_profile_dirs if d not in used_paths]

        if not available_dirs:
            QMessageBox.warning(self, "Límite Alcanzado", "No hay más espacios de perfil disponibles.")
            return

        new_path = available_dirs[0]

        try:
            # Generar el config.json dentro del directorio del perfil
            safe_name = "".join(c for c in name if c.isalnum()).lower() or "perfil"
            safe_subject = "".join(c for c in subject if c.isalnum()).lower() or "materia"
            db_name = f'{safe_name}_{safe_subject}.db'
            db_dir = os.path.join(new_path, 'data')

            if not os.path.exists(db_dir):
                os.makedirs(db_dir)

            config = {
                'terciario': name,
                'materia': subject,
                'db_path': os.path.join(db_dir, db_name)
            }
            config_path = os.path.join(new_path, 'config.json')
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=4)

            # Actualizar profiles.json
            profiles.append({"name": name, "subject": subject, "path": new_path})
            with open(PROFILES_FILE, "w") as f:
                json.dump(profiles, f, indent=4)
            
            QMessageBox.information(self, "Éxito", f"Se asoció el perfil '{name}' con el directorio '{os.path.basename(new_path)}'.")
            self.load_profiles()

        except Exception as e:
            QMessageBox.critical(self, "Error de Creación", f"No se pudo crear el nuevo perfil:\n{e}")

# -----------------------------------------------------------------------------
# 5. PUNTO DE ENTRADA DE LA APLICACIÓN
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # Crear el acceso directo al inicio si es necesario
    create_desktop_shortcut()

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    if not os.path.exists(PROFILES_FILE):
        QMessageBox.information(None, "¡Bienvenido!", 
                                "Parece que es tu primera vez aquí. Vamos a configurar tu primer perfil.")
        initial_dialog = NewProfileDialog()
        if initial_dialog.exec():
            # --- Start of fix ---
            # Find an available profile directory instead of using CURRENT_DIR
            all_profile_dirs = sorted([
                os.path.join(CURRENT_DIR, d) for d in os.listdir(CURRENT_DIR)
                if os.path.isdir(os.path.join(CURRENT_DIR, d)) and d.startswith("perfil-")
            ])

            if not all_profile_dirs:
                QMessageBox.critical(None, "Error de Configuración", "No se encontraron directorios de perfil ('perfil-N').")
                sys.exit(1)

            profile_path = all_profile_dirs[0] # Assign the first available profile dir

            # --- MODIFICACIÓN PARA PYINSTALLER ---
            # Guardar la ruta relativa en profiles.json
            relative_profile_path = os.path.basename(profile_path)
            # -------------------------------------

            profile_data = [{
                "name": initial_dialog.terciario,
                "subject": initial_dialog.materia,
                "path": relative_profile_path
            }]
            with open(PROFILES_FILE, 'w') as f: json.dump(profile_data, f, indent=4)
            
            # Create the config.json inside the assigned profile directory
            safe_name = "".join(c for c in initial_dialog.terciario if c.isalnum()).lower() or "perfil"
            safe_subject = "".join(c for c in initial_dialog.materia if c.isalnum()).lower() or "materia"
            db_name = f'{safe_name}_{safe_subject}.db'
            db_dir = os.path.join(profile_path, 'data')

            if not os.path.exists(db_dir):
                os.makedirs(db_dir)

            config = {
                'terciario': initial_dialog.terciario, 
                'materia': initial_dialog.materia,
                'db_path': os.path.join(db_dir, db_name)
            }
            config_path = os.path.join(profile_path, 'config.json')
            with open(config_path, 'w') as f: json.dump(config, f, indent=4)
            # --- End of fix ---
        else:
            sys.exit(0)

    window = ProfileSelector()
    window.show()
    sys.exit(app.exec())