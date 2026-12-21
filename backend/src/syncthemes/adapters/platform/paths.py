from pathlib import Path

from platformdirs import user_data_path


def carpeta_datos() -> Path:
    ruta = user_data_path("syncthemes", appauthor=False)
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta
