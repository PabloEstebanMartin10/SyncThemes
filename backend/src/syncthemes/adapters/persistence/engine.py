from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine

from syncthemes.adapters.platform import paths


def construir_motor(ruta_opcional: Path | None = None) -> Engine:
    ruta_archivo = (
        ruta_opcional
        if ruta_opcional is not None
        else paths.carpeta_datos() / "syncthemes.db"
    )

    motor = create_engine("sqlite:///" + str(ruta_archivo))

    @event.listens_for(motor, "connect")
    def manejar_con(conexion, _registro):
        cursor = conexion.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=10000")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return motor
