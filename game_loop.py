import sys
import time
import select
import termios
import tty

class GameLoop:
    def __init__(self, facade, terrain_map):
        self._facade = facade
        self._terrain_map = terrain_map
        self._input_buffer = ""
        self._running = True
        
        self._stats_lines = [
            "=== СТАТИСТИКА ===",
            "Введите 'stats all' для сводки",
            "exit — выход",
        ]

    def _handle_command(self, cmd: str):
        if cmd.lower() in ("exit", "quit", "q"):
            self._running = False
            return

        self._facade.clear_last_stats()

        try:
            result = self._facade.process_input(cmd)
        except Exception as e:
            self._stats_lines = [
                "=== ОШИБКА ===",
                f"> {cmd}",
                f"{e}",
                "",
                "exit — выход",
            ]
            return

        if self._facade.last_stats is not None:
            self._stats_lines = self._facade.last_stats
        else:
            self._stats_lines = [
                "=== ПОСЛЕДНЯЯ КОМАНДА ===",
                f"> {cmd}",
                f"{result}",
                "",
                "stats all — сводка",
                "exit — выход",
            ]

    def run(self):
        if not sys.stdout.isatty():
            return

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        
        try:
            tty.setcbreak(fd)
            
            sys.stdout.write("\033[?25l")
            sys.stdout.flush()

            while self._running:
                if select.select([sys.stdin], [], [], 0)[0]:
                    ch = sys.stdin.read(1)
                    
                    if ch in ("\r", "\n"):
                        cmd = self._input_buffer.strip()
                        self._input_buffer = ""
                        if cmd:
                            self._handle_command(cmd)
                    elif ch in ("\x7f", "\x08"):
                        self._input_buffer = self._input_buffer[:-1]
                    elif ch == "\x03":
                        self._running = False
                    elif ch == "\x1b":
                        while select.select([sys.stdin], [], [], 0)[0]:
                            sys.stdin.read(1)
                    elif ch.isprintable():
                        self._input_buffer += ch

                self._terrain_map.render(self._stats_lines, self._input_buffer)
                
                time.sleep(0.03)
                
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            sys.stdout.write("\033[?25h")
            sys.stdout.write("\033[H\033[J")
            sys.stdout.flush()
            print("Выход из игры.")
