# Machine Data Pipeline with Python


## Project Goal

- short explain: safe IoT-Data-Pipeline for a simulated Factory environment


## Learning Goals

- Python

- REST APIs

- FastAPI

- Pydantic validation

- Docker

- CI/CD

- Security scanning

- Logging

- AWS basics

- Infrastructure as code


## Project Phases

1. Factory Agent

2. FastAPI Backend

3. Docker and Docker Compose

4. CI/CD

5. AWS Minimal Deployment

6. Compliance Scanner

7. Infrastructure as Code


## Current Status

- Phase 1: Factory Agent is mostly complete.

- Local Python project setup is complete.

- Basic package structure with `src` layout is working.

- `Machine`, `SensorReading`, and `Agent` are implemented.

- Unit tests with pytest are passing.

- The agent can register machines, create sensor readings, collect current readings, and keep a reading history.

- Sensor reading creation was refactored from `Machine` into `Agent` to improve separation of responsibilities.

- `run_cycle()` is implemented and tested.

- A cycle currently advances registered machines, checks for overheating, and then collects sensor readings.

- Overheated machines are marked with status `error` and error code `ERR_OVERHEAT` before sensor readings are created.

- `SensorReading` can be converted into a dictionary with `to_dict()`.

- Sensor readings can be serialized from dictionary format into JSON and loaded back into a Python dictionary.

- Phase 2: FastAPI Backend has been started.

- A separate `backend` package with `src` layout has been created.

- FastAPI, Pydantic, Uvicorn, and HTTPX have been added as backend-related dependencies.

- A basic health endpoint `GET /health` is implemented and tested.

- The endpoint `POST /readings` is implemented as a first version.

- Incoming sensor reading data is validated with a Pydantic model.

- Valid sensor readings are accepted with status code `201`.

- Invalid sensor readings with missing required fields are rejected with status code `422`.

- The backend stores validated sensor readings temporarily in memory.

- `GET /readings` is implemented and returns the currently stored sensor readings.

- `GET /readings` returns an empty list when no readings are available.

- API tests use a pytest fixture to keep the in-memory storage isolated between tests.

- The API supports the basic Create and Read flow for sensor readings.

- The Factory Agent can send sensor readings to the FastAPI backend using HTTPX.

- HTTP communication uses a configurable backend URL and a request timeout.

- Network errors are handled without stopping the processing of remaining sensor readings.

- Agent HTTP behavior is tested with pytest `monkeypatch` and test doubles without requiring a running backend.

- A dedicated `runner.py` now acts as the application entry point and orchestrates one complete local pipeline cycle.

- The runner creates and registers machines, executes `run_cycle()`, sends the resulting sensor readings to the backend, and receives 
transmission results.

- `main()` and the `if __name__ == "__main__"` guard ensure that the pipeline starts only when the runner is executed directly and does not trigger HTTP requests when the module is only imported.

- A complete local end-to-end data flow from machine simulation to FastAPI backend storage has been verified successfully.

- 28 automated tests are currently passing.