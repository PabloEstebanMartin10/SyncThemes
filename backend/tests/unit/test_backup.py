import sqlite3
from pathlib import Path

import pytest

from syncthemes.adapters.persistence.backup import crear_copia


def test_crear_copia_conserva_datos(tmp_path: Path):
    con = sqlite3.connect(tmp_path / "origen.db")
    con.execute("CREATE TABLE prueba(cago, en, dios)")
    con.commit()
    con.execute("""INSERT INTO prueba VALUES
    ( 'cago', 'en', 'mis'),
    ( 'muertos', 'pisoteaos','.')""")
    con.commit()
    res = con.execute("SELECT * FROM prueba")
    select1 = res.fetchall()
    con.close()
    fil = crear_copia((tmp_path / "origen.db"), (tmp_path / "backups"))

    assert fil.exists()
    assert fil.name.startswith("syncthemes-")
    assert fil.name.endswith(".db")

    con2 = sqlite3.connect(fil)
    try:
        res2 = con2.execute("SELECT * FROM prueba")
        select2 = res2.fetchall()
    finally:
        con2.close()
    assert select1 == select2


def test_crear_copia_falla_no_origen(tmp_path: Path):
    ruta = tmp_path / "no_existe.db"

    with pytest.raises(FileNotFoundError):
        crear_copia(ruta, tmp_path / "backups")
    assert not (tmp_path / "backups").exists()
