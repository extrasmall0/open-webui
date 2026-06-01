def escape_like_query(query: str) -> str:
    return query.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')


def contains_pattern(query: str) -> str:
    return f'%{escape_like_query(query)}%'
