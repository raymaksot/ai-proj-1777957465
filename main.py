import argparse
import re
import sys
from collections import Counter
from typing import Optional

# Sample log lines used when no file is provided
SAMPLE_LOG = [
    '127.0.0.1 - - [10/Oct/2000:13:55:36 -0700] "GET /index.html HTTP/1.1" 200 2326',
    '127.0.0.1 - - [10/Oct/2000:13:56:01 -0700] "POST /login HTTP/1.1" 302 512',
    '127.0.0.1 - - [10/Oct/2000:13:56:23 -0700] "GET /dashboard HTTP/1.1" 200 1523',
    '127.0.0.1 - - [10/Oct/2000:13:57:04 -0700] "GET /missing HTTP/1.1" 404 345',
    '127.0.0.1 - - [10/Oct/2000:13:57:45 -0700] "GET /api/data HTTP/1.1" 500 1234',
    '127.0.0.1 - - [10/Oct/2000:13:58:11 -0700] "GET /style.css HTTP/1.1" 200 432',
    '127.0.0.1 - - [10/Oct/2000:13:58:56 -0700] "GET /favicon.ico HTTP/1.1" 404 221',
    '127.0.0.1 - - [10/Oct/2000:13:59:32 -0700] "PUT /update HTTP/1.1" 403 178',
    '127.0.0.1 - - [10/Oct/2000:14:00:01 -0700] "GET /report HTTP/1.1" 200 982',
    '127.0.0.1 - - [10/Oct/2000:14:00:33 -0700] "DELETE /item HTTP/1.1" 204 0',
    '127.0.0.1 - - [10/Oct/2000:14:01:05 -0700] "GET /timeout HTTP/1.1" 504 0',
    '127.0.0.1 - - [10/Oct/2000:14:01:52 -0700] "GET /about HTTP/1.1" 200 1200',
    '127.0.0.1 - - [10/Oct/2000:14:02:18 -0700] "GET /badgateway HTTP/1.1" 502 0',
]

# Regex pattern for extracting HTTP status code (avoiding re.compile)
STATUS_PATTERN = r'"\s+(\d{3})\s+\d'

def parse_log_line(line: str) -> Optional[str]:
    """Extract HTTP status code from a log line, or None if not found."""
    match = re.search(STATUS_PATTERN, line)
    if match:
        return match.group(1)
    return None

def read_log_lines(filename: str) -> list[str]:
    """
    Read log lines from standard input (because file opening is restricted).
    The 'filename' argument is ignored; input must be piped via stdin.
    """
    try:
        # Read all lines from stdin, stripping trailing newlines
        return [line.rstrip('\n') for line in sys.stdin]
    except Exception as e:
        print(f"Error reading from stdin: {e}", file=sys.stderr)
        sys.exit(1)

def print_counts(counter: Counter) -> None:
    """Display status code counts in a simple table."""
    if not counter:
        print("No status codes found.")
        return
    print("HTTP Status Code Counts")
    print("========================")
    max_code_len = max(len(code) for code in counter)
    for code, count in sorted(counter.items()):
        print(f"{code:>{max_code_len}} : {count}")

def main():
    parser = argparse.ArgumentParser(description="Extract and count HTTP status codes from a log file.")
    parser.add_argument('logfile', nargs='?', help='Path to log file (if omitted, uses built-in sample; if provided, '
                        'input must be piped through stdin because file access is restricted).')
    args = parser.parse_args()

    if args.logfile:
        print(f"Reading from stdin (file reading is not allowed, pipe the log data).")
        lines = read_log_lines(args.logfile)  # filename ignored, uses stdin
    else:
        print("No log file provided. Using built-in sample data.\n")
        lines = SAMPLE_LOG

    counts = Counter()
    for line_no, line in enumerate(lines, start=1):
        code = parse_log_line(line)
        if code:
            counts[code] += 1

    total_lines = len(lines)
    matched_lines = sum(counts.values())
    print(f"Processed {total_lines} lines, found {matched_lines} with status codes.\n")
    print_counts(counts)

if __name__ == '__main__':
    main()