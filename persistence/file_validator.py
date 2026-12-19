import os
import re
from typing import BinaryIO
from persistence.errors import SaveFileError
from persistence.save_format import (
    CHECKSUM_ALGORITHM, FORMAT_VERSION, HEADER_LINES, MAX_FILE_SIZE, MAX_HEADER_LINE,
    SIGNATURE, compute_crc32, format_checksum,
)

_VERSION_RE = re.compile(rb"^VERSION (\d{1,9})\n$")
_CHECKSUM_RE = re.compile(rb"^" + CHECKSUM_ALGORITHM.encode() + rb" ([0-9a-f]{8})\n$")


class FileValidator:
    """Проверка файла сохранения: сигнатура, версия, контрольная сумма.

    validate_* принимают бинарный файловый объект, сами перематывают его в начало и
    при несоответствии выбрасывают SaveFileError с понятным сообщением.
    """

    @staticmethod
    def _header_line(file: BinaryIO, number: int) -> bytes:
        file.seek(0)
        line = b""
        for _ in range(number):
            line = file.readline(MAX_HEADER_LINE)
        return line

    @staticmethod
    def validate_signature(file: BinaryIO) -> None:
        line = FileValidator._header_line(file, 1)
        if line != (SIGNATURE + "\n").encode("ascii"):
            raise SaveFileError(f"Неверная сигнатура файла: это не сохранение {SIGNATURE}")

    @staticmethod
    def validate_version(file: BinaryIO) -> None:
        match = _VERSION_RE.match(FileValidator._header_line(file, 2))
        if match is None:
            raise SaveFileError("Повреждён заголовок: не найдена версия формата")
        version = int(match.group(1))
        if version != FORMAT_VERSION:
            raise SaveFileError(f"Неподдерживаемая версия формата: {version} (поддерживается {FORMAT_VERSION})")

    @staticmethod
    def validate_checksum(file: BinaryIO) -> None:
        match = _CHECKSUM_RE.match(FileValidator._header_line(file, HEADER_LINES))
        if match is None:
            raise SaveFileError(f"Повреждён заголовок: не найдена контрольная сумма {CHECKSUM_ALGORITHM}")
        expected = match.group(1).decode("ascii")
        actual = format_checksum(compute_crc32(file.read()))
        if actual != expected:
            raise SaveFileError(
                f"Контрольная сумма не совпадает (в файле {expected}, вычислено {actual}): файл повреждён")

    @staticmethod
    def _check_all(file: BinaryIO) -> bytes:
        FileValidator.validate_signature(file)
        FileValidator.validate_version(file)
        FileValidator.validate_checksum(file)
        FileValidator._header_line(file, HEADER_LINES)
        return file.read()

    @staticmethod
    def read_body(filename: str) -> bytes:
        """Проверяет файл целиком и возвращает байты тела. Ошибка -> SaveFileError."""
        try:
            with open(filename, "rb") as file:
                if os.fstat(file.fileno()).st_size > MAX_FILE_SIZE:
                    raise SaveFileError("Файл сохранения слишком большой")
                return FileValidator._check_all(file)
        except OSError as error:
            raise SaveFileError(f"Не удалось прочитать файл '{filename}': {error.strerror or error}") from error

    @staticmethod
    def validate(filename: str) -> bool:
        try:
            FileValidator.read_body(filename)
        except SaveFileError:
            return False
        return True
import os
import re
from typing import BinaryIO
from persistence.errors import SaveFileError
from persistence.save_format import (
    CHECKSUM_ALGORITHM, FORMAT_VERSION, HEADER_LINES, MAX_FILE_SIZE, MAX_HEADER_LINE,
    SIGNATURE, compute_crc32, format_checksum,
)

_VERSION_RE = re.compile(rb"^VERSION (\d{1,9})\n$")
_CHECKSUM_RE = re.compile(rb"^" + CHECKSUM_ALGORITHM.encode() + rb" ([0-9a-f]{8})\n$")

class FileValidator:
    @staticmethod
    def _header_line(file: BinaryIO, number: int) -> bytes:
        file.seek(0)
        line = b""
        for _ in range(number):
            line = file.readline(MAX_HEADER_LINE)
        return line

    @staticmethod
    def validate_signature(file: BinaryIO) -> None:
        line = FileValidator._header_line(file, 1)
        if line != (SIGNATURE + "\n").encode("ascii"):
            raise SaveFileError(f"Неверная сигнатура файла: это не сохранение {SIGNATURE}")

    @staticmethod
    def validate_version(file: BinaryIO) -> None:
        match = _VERSION_RE.match(FileValidator._header_line(file, 2))
        if match is None:
            raise SaveFileError("Повреждён заголовок: не найдена версия формата")
        version = int(match.group(1))
        if version != FORMAT_VERSION:
            raise SaveFileError(f"Неподдерживаемая версия формата: {version} (поддерживается {FORMAT_VERSION})")

    @staticmethod
    def validate_checksum(file: BinaryIO) -> None:
        match = _CHECKSUM_RE.match(FileValidator._header_line(file, HEADER_LINES))
        if match is None:
            raise SaveFileError(f"Повреждён заголовок: не найдена контрольная сумма {CHECKSUM_ALGORITHM}")
        expected = match.group(1).decode("ascii")
        actual = format_checksum(compute_crc32(file.read()))
        if actual != expected:
            raise SaveFileError(
                f"Контрольная сумма не совпадает (в файле {expected}, вычислено {actual}): файл повреждён")

    @staticmethod
    def _check_all(file: BinaryIO) -> bytes:
        FileValidator.validate_signature(file)
        FileValidator.validate_version(file)
        FileValidator.validate_checksum(file)
        FileValidator._header_line(file, HEADER_LINES)
        return file.read()

    @staticmethod
    def read_body(filename: str) -> bytes:
        """Проверяет файл целиком и возвращает байты тела. Ошибка -> SaveFileError."""
        try:
            with open(filename, "rb") as file:
                if os.fstat(file.fileno()).st_size > MAX_FILE_SIZE:
                    raise SaveFileError("Файл сохранения слишком большой")
                return FileValidator._check_all(file)
        except OSError as error:
            raise SaveFileError(f"Не удалось прочитать файл '{filename}': {error.strerror or error}") from error

    @staticmethod
    def validate(filename: str) -> bool:
        try:
            FileValidator.read_body(filename)
        except SaveFileError:
            return False
        return True
