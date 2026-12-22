import sqlite3
from datetime import datetime
from pathlib import Path


def crear_copia(ruta_bd: Path, carpeta_copias: Path) -> Path:
    if not ruta_bd.exists():
        raise FileNotFoundError("No se ha encontrado el directorio/archivo ")
    nombre_archivo = f"syncthemes-{datetime.now().strftime('%Y%m%d-%H%M%S%f')}.db"
    copia = carpeta_copias / nombre_archivo
    carpeta_copias.mkdir(parents=True, exist_ok=True)
    if copia.exists():
        raise FileExistsError("Se ha encontrado el archivo")
    con = sqlite3.connect(ruta_bd)
    back = sqlite3.connect(copia)
    try:
        con.backup(back)
    finally:
        con.close()
        back.close()
    return copia
