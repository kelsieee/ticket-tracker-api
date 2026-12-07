import argparse
import csv
from pathlib import Path
 
from pydantic import ValidationError

from app.schemas import TicketCreate

# Aliases people type in the CSV -> the value our Status enum accepts
STATUS_MAP: dict[str, str] = {"in progress": "in_progress", "wip": "in_progress"}

def clean_row(row: dict[str, str]) -> dict[str, str]:
    """Strip whitespace, lowercase status/priority, map aliases via STATUS_MAP."""
    cleaned: dict[str, str] = {}

    for key, value in row.items():
        key = key.strip()
        value = (value or "").strip()  # a short CSV row gives None, so use "" instead

        # A blank cell means "not provided". Leave the key out so the
        # schema default applies (an empty string would fail validation).
        if value == "":
            continue

        cleaned[key] = value #adds the key-value pair to the cleaned dictionary, where the key is the stripped key and the value is the stripped value

    # Normalise case: "Open", "HIGH" -> "open", "high"
    for field in ("status", "priority"):
        if field in cleaned:
            cleaned[field] = cleaned[field].lower()

    # Map aliases: "in progress", "wip" -> "in_progress"
    if "status" in cleaned:
        cleaned["status"] = STATUS_MAP.get(cleaned["status"], cleaned["status"]) #this looks up the value of cleaned["status"] in STATUS_MAP. If it is found, it returns the corresponding value. If it is not found, it returns the original value of cleaned["status"].

    return cleaned


def parse_ticket(row: dict[str, str]) -> TicketCreate | None:
    """Clean the row, validate with TicketCreate. Return None if invalid."""
    cleaned = clean_row(row)
    try:
        return TicketCreate.model_validate(cleaned) #validate the dictionary against the TicketCreate schema. If it passes validation, return a TicketCreate object.
    except ValidationError:
        return None


def read_tickets(path: Path) -> list[TicketCreate]:
    """Read CSV, parse each row, skip invalid rows, skip duplicate titles. returns a list of TicketCreate objects."""
    tickets: list[TicketCreate] = []
    seen_titles: set[str] = set()
    read = invalid = duplicates = 0

    with open(path, "r", newline="", encoding="utf-8") as infile:
        #DictReader reads the first line and remembers it as the header: ["title", "status", "priority"] For each following line, it zips the header with the values
        reader = csv.DictReader(infile)  #like a generator that yields a dictionary for each row, where the keys are the column names from the header and the values are the corresponding values from that row.
        
        for row in reader:# {"title": "Fix login",   "status": "In Progress", "priority": "HIGH"} behaves like a list of dictionaries
            read += 1

            ticket = parse_ticket(row)
            if ticket is None:
                invalid += 1
                continue

            # Compare titles ignoring case, so "UPDATE DOCS" == "update docs"
            title_key = ticket.title.lower()
            if title_key in seen_titles:
                duplicates += 1
                continue

            seen_titles.add(title_key)
            tickets.append(ticket)

    print(f"Rows read: {read}")
    print(f"Invalid rows skipped: {invalid}")
    print(f"Duplicates skipped: {duplicates}")
    return tickets #list of TicketCreate objects that have been validated and cleaned, with duplicates removed

def main() -> None:
    """Parse the CSV path from argparse, call read_tickets, print how many loaded."""
    #python csv_cleaner.py sample_tickets.csv
    parser = argparse.ArgumentParser(description="Import tickets from a CSV file.") #Creates the parser object. The description shows up in the help text.
    parser.add_argument("csv_file", type=Path, help="path to the tickets CSV") #type=Path converts the text you typed ("tickets.csv") into a Path object automatically.
    args = parser.parse_args() #args.csv_file is the Path you passed in

    if not args.csv_file.exists():
        parser.error(f"file not found: {args.csv_file}")  # prints usage, exits with 2

    tickets = read_tickets(args.csv_file) #args.csv_file is a Path object sample_tickets.csv that points to the CSV file you want to read. 
    print(f"Tickets loaded: {len(tickets)}")


if __name__ == "__main__":
    main()
