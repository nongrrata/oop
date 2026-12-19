"""Описание формата файла сохранения.

Файл состоит из трёх ASCII-строк заголовка (разделитель - только "\\n") и тела:

    GAME_SAVE_V1
    VERSION 1
    CRC32 1a2b3c4d
    {...JSON, UTF-8, без пробелов, ключи отсортированы...}

Контрольная сумма - CRC32 (zlib, без знака) по байтам тела ровно в том виде,
в котором они записаны в файл; хранится как 8 hex-цифр в нижнем регистре.
"""
import zlib

SIGNATURE = "GAME_SAVE_V1"
FORMAT_VERSION = 1
CHECKSUM_ALGORITHM = "CRC32"
ENCODING = "utf-8"
HEADER_LINES = 3
MAX_HEADER_LINE = 64
MAX_FILE_SIZE = 32 * 1024 * 1024


def compute_crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def format_checksum(value: int) -> str:
    return f"{value:08x}"


def build_header(version: int, checksum: int) -> bytes:
    text = f"{SIGNATURE}\nVERSION {version}\n{CHECKSUM_ALGORITHM} {format_checksum(checksum)}\n"
    return text.encode("ascii")


def encode_file(version: int, body: bytes) -> bytes:
    return build_header(version, compute_crc32(body)) + body
import zlib

SIGNATURE = "GAME_SAVE_V1"
FORMAT_VERSION = 1
CHECKSUM_ALGORITHM = "CRC32"
ENCODING = "utf-8"
HEADER_LINES = 3
MAX_HEADER_LINE = 64
MAX_FILE_SIZE = 32 * 1024 * 1024

def compute_crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF

def format_checksum(value: int) -> str:
    return f"{value:08x}"

def build_header(version: int, checksum: int) -> bytes:
    text = f"{SIGNATURE}\nVERSION {version}\n{CHECKSUM_ALGORITHM} {format_checksum(checksum)}\n"
    return text.encode("ascii")

def encode_file(version: int, body: bytes) -> bytes:
    return build_header(version, compute_crc32(body)) + body
