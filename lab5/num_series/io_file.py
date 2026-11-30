"""Чтение числовых рядов из простых текстовых файлов."""

import re
from pathlib import Path
from typing import List, Union

PathLike = Union[str, Path]

_SEPARATORS = re.compile(r"[,;\s]+")

def load_series_txt(path: PathLike) -> List[float]:

    """Читает числа из .txt — по одному на строку."""

    file_path = Path(path)

    if not file_path.exists():

        raise ValueError(f"Файл не найден: {file_path}")

    result: List[float] = []

    try:

        with file_path.open("r", encoding="utf-8") as f:

            for lineno, raw in enumerate(f, start=1):

                line = raw.strip()

                if not line or line.startswith("#"):

                    continue

                try:

                    result.append(float(line))

                except ValueError as err:

                    raise ValueError(

                        f"{file_path}:{lineno}: '{line}' не является числом"

                    ) from err

    except OSError as err:

        raise ValueError(

            f"Не удалось прочитать файл {file_path}: {err}"

        ) from err

    if not result:

        raise ValueError(f"Файл {file_path} не содержит чисел")

    return result

def load_series_csv(path: PathLike) -> List[float]:

    """Читает числа из CSV, включая формат i,value."""

    file_path = Path(path)

    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")

    result: List[float] = []
    indexed_csv = False
    first_data_line = True

    try:
        with file_path.open("r", encoding="utf-8") as f:

            for lineno, raw in enumerate(f, start=1):

                line = raw.strip()

                if not line or line.startswith("#"):
                    continue

                tokens = [
                    t for t in _SEPARATORS.split(line) if t
                ]

                if not tokens:
                    continue

                is_first = first_data_line
                first_data_line = False

                # Формат CSV, экспортируемый приложением
                if is_first and tokens == ["i", "value"]:
                    indexed_csv = True
                    continue

                try:
                    values = [float(t) for t in tokens]

                except ValueError as err:

                    if is_first:
                        continue

                    raise ValueError(
                        f"{file_path}:{lineno}: строка "
                        f"'{line}' содержит нечисловые значения"
                    ) from err

                if indexed_csv:

                    if len(values) != 2:
                        raise ValueError(
                            f"{file_path}:{lineno}: "
                            "ожидались столбцы i и value"
                        )

                    result.append(values[1])

                else:
                    result.extend(values)

    except OSError as err:
        raise ValueError(
            f"Не удалось прочитать файл {file_path}: {err}"
        ) from err

    if not result:
        raise ValueError(
            f"Файл {file_path} не содержит чисел"
        )

    return result

def load_series_auto(path: PathLike) -> List[float]:

    """Автоматически выбирает парсер по расширению."""

    from .io_json import load_series_json

    suffix = Path(path).suffix.lower()

    if suffix == ".json":

        return load_series_json(path)

    if suffix in {".txt", ".dat"}:

        return load_series_txt(path)

    if suffix in {".csv", ".tsv"}:

        return load_series_csv(path)

    try:

        return load_series_csv(path)

    except ValueError:

        return load_series_txt(path)