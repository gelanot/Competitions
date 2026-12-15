"""Лабораторная работа №5. Экспорт данных в JSON, CSV, XML, YAML.

Скрипт извлекает из БД (SQLite) таблицу competitions вместе со связанными
данными и сохраняет результат в папку out/:

    out/data.json, out/data.csv, out/data.xml, out/data.yaml

Как устроено (универсальность):
  * Вся «привязка к данным» вынесена в блок НАСТРОЙКИ (запросы и названия тегов).
    Чтобы выгрузить другую таблицу, достаточно изменить SQL-запросы в настройках,
    логика сериализации остаётся прежней.
  * Столбцы с двойным подчёркиванием в имени (sport__name) превращаются во
    вложенный объект: {"sport": {"name": ...}}. Так связь «многие к одному»
    (JOIN) становится вложенной структурой.
  * Связь «один ко многим» описывается дочерним запросом (CHILDREN): его
    результат вкладывается в запись списком.
"""
import csv
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

from init_db import DB_PATH, init_db

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "out"

# ----------------------------------------------------------------------------
# НАСТРОЙКИ: меняются при выгрузке другой таблицы
# ----------------------------------------------------------------------------

# Основной запрос: одна строка = одно соревнование.
# sport__name -> вложенный объект "sport" (связь competitions -> sports).
MAIN_SQL = """
SELECT c.competition_id AS id,
       c.name,
       c.event_date,
       s.sport_id       AS sport__id,
       s.name           AS sport__name
FROM competitions c
JOIN sports s ON s.sport_id = c.sport_id
ORDER BY c.competition_id
"""

# Дочерние запросы (связь «один ко многим»).
#   key   - имя поля со списком в результате;
#   sql   - запрос с одним параметром "?" (значение parent_key родителя);
#   parent_key - поле родительской записи, которое подставляется в "?".
CHILDREN = [
    {
        "key": "registrations",
        "parent_key": "id",
        "sql": """
            SELECT r.registration_id AS id,
                   r.start_number,
                   p.participant_id  AS participant__id,
                   p.full_name       AS participant__full_name,
                   p.category        AS participant__category,
                   t.name            AS participant__team__name,
                   t.city            AS participant__team__city,
                   res.time_seconds  AS result__time_seconds,
                   res.points        AS result__points,
                   res.place         AS result__place,
                   j.full_name       AS result__judge
            FROM registrations r
            JOIN participants p        ON p.participant_id = r.participant_id
            LEFT JOIN teams t          ON t.team_id = p.team_id
            LEFT JOIN results res      ON res.registration_id = r.registration_id
            LEFT JOIN judges j         ON j.judge_id = res.judge_id
            WHERE r.competition_id = ?
            ORDER BY r.start_number
        """,
    },
]

ROOT_TAG = "competitions"    # корневой тег XML
ITEM_TAG = "competition"     # тег одной записи в XML


# ----------------------------------------------------------------------------
# Извлечение данных из БД
# ----------------------------------------------------------------------------

def nest(flat_row: dict) -> dict:
    """Превращает плоскую строку с ключами вида a__b__c во вложенный словарь."""
    result: dict = {}
    for key, value in flat_row.items():
        parts = key.split("__")
        node = result
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = value
    return result


def fetch_all(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[dict]:
    cur = conn.execute(sql, params)
    columns = [d[0] for d in cur.description]
    return [nest(dict(zip(columns, row))) for row in cur.fetchall()]


def load_data(conn: sqlite3.Connection) -> list[dict]:
    records = fetch_all(conn, MAIN_SQL)
    for rec in records:
        for child in CHILDREN:
            rec[child["key"]] = fetch_all(conn, child["sql"], (rec[child["parent_key"]],))
    return records


# ----------------------------------------------------------------------------
# JSON
# ----------------------------------------------------------------------------

def to_json(records: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


# ----------------------------------------------------------------------------
# CSV: вложенность «схлопывается» в одну строку
# ----------------------------------------------------------------------------

def flatten(value, prefix: str = "") -> dict:
    """Плоское представление записи.

    Вложенный объект: ключи объединяются через "_" (sport_name).
    Список: значения каждого поля объединяются через ";" (в CSV нет массивов).
    """
    flat: dict = {}
    if isinstance(value, dict):
        for k, v in value.items():
            flat.update(flatten(v, f"{prefix}_{k}" if prefix else k))
    elif isinstance(value, list):
        columns: dict[str, list] = {}
        for item in value:
            for k, v in flatten(item, prefix).items():
                columns.setdefault(k, []).append(v)
        for k, values in columns.items():
            flat[k] = ";".join("" if v is None else str(v) for v in values)
    else:
        flat[prefix] = value
    return flat


def to_csv(records: list[dict], path: Path) -> None:
    rows = [flatten(r) for r in records]
    fieldnames: list[str] = []
    for row in rows:                      # объединение заголовков с сохранением порядка
        for k in row:
            if k not in fieldnames:
                fieldnames.append(k)
    # utf-8-sig: Excel корректно открывает кириллицу
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=",")
        writer.writeheader()
        writer.writerows(rows)


# ----------------------------------------------------------------------------
# XML
# ----------------------------------------------------------------------------

def singular(name: str) -> str:
    """registrations -> registration (тег элемента списка)."""
    return name[:-1] if name.endswith("s") else name + "_item"


def build_xml(parent: ET.Element, key: str, value) -> None:
    elem = ET.SubElement(parent, key)
    if isinstance(value, dict):
        for k, v in value.items():
            build_xml(elem, k, v)
    elif isinstance(value, list):
        for item in value:
            build_xml(elem, singular(key), item)
    elif value is None:
        elem.set("nil", "true")           # NULL из БД
    else:
        elem.text = str(value)


def to_xml(records: list[dict], path: Path,
           root_tag: str = ROOT_TAG, item_tag: str = ITEM_TAG) -> None:
    root = ET.Element(root_tag)
    for rec in records:
        build_xml(root, item_tag, rec)
    ET.indent(root, space="    ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


# ----------------------------------------------------------------------------
# YAML (собственный сериализатор, чтобы не требовать установки PyYAML)
# ----------------------------------------------------------------------------

_PLAIN = re.compile(r"^[A-Za-zА-Яа-яЁё_][\w .()/А-Яа-яЁё-]*$")
_RESERVED = {"true", "false", "null", "yes", "no", "on", "off", "~"}


def yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    s = str(value)
    if _PLAIN.match(s) and s.lower() not in _RESERVED and s == s.strip():
        return s
    return json.dumps(s, ensure_ascii=False)   # строка в двойных кавычках


def yaml_lines(value, indent: int = 0) -> list[str]:
    pad = "  " * indent
    lines: list[str] = []
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}{k}:")
                lines.extend(yaml_lines(v, indent + 1))
            elif isinstance(v, (dict, list)):
                lines.append(f"{pad}{k}: {'{}' if isinstance(v, dict) else '[]'}")
            else:
                lines.append(f"{pad}{k}: {yaml_scalar(v)}")
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)) and item:
                inner = yaml_lines(item, indent + 1)
                # первая строка вложенного блока идёт сразу после "- "
                lines.append(f"{pad}- {inner[0].lstrip()}")
                lines.extend(inner[1:])
            else:
                lines.append(f"{pad}- {yaml_scalar(item)}")
    return lines


