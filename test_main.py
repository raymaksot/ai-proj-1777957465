import pytest
from io import StringIO
import sys
from collections import Counter
from main import parse_log_line, read_log_lines, print_counts, main


def test_parse_log_line_valid_status():
    line = '127.0.0.1 - - [10/Oct/2000:13:55:36 -0700] "GET /index.html HTTP/1.1" 200 2326'
    assert parse_log_line(line) == '200'


def test_parse_log_line_no_match():
    line = '127.0.0.1 - - [10/Oct/2000:13:55:36 -0700] "GET /index.html HTTP/1.1"'
    assert parse_log_line(line) is None


def test_parse_log_line_empty():
    assert parse_log_line('') is None


def test_parse_log_line_malformed():
    line = 'some garbage 123'
    assert parse_log_line(line) is None


def test_read_log_lines(monkeypatch):
    test_input = "line1\nline2\nline3\n"
    monkeypatch.setattr('sys.stdin', StringIO(test_input))
    lines = read_log_lines('dummy')
    assert lines == ['line1', 'line2', 'line3']


def test_print_counts(capsys):
    counter = Counter({'200': 3, '404': 1})
    print_counts(counter)
    captured = capsys.readouterr()
    expected_out = (
        "HTTP Status Code Counts\n"
        "========================\n"
        "200 : 3\n"
        "404 : 1\n"
    )
    assert captured.out == expected_out


def test_print_counts_empty(capsys):
    counter = Counter()
    print_counts(counter)
    captured = capsys.readouterr()
    assert captured.out == "No status codes found.\n"


def test_main_no_args(capsys, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['program'])
    main()
    captured = capsys.readouterr()
    assert "No log file provided. Using built-in sample data." in captured.out
    assert "HTTP Status Code Counts" in captured.out
    # sample contains 5 lines with status 200
    assert "200 : 5" in captured.out


def test_main_with_args(capsys, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['program', 'fake.log'])
    test_log = '127.0.0.1 - - [date] "GET / HTTP/1.1" 200 1234\n'
    monkeypatch.setattr('sys.stdin', StringIO(test_log))
    main()
    captured = capsys.readouterr()
    assert "Reading from stdin" in captured.out
    assert "200 : 1" in captured.out
    assert "Processed 1 lines" in captured.out


def test_main_with_no_valid_lines(capsys, monkeypatch):
    """Edge case: stdin contains lines with no status codes."""
    monkeypatch.setattr(sys, 'argv', ['program', 'empty.log'])
    monkeypatch.setattr('sys.stdin', StringIO("garbage line\n"))
    main()
    captured = capsys.readouterr()
    assert "Processed 1 lines, found 0 with status codes." in captured.out
    assert "No status codes found." in captured.out