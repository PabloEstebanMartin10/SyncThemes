import sqlite3
from pathlib import Path

from syncthemes.adapters.persistence import migraciones


def test_sin_base_devuelve_none(tmp_path: Path):
    no_existe: Path = tmp_path / "no_existe.db"
    back: Path = tmp_path / "backups"
    resultado: Path | None = migraciones.copiar_migraciones_pendientes(no_existe, back)

    assert resultado is None
    assert not back.exists()


def test_base_sin_migrar_crea_copia(tmp_path: Path):
    con = sqlite3.connect(tmp_path / "bd.db")

    con.execute("""CREATE TABLE temp(asdf)""")
    con.commit()
    con.execute("""INSERT INTO temp VALUES('temp')""")
    con.commit()
    con.close()
    res: Path | None = migraciones.copiar_migraciones_pendientes(
        tmp_path / "bd.db", tmp_path / "backups"
    )

    assert res != None
    assert res.exists()
    assert res.parent == tmp_path / "backups"
    con2 = sqlite3.connect(res)
    try:
        res_con = con2.execute("SELECT * FROM temp")
        assert res_con.fetchall() == [("temp",)]
    finally:
        con2.close()


def test_base_al_dia_no_copia(tmp_path: Path):
    con = sqlite3.connect(tmp_path / "bd.db")
    con.execute("""CREATE TABLE alembic_version(version_num)""")
    con.commit()
    con.execute(f"INSERT INTO alembic_version VALUES('{migraciones.obtener_head()}')")
    con.commit()
    con.close()

    res = migraciones.copiar_migraciones_pendientes(
        tmp_path / "bd.db", tmp_path / "backups"
    )

    assert res is None
    assert not (tmp_path / "backups").exists()
