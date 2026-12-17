from pathlib import Path

from scripts.import_tickets import clean_row, parse_ticket, read_tickets


#test the logic in import_tickets.py
def test_duplicate_titles_skipped(tmp_path: Path) -> None: #fixture
    f = tmp_path / "t.csv" #this creates a temporary file path for the test <temp folder>/t.csv
    f.write_text("title,status\nFix bug,open\nFix bug,open\n", encoding="utf-8") #creates a CSV file with two rows, both with the same title "Fix bug"
    assert len(read_tickets(f)) == 1

def test_invalid_rows_skipped(tmp_path: Path) -> None:
    f = tmp_path / "t.csv" #this creates a temporary file path for the test <temp folder>/t.csv
    f.write_text("title,status\n,open\nFix bug,open\n", encoding="utf-8")
    assert len(read_tickets(f)) == 1

def test_clean_row_strips_whitespace() -> None:
    row = {"title": "  Fix bug  ", "status": "  open  "}
    cleaned = clean_row(row)
    assert cleaned["title"] == "Fix bug"
    assert cleaned["status"] == "open"

def test_clean_row_maps_in_progress() -> None:
    row = {"title": "Fix bug", "status": "In Progress"}
    cleaned = clean_row(row)
    assert cleaned["status"] == "in_progress"

def test_parse_ticket_returns_none_for_empty_title() -> None:
    row = {"title": "", "status": "open"}
    ticket = parse_ticket(row)
    assert ticket is None
