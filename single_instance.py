import sys
import os
from PySide6.QtNetwork import QLocalServer, QLocalSocket

class SingleInstance:
    def __init__(self, app_id):
        self.server_name = 'app-' + ''.join(e for e in app_id if e.isalnum())
        self.socket = QLocalSocket()
        self.socket.connectToServer(self.server_name)
        self._is_running = self.socket.waitForConnected(500)

        if not self._is_running:
            self.server = QLocalServer()
            self.server.listen(self.server_name)

    def is_running(self):
        return self._is_running

    def __del__(self):
        if hasattr(self, 'server'):
            self.server.close()
            if sys.platform != 'win32':
                socket_file = os.path.join('/tmp', self.server_name)
                if os.path.exists(socket_file):
                    os.remove(socket_file)
