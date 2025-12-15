import psycopg2
from psycopg2 import sql
# db.py
class DB:
    def __init__(self, cfg):
        self.cfg = cfg
        self.conn = None
        self.connect()

    def connect(self):
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass
        self.conn = psycopg2.connect(**self.cfg)
        self.conn.autocommit = False

    def query(self, query_text, params=None, fetch=False):
        cur = self.conn.cursor()
        try:
            cur.execute(query_text, params)
            if fetch:
                res = cur.fetchall()
            else:
                res = None
            return res
        except Exception as e:
            self.conn.rollback()
            cur.close()
            raise e
        finally:
            cur.close()

    def fetch_columns(self, table_name):
        q = """
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
        ORDER BY ordinal_position
        """
        cur = self.conn.cursor()
        try:
            cur.execute(q, (table_name,))
            return cur.fetchall()
        finally:
            cur.close()

    def _cast_value(self, table, column, value):
        """Приведение значения к типу столбца"""
        cur = self.conn.cursor()
        try:
            cur.execute("""
                SELECT data_type
                FROM information_schema.columns
                WHERE table_name = %s AND column_name = %s
            """, (table, column))
            col_type = cur.fetchone()[0]
        finally:
            cur.close()

        if value is None:
            return None

        if col_type in ('integer', 'bigint', 'smallint'):
            return int(value)
        elif col_type in ('numeric', 'real', 'double precision', 'decimal'):
            return float(value)
        elif col_type in ('boolean',):
            if isinstance(value, str):
                return value.lower() in ('true', '1', 't', 'yes')
            return bool(value)
        else:  # text, varchar, char, date, timestamp и др.
            return str(value)

    def insert(self, table, columns, values):
        # Приведение типов
        values = [self._cast_value(table, c, v) for c, v in zip(columns, values)]

        cols = sql.SQL(',').join(map(sql.Identifier, columns))
        vals = sql.SQL(',').join(sql.Placeholder() * len(values))
        q = sql.SQL('INSERT INTO {table} ({cols}) VALUES ({vals})').format(
            table=sql.Identifier(table), cols=cols, vals=vals)
        cur = self.conn.cursor()
        try:
            cur.execute(q, values)
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            cur.close()

    def update(self, table, pk_col, pk_value, columns, values):
        # Приведение типов значений
        values = [self._cast_value(table, c, v) for c, v in zip(columns, values)]
        pk_value = self._cast_value(table, pk_col, pk_value)

        set_clause = sql.SQL(',').join(
            sql.SQL('{} = {}').format(sql.Identifier(c), sql.Placeholder()) for c in columns
        )


        q = sql.SQL('UPDATE {table} SET {set_clause} WHERE {pk} = {pk_placeholder}').format(
            table=sql.Identifier(table), set_clause=set_clause,
            pk=sql.Identifier(pk_col), pk_placeholder=sql.Placeholder()
        )
        cur = self.conn.cursor()
        try:
            cur.execute(q, values + [pk_value])
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            cur.close()

    def delete(self, table, pk_col, pk_value):
        q = sql.SQL('DELETE FROM {table} WHERE {pk} = {pk_placeholder}').format(
            table=sql.Identifier(table), pk=sql.Identifier(pk_col), pk_placeholder=sql.Placeholder())
        cur = self.conn.cursor()
        try:
            cur.execute(q, (pk_value,))
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            cur.close()
