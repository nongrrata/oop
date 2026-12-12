import errno
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

class ConsoleUnavailableError(RuntimeError):
    """Не удалось открыть отдельное окно терминала для лога."""

class TerminalWindow:
    def __init__(self, title: str = "Game log", open_timeout: float = 5.0):
        self._dir: str | None = None
        self._stream = None
        self._open(title, open_timeout)

    @property
    def stream(self):
        return self._stream

    def _build_launch_command(self, script: str) -> list[str]:
        escaped = script.replace("\\", "\\\\").replace('"', '\\"')
        return ["osascript", "-e", f'tell application "Terminal" to do script "{escaped}"']

    def _open(self, title: str, open_timeout: float) -> None:
        self._dir = tempfile.mkdtemp(prefix="game_log_")
        fifo = os.path.join(self._dir, "log.fifo")
        try:
            os.mkfifo(fifo)
            script = f"printf '\\033]0;{title}\\007'; exec cat {shlex.quote(fifo)}"
            command = self._build_launch_command(script)
            subprocess.Popen(command, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            fd = self._open_fifo_for_write(fifo, open_timeout)
            self._stream = os.fdopen(fd, "w", buffering=1, encoding="utf-8")
        except ConsoleUnavailableError:
            self.close()
            raise
        except OSError as error:
            self.close()
            raise ConsoleUnavailableError(f"Не удалось открыть окно: {error}") from error

    @staticmethod
    def _open_fifo_for_write(fifo: str, timeout: float) -> int:
        deadline = time.monotonic() + timeout
        while True:
            try:
                return os.open(fifo, os.O_WRONLY | os.O_NONBLOCK)
            except OSError as error:
                if error.errno != errno.ENXIO or time.monotonic() > deadline:
                    raise ConsoleUnavailableError("Окно терминала не открылось вовремя") from error
                time.sleep(0.05)

    def close(self) -> None:
        if self._stream is not None:
            try:
                self._stream.close()
            except OSError:
                pass
            self._stream = None
        if self._dir is not None:
            shutil.rmtree(self._dir, ignore_errors=True)
            self._dir = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
