from config import TABLE_TITLES, COLUMN_TITLES

# translate.py
def rus_to_eng_col(table, rus_col):
    mapping = COLUMN_TITLES.get(table, {})
    for eng, rus in mapping.items():
        if rus.lower() == rus_col.lower():
            return eng
    return rus_col  # если не нашли, используем как есть (вдруг введено англ.)

def eng_to_rus_col(table, eng_col):
    return COLUMN_TITLES.get(table, {}).get(eng_col, eng_col)
