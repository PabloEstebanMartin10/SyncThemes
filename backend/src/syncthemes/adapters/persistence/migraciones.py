import sys
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from syncthemes.adapters.persistence.backup import crear_copia
from syncthemes.adapters.persistence.engine import construir_motor
from syncthemes.adapters.platform import paths

RAIZ_BACKEND = Path(__file__).resolve().parents[4]


def migrar(ruta_bd: Path, carpeta_copias: Path) -> Path | None:
    mig = copiar_migraciones_pendientes(ruta_bd, carpeta_copias)
    config = construir_config()
    config.attributes["ruta_bd"] = ruta_bd
    command.upgrade(config, "head")
    return mig


def construir_config() -> Config:
    config = Config(str(RAIZ_BACKEND / "alembic.ini"))
    config.set_main_option("script_location", (RAIZ_BACKEND / "migrations").as_posix())
    return config


def obtener_head() -> str | None:
    config = construir_config()
    return ScriptDirectory.from_config(config).get_current_head()


def copiar_migraciones_pendientes(ruta_bd: Path, carpeta_copias: Path) -> Path | None:
    if not ruta_bd.exists():
        return None

    head = obtener_head()
    motor = construir_motor(ruta_bd)
    try:
        with motor.connect() as conexion:
            actual = MigrationContext.configure(conexion).get_current_revision()
    finally:
        motor.dispose()

    if actual == head:
        return None
    return crear_copia(ruta_bd, carpeta_copias)


def migrar_base_real():
    ruta_archivo = paths.carpeta_datos() / "syncthemes.db"
    carpeta_copias = paths.carpeta_datos() / "backups"

    migrar(ruta_archivo, carpeta_copias)


if __name__ == "__main__":
    try:
        migrar_base_real()
    except Exception:
        print(
            f"La migracion no se ha hecho, las copias deberían estar en: {paths.carpeta_datos() / 'backups'}",
            file=sys.stderr,
        )
        raise
