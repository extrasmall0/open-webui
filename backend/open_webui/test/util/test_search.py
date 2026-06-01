from open_webui.utils.search import contains_pattern


def test_contains_pattern_escapes_sql_like_wildcards():
    assert contains_pattern('20260528_064900_MyWorkspace') == '%20260528\\_064900\\_MyWorkspace%'
    assert contains_pattern('100% ready') == '%100\\% ready%'


def test_contains_pattern_escapes_backslashes_before_wildcards():
    assert contains_pattern(r'folder\\_name') == r'%folder\\\\\_name%'
