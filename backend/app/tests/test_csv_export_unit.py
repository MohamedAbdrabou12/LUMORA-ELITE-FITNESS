import csv
import io

import pytest

from app.modules.admin.export import COLUMNS, render_csv, safe_cell


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ('=HYPERLINK("http://evil")', '\'=HYPERLINK("http://evil")'),
        ("+971501234567", "'+971501234567"),
        ("-1", "'-1"),
        ("@SUM(A1)", "'@SUM(A1)"),
        ("\tcmd", "'\tcmd"),
        ("Sara Ahmed", "Sara Ahmed"),
        ("سارة أحمد", "سارة أحمد"),
        (None, ""),
        (3, "3"),
    ],
)
def test_safe_cell(value: object, expected: str) -> None:
    assert safe_cell(value) == expected


def test_render_csv_has_bom_header_and_crlf() -> None:
    body = render_csv([["2026-12-01T10:00:00", "=cmd", "a@example.com", *[""] * 12]])
    assert body.startswith("﻿".encode())
    text = body.decode("utf-8-sig")
    assert "\r\n" in text
    rows = list(csv.reader(io.StringIO(text)))
    assert tuple(rows[0]) == COLUMNS
    assert rows[1][1] == "'=cmd"
