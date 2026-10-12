# Contributing

Use a private repository while developing financial integration concepts. Work in feature branches and require CI to pass before merge. Write tests for each state transition, API boundary and database migration. Do not add real user information, bank identifiers, actual partner bank keys or vendor secrets. Do not modify a payment instrument without independent review. Run `python scripts/doctor.py --full` (after installing dependencies) and include the executed test results with the pull request.
