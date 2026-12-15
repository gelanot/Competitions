from db.database import get_connection


class BaseRepository:
    """Базовый репозиторий: SQL изолирован от сервисов и интерфейса."""

    def __init__(self, table, model, id_column, columns):
        self.table = table
        self.model = model
        self.id_column = id_column
        self.columns = columns

    def _model(self, row):
        if row is None:
            return None
        values = {key: row[key] for key in row.keys()
                  if key in self.model.__dataclass_fields__}
        return self.model(**values)

    def create(self, **data):
        allowed = set(self.columns) - {self.id_column}
        clean = {k: v for k, v in data.items() if k in allowed}
        if not clean:
            raise ValueError("Не переданы данные для добавления")
        names = ", ".join(clean)
        marks = ", ".join("?" for _ in clean)
        conn = get_connection()
        try:
            cur = conn.execute(
                f"INSERT INTO {self.table} ({names}) VALUES ({marks})",
                tuple(clean.values())
            )
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, item_id):
        conn = get_connection()
        try:
            row = conn.execute(
                f"SELECT * FROM {self.table} WHERE {self.id_column} = ?",
                (item_id,)
            ).fetchone()
            return self._model(row)
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            rows = conn.execute(
                f"SELECT * FROM {self.table} ORDER BY {self.id_column}"
            ).fetchall()
            return [self._model(row) for row in rows]
        finally:
            conn.close()

    def update(self, item_id, **data):
        allowed = set(self.columns) - {self.id_column}
        clean = {k: v for k, v in data.items() if k in allowed}
        if not clean:
            raise ValueError("Нет полей для изменения")
        assignments = ", ".join(f"{key} = ?" for key in clean)
        conn = get_connection()
        try:
            cur = conn.execute(
                f"UPDATE {self.table} SET {assignments} "
                f"WHERE {self.id_column} = ?",
                (*clean.values(), item_id)
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()

    def delete(self, item_id):
        conn = get_connection()
        try:
            cur = conn.execute(
                f"DELETE FROM {self.table} WHERE {self.id_column} = ?",
                (item_id,)
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()
