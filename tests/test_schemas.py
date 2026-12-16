import pytest
from pydantic import ValidationError
from app.schemas import TicketCreate, TicketRead, UserRegister, UserRead

# tests the rules in schemas.py
def test_valid_ticket_is_accepted() -> None:
    t = TicketCreate(title="Fix login bug")
    assert t.status.value == "open"  #the default value for status is "open"

def test_short_title_is_rejected() -> None:
    #expect a ValidationError to be raised when we try to create a TicketCreate object with a title that is too short
    with pytest.raises(ValidationError) as e: 
        TicketCreate(title="ab")
    assert "title" in str(e.value) #the title must be at least 3 characters long

def test_invalid_status_is_rejected() -> None:
    #expect a ValidationError to be raised when we try to create a TicketCreate object with an invalid status
    with pytest.raises(ValidationError ) as e:
        TicketCreate(title="Fix login bug", status="invalid_status")
    assert "status" in str(e.value)  #the status must be one of the allowed values: "open", "in_progress", or "closed"

def test_defaults_apply() -> None:
    t = TicketCreate(title="Fix login bug")
    assert t.status.value == "open"
    assert t.priority.value == "medium" #the default value for priority is "medium"

def test_bad_email_is_rejected() -> None:
    #expect a ValidationError to be raised when we try to create a UserCreate object with an invalid email  
    with pytest.raises(ValidationError) as e:
        UserRegister(name="John Doe", email="invalid_email", password="a-long-password")
    assert "email" in str(e.value) #the email must be a valid email address
        