def to_yaml(records: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(yaml_lines(records)) + "\n")



# ----------------------------------------------------------------------------
# Автоматическая выгрузка ВСЕХ таблиц БД (структура определяется по схеме)
# ----------------------------------------------------------------------------

# Столбцы с такими фрагментами в имени не выгружаются (секретные данные)
SENSITIVE = ("password",)


def list_tables(conn: sqlite3.Connection) -> list[str]:
    return [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name")]


def foreign_keys(conn: sqlite3.Connection, table: str) -> dict[str, tuple[str, str]]:
    """{столбец: (родительская таблица, столбец родителя)} по PRAGMA foreign_key_list."""
    return {r[3]: (r[2], r[4]) for r in conn.execute(f"PRAGMA foreign_key_list({table})")}


def fetch_table(conn: sqlite3.Connection, table: str, where: tuple | None = None,
                visited: tuple = ()) -> list[dict]:
    """Строки таблицы (все или по условию where=(столбец, значение)).

    Внешние ключи заменяются вложенными объектами родительских записей.
    """
    sql, params = f"SELECT * FROM {table}", ()
    if where:
        sql, params = f"{sql} WHERE {where[0]} = ?", (where[1],)
    cur = conn.execute(sql, params)
    columns = [d[0] for d in cur.description]
    fks = foreign_keys(conn, table)
    rows = []
    for values in cur.fetchall():
        rec: dict = {}
        for col, val in zip(columns, values):
            if any(w in col.lower() for w in SENSITIVE):
                continue
            if col in fks and val is not None and table not in visited:
                parent_table, parent_col = fks[col]
                parents = fetch_table(conn, parent_table, (parent_col, val), visited + (table,))
                if parents:
                    key = col[:-3] if col.endswith("_id") else col
                    rec[key] = parents[0]
                    continue
            rec[col] = val
        rows.append(rec)
    return rows


def export_all_tables(conn: sqlite3.Connection) -> list[str]:
    """Для каждой таблицы создаёт out/<таблица>/data.json|csv|xml|yaml."""
    exported = []
    for table in list_tables(conn):
        records = fetch_table(conn, table)
        folder = OUT_DIR / table
        folder.mkdir(parents=True, exist_ok=True)
        to_json(records, folder / "data.json")
        to_csv(records, folder / "data.csv")
        to_xml(records, folder / "data.xml", table, singular(table))
        to_yaml(records, folder / "data.yaml")
        exported.append(f"{table} ({len(records)})")
    return exported

# ----------------------------------------------------------------------------

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)   # папка src/out создаётся автоматически

    if not DB_PATH.exists():                     # БД ещё нет - создаём из schema.sql
        init_db().close()

    conn = sqlite3.connect(DB_PATH)
    try:
        records = load_data(conn)
        tables = export_all_tables(conn)
    finally:
        conn.close()

    to_json(records, OUT_DIR / "data.json")
    to_csv(records, OUT_DIR / "data.csv")
    to_xml(records, OUT_DIR / "data.xml")
    to_yaml(records, OUT_DIR / "data.yaml")

    print(f"Записей выгружено: {len(records)}")
    for name in ("data.json", "data.csv", "data.xml", "data.yaml"):
        print(f"  out/{name}")
    print("Все таблицы БД (out/<таблица>/data.*): " + ", ".join(tables))


if __name__ == "__main__":
    main()
