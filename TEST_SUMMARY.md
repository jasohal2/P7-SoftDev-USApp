# Test Summary Report

Date: 2026-02-10
Project: GUDLFT Registration (P7-SoftDev-USApp)
Tester: Automated (GitHub Copilot)

## Test Scope
Functional requirements and regression tests per tests/README.md and functional spec.

## Environment
- OS: macOS
- Python: 3.9.6 (venv)
- Frameworks: Flask, pytest, coverage

## Test Execution
- Command: pytest -q
- Result: 14 passed

## Coverage
- Command: coverage run -m pytest -q
- Command: coverage report -m
- Total coverage: 93%
- server.py: 85%

## Functional Requirements Coverage
- Load clubs/competitions from JSON: PASS
- Valid login (email): PASS
- Invalid login returns 401: PASS
- Logged-in user can view competitions list: PASS
- View competition details and available spots: PASS
- Booking form uses points (1 per entry): PASS
- Success booking updates points and spots: PASS
- Errors for insufficient points: PASS
- Errors for booking > 12 spots: PASS
- Errors for booking > available spots: PASS
- Past competition booking forbidden: PASS
- Public clubs list and points: PASS

## Notes / Risks
- Past competitions in sample data require at least one future competition to validate booking flow.
- Flake8 configured to exclude .venv and allow max line length 99.

## Overall Status
PASS
