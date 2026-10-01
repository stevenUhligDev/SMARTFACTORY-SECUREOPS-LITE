# Factory Agent - Planning

## Machines

- Robotic arm
- Conveyor belt
- Lift
- Welding robot (planned extension)

## Shared Sensor Data

- `machine_id`
- `machine_type`
- `temperature_celsius`
- `status`
- `runtime_seconds`
- `error_code`
- `timestamp`

The Factory Agent creates sensor readings from simulated machine states.

Sensor readings can be converted into JSON-friendly dictionaries before they are sent to the backend.

## Current Classes

### Machine

Responsibilities:

- stores `machine_id`
- stores `machine_type`
- stores current temperature
- stores current status
- stores `runtime_seconds`
- stores optional `error_code`
- advances runtime and temperature while running
- cools down while sleeping
- checks for overheating
- marks itself as error when overheating occurs

### SensorReading

Responsibilities:

- stores a snapshot of a machine state
- contains all shared sensor data fields
- can be converted into a dictionary with `to_dict()`
- provides JSON-friendly data, including timestamp as ISO string

### Agent

Responsibilities:

- registers machines
- creates sensor readings from machine states
- collects current sensor readings
- keeps a history of collected readings
- runs a simulation cycle with `run_cycle()`
- currently sends sensor readings to the backend using HTTPX
- collects the result of every HTTP request
- continues processing remaining readings after network errors

Current cycle order:

1. advance registered machines
2. check for overheating
3. collect sensor readings

## Application Runner

A dedicated `runner.py` now acts as the application entry point for the Factory Agent.

Its responsibility is orchestration, not domain logic.

Current application flow:

1. create a `Machine`
2. create an `Agent`
3. register the machine in the agent
4. execute `run_cycle()`
5. receive the current sensor readings
6. send the readings to the backend
7. receive the transmission results

The runner uses a `main()` function as the explicit application entry point.

The guard:

`if __name__ == "__main__":`

ensures that `main()` is executed only when the runner is started directly.

Importing `factory_agent.runner` does not start the pipeline and does not send HTTP requests.

This avoids unintended side effects when the module is imported by other Python code or tests.

The runner has been verified manually against the running FastAPI backend.

A complete local flow now works:

`Machine -> Agent -> SensorReading -> HTTPX -> FastAPI -> Pydantic -> In-Memory Storage`

## Backend Communication

The Factory Agent communicates with the FastAPI backend using HTTP.

Current backend endpoint:

`POST /readings`

Current local backend URL:

`http://127.0.0.1:8000/readings`

The URL is currently stored as the module constant:

`BACKEND_URL`

The method:

`send_sensor_readings_to_backend()`

receives:

- a backend URL
- a list of `SensorReading` objects

For each reading:

1. convert the reading with `to_dict()`
2. send the dictionary using `httpx.post()`
3. use a request timeout
4. collect the result
5. continue with the next reading

## HTTP Result Structure

Each transmission creates a result dictionary containing:

- `reading`
- `http_status_code`
- `response_body`
- `error`

Successful request example:

- `http_status_code`: `201`
- `response_body`: backend response
- `error`: `None`

Network error example:

- `http_status_code`: `None`
- `response_body`: `None`
- `error`: HTTPX request exception

HTTP error responses such as `422` are still valid HTTP responses.

Network errors such as `ConnectError` may occur without any HTTP response.

## Error Handling

Network exceptions are currently caught using HTTPX request exceptions.

A network failure should not stop the complete batch of sensor readings.

Each reading receives its own transmission result.

Retry logic, logging, and monitoring are planned for later project stages.

## Implemented Tests

- Agent initializes with empty machine and reading lists
- Agent can register machines
- Agent can create sensor readings
- Agent can collect current sensor readings
- Agent keeps a reading history
- Agent run cycle advances running machines
- Agent detects overheating before collecting a reading
- Sensor readings are converted into JSON-friendly dictionaries
- successful backend communication is tested with a fake HTTP response
- network errors are tested with a fake `ConnectError`
- network errors are stored in the result structure
- processing continues when multiple readings fail to send
- HTTP calls are isolated with pytest `monkeypatch`

Current complete test suite:

- 28 tests passing

## HTTP Testing

Agent HTTP tests do not require a running FastAPI backend.

The real call:

`httpx.post()`

is replaced during tests using pytest `monkeypatch`.

### Happy Path

A `FakeResponse` provides:

- `status_code = 201`
- a `json()` method

This allows the Agent to process the fake response in the same way as the relevant parts of a real HTTPX response.

### Network Error

A fake HTTP function raises:

`httpx.ConnectError`

The test verifies that:

- the Agent does not crash
- the error is stored
- no HTTP status code is stored
- no response body is stored
- additional readings are still processed

## Problem Documentation

### Wrong Runtime Type During Manual Smoke Test

Problem:

`run_cycle()` failed while increasing `runtime_seconds`.

Error:

`TypeError: can only concatenate str (not "int") to str`

Cause:

`runtime_seconds` contained a string instead of an integer during the manual test.

Learning:

Python type annotations such as `runtime_seconds: int` do not automatically enforce the type at runtime.

### HTTP Connection Refused

Problem:

The Agent could not connect to a backend port during a manual test.

Error:

`ConnectError: Connection refused`

Cause:

No server was listening on the selected port.

Solution:

The Agent now catches HTTPX request errors and stores them in the result structure.

Learning:

A network error does not necessarily provide an HTTP status code or response body.

### Fake HTTP Function Signature

Problem:

The first monkeypatch test failed because the fake HTTP function expected an additional `self` parameter.

Cause:

The fake function was a normal function, not an instance method.

Learning:

A replacement function used with `monkeypatch` must accept the arguments used by the original call.


## Current Learning Focus

- object-oriented responsibilities
- separation of concerns
- application orchestration
- Python module entry points
- `__name__` and `__main__`
- side effects during imports
- Python lists and dictionaries
- JSON serialization
- HTTP client communication
- HTTP status codes
- request timeouts
- exception handling
- test doubles
- pytest monkeypatch
- component tests
- integration tests
- debugging with VS Code
- robust batch processing

## Planned Refactoring

The complete local end-to-end flow is now working.

This is the planned point to begin targeted refactoring before Docker adds additional infrastructure complexity.

### Factory Agent

The `Agent` currently has responsibilities for both machine/reading coordination and HTTP communication.

The next refactoring candidate is to separate backend communication into a dedicated component, for example a backend client.

Target responsibility split:

- `Machine` -> state and domain logic
- `SensorReading` -> reading data
- `Agent` -> machine and reading coordination
- backend client -> HTTP communication and transport error handling
- `runner.py` -> application orchestration

The exact class and module names should be decided during the refactoring and not introduced only for abstraction's sake.

### Backend

After the Factory Agent refactoring, the backend should be reviewed.

Possible later separation:

- application setup
- Pydantic models
- storage
- routes

The backend should remain simple until the separation provides a clear maintenance or testing benefit.

## Next Steps

1. commit the application-runner milestone
2. refactor HTTP communication out of `Agent`
3. run the complete regression test suite
4. review and refactor backend responsibilities
5. verify the end-to-end pipeline again
6. start Docker and Docker Compose only after the current architecture is stable