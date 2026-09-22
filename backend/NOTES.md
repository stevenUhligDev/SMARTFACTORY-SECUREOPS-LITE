# FastAPI Backend - Planning

## Current Backend Structure

The backend is located in the `backend` directory.

The importable Python package is called `factory_backend`.

Current backend structure:

- `backend/src/factory_backend/main.py`
- `backend/src/factory_backend/__init__.py`
- `backend/tests/test_readings_api.py`
- `backend/pyproject.toml`

## Current Backend Goal

The backend receives sensor reading data from clients such as the Factory Agent.

Incoming data is validated before it is accepted.

Validated sensor readings are currently stored temporarily in memory.

Permanent storage, authentication, and deployment are planned for later project stages.

## Implemented Endpoints

### `GET /health`

The health endpoint is used as a simple smoke test.

It checks whether the FastAPI application is reachable.

Expected response:

- status code `200`
- response body contains status `ok`

### `POST /readings`

The endpoint receives sensor reading data in JSON format.

Incoming data is validated using a Pydantic model.

Valid readings:

- return status code `201`
- are stored temporarily in memory
- are returned in the response body

Invalid request data is rejected by FastAPI/Pydantic validation.

### `GET /readings`

The endpoint returns the sensor readings currently stored in memory.

If no readings exist, it returns an empty list.

## Reading Model

The API uses a Pydantic model called `Reading`.

The model validates the following fields:

- `machine_id`
- `machine_type`
- `temperature_celsius`
- `status`
- `runtime_seconds`
- `error_code`
- `timestamp`

Required fields:

- `machine_id`
- `machine_type`
- `temperature_celsius`
- `status`
- `runtime_seconds`
- `timestamp`

Optional fields:

- `error_code`

## Current API Behavior

Valid sensor reading:

`POST /readings`

Result:

- status code `201`
- validated reading returned
- reading stored in memory

Missing required field:

Result:

- status code `422`

The validation is handled automatically by FastAPI and Pydantic before the endpoint logic is executed.

## In-Memory Storage

Validated sensor readings are currently stored in a module-level list.

This storage is temporary.

The data is lost when the application process is restarted.

This is intentional for the current project stage because the first goal is to establish and test the complete data flow before introducing database complexity.

## Test Isolation

API tests share the same in-memory storage during execution.

An autouse pytest fixture clears the storage:

- before every API test
- after every API test

This prevents test data from one test influencing another test.

## Implemented API Tests

- health endpoint returns status code `200`
- health endpoint returns status `ok`
- `POST /readings` accepts valid sensor reading data
- valid readings return status code `201`
- validated reading data is returned
- missing `machine_id` returns status code `422`
- missing `timestamp` returns status code `422`
- accepted readings are stored in memory
- `GET /readings` returns an empty list when no readings exist
- `GET /readings` returns a previously created reading
- API tests use isolated in-memory storage

## Manual Integration Check

The backend has been started locally using Uvicorn.

Local server:

`http://127.0.0.1:8000`

The health endpoint was checked using `curl`.

The Factory Agent successfully sent real sensor readings using HTTPX.

The backend returned:

`201 Created`

The stored readings were then retrieved through:

`GET /readings`

This confirmed the first complete local Agent-to-Backend data flow.

## Problem Documentation

### Separate In-Memory Lists

Problem:

The storage test remained empty after sending a reading.

Cause:

The endpoint and test initially used different local lists.

Solution:

The shared `sensor_readings` list was moved to module level.

Learning:

Shared application state must be accessible by all components that use it.

### UnboundLocalError with `sensor_readings`

Problem:

Accessing `sensor_readings` caused an `UnboundLocalError`.

Cause:

The module-level list was deleted inside the endpoint with `del`.

Solution:

The existing mutable list is modified directly.

Learning:

A mutable module-level object can be changed with methods such as `append()` without recreating or deleting the variable.

### Shared Test State

Problem:

API tests could influence each other because they used the same in-memory storage.

Solution:

An autouse pytest fixture clears the storage before and after every API test.

Learning:

Tests should start with a defined state and should not depend on execution order.

## Current Learning Focus

- REST APIs
- GET and POST
- HTTP status codes
- request and response bodies
- JSON
- Pydantic request validation
- FastAPI endpoints
- in-memory storage
- pytest TestClient
- test isolation
- fixtures
- black-box API testing
- Create and Read behavior

## Planned Refactoring

The backend is intentionally kept simple until the complete end-to-end data flow is stable.

Possible later separation:

- `main.py` for application setup and routing
- `models.py` for Pydantic models
- `storage.py` for storage responsibilities

The refactoring should happen after the current data flow is completely established and tested.

## Next Steps

- keep the current backend stable while Agent communication is completed
- add additional validation rules when required
- evaluate persistent storage later
- refactor backend responsibilities after the end-to-end flow is stable
- prepare backend for later Docker deployment