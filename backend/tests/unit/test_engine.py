from pathlib import Path

from sqlalchemy import text

from syncthemes.adapters.persistence.engine import construir_motor


def test_motor_activa_wal_y_claves_foraneas(tmp_path: Path) -> None:
    motor = construir_motor(tmp_path / "prueba.db")
    try:
        with motor.connect() as conexion:
            journal_mode = conexion.execute(text("PRAGMA journal_mode")).scalar()
            foreign_keys = conexion.execute(text("PRAGMA foreign_keys")).scalar()
            busy_timeout = conexion.execute(text("PRAGMA busy_timeout")).scalar()
            assert journal_mode == "wal"
            assert foreign_keys == 1
            assert busy_timeout == 10000
    finally:
        motor.dispose()
