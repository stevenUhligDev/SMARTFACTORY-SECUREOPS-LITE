import datetime
import pytest
import httpx

from factory_agent import sensor_reading
from factory_agent.agent import Agent, BACKEND_URL
from factory_agent.machine import Machine

class FakeResponse:
    def __init__(self, data: dict):
        self.data = data
        self.status_code = 201
    
    def json(self):
        return self.data
    
def fake_httpx_post(url, json, timeout):
    return FakeResponse(json)

def fake_httpx_post_error(url, json, timeout):
    raise httpx.ConnectError("Connection Error")

def test_init_agent():
    agent = Agent()
    
    assert len(agent.sensor_readings) == 0
    assert len(agent.machines) == 0

def test_add_machine():
    machine1 = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    machine2 = Machine("Maschine02", "robotic arm", 60.0, "running", 2100)
    agent = Agent()
    
    agent.add_machine(machine1)
    agent.add_machine(machine2)
    
    assert agent.machines[0] == machine1
    assert agent.machines[1] == machine2
    assert len(agent.machines) == 2

def test_create_sensor_reading():
    agent = Agent()
    machine = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    
    data = agent.create_sensor_reading(
        machine
    )
    assert isinstance(data, sensor_reading.SensorReading)
    assert data.machine_id == "Maschine01"
    assert data.machine_type == "Lift"
    assert data.temperature_celsius == pytest.approx(65.3)
    assert data.status == "running"
    assert data.runtime_seconds == 3600
    assert data.error_code is None
    assert data.timestamp == datetime.datetime(2026, 9, 15, 0, 0)
    
def test_collect_sensor_readings():
    machine1 = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    machine2 = Machine("Maschine02", "robotic arm", 60.0, "running", 2100)
    agent = Agent()
    agent.add_machine(machine1)
    agent.add_machine(machine2)
    current_readings = agent.collect_sensor_readings()
    
    assert len(current_readings) == 2
    assert len(agent.machines) == 2
    assert len(agent.sensor_readings) == 2
    assert current_readings[0].machine_id == "Maschine01"
    assert current_readings[1].machine_type == "robotic arm"
    assert agent.sensor_readings[0].machine_id == "Maschine01"
    assert agent.sensor_readings[1].machine_type == "robotic arm"
    assert agent.machines[0].machine_id == "Maschine01"
    assert agent.machines[1].machine_type == "robotic arm"
    
    assert isinstance(current_readings[0], sensor_reading.SensorReading)
    assert isinstance(current_readings[1], sensor_reading.SensorReading)
    
def test_collect_sensor_readings_keeps_history():
    agent = Agent()
    machine1 = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    machine2 = Machine("Maschine02", "robotic arm", 60.0, "running", 2100)
    agent.add_machine(machine1)
    agent.add_machine(machine2)
    
    first_readings = agent.collect_sensor_readings()
    second_readings = agent.collect_sensor_readings()
    
    assert len(first_readings) == 2
    assert len(second_readings) == 2
    assert len(agent.sensor_readings) == 4
    
    assert isinstance(agent.sensor_readings[0], sensor_reading.SensorReading)
    assert isinstance(agent.sensor_readings[1], sensor_reading.SensorReading)
    assert isinstance(agent.sensor_readings[2], sensor_reading.SensorReading)
    assert isinstance(agent.sensor_readings[3], sensor_reading.SensorReading)
    
    assert agent.sensor_readings[0].machine_id == "Maschine01"
    assert agent.sensor_readings[1].machine_id == "Maschine02"
    assert agent.sensor_readings[2].machine_id == "Maschine01"
    assert agent.sensor_readings[3].machine_id == "Maschine02"
    

def test_run_cycle_advances_running_machines():
    agent = Agent()
    machine1 = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    machine2 = Machine("Maschine02", "Lift", 70, "running", 2600)
   
    agent.add_machine(machine1)
    agent.add_machine(machine2)
    
    current_readings = agent.run_cycle()
    
    
    assert current_readings[0].status == "running"
    assert current_readings[0].temperature_celsius == pytest.approx(65.8)
    assert current_readings[0].runtime_seconds == 3660
    
    assert current_readings[1].status == "running"
    assert current_readings[1].temperature_celsius == pytest.approx(70.5)
    assert current_readings[1].runtime_seconds == 2660
    
    assert len(current_readings) == 2
    assert len(agent.sensor_readings) == 2
    
def test_run_cycle_marks_overheated_machine_before_collecting_reading():
    agent = Agent()
    machine1 = Machine("Maschine01", "Lift", 80, "running", 3600)
    
    agent.add_machine(machine1)
    
    current_readings = agent.run_cycle()
    
    assert current_readings[0].temperature_celsius == pytest.approx(80.5)
    assert current_readings[0].status == "error"
    assert current_readings[0].error_code == "ERR_OVERHEAT"
    
    assert machine1.temperature_celsius == pytest.approx(80.5)
    assert machine1.status == "error"
    assert machine1.error_code == "ERR_OVERHEAT"
    
    assert len(current_readings) == 1
    assert len(agent.sensor_readings) == 1
    
    
def test_send_sensor_readings_to_backend_returns_success_result(monkeypatch):
    monkeypatch.setattr(
        "factory_agent.agent.httpx.post",
        fake_httpx_post
    )
    agent = Agent()
    machine = Machine(
        "Machine077",
        "Lift",
        67,
        "running",
        2500
    )
    agent.add_machine(machine)
    current_sensor_readings = agent.run_cycle()
    results = agent.send_sensor_readings_to_backend(
        BACKEND_URL,
        current_sensor_readings,
    )
    
    assert len(results) == 1
    assert results[0]["http_status_code"] == 201
    assert results[0]["error"] is None
    assert results[0]["response_body"]["machine_id"] == "Machine077"
    
def test_send_sensor_readings_to_backend_handles_network_error(monkeypatch):
    monkeypatch.setattr(
        "factory_agent.agent.httpx.post",
        fake_httpx_post_error
    )
    agent = Agent()
    machine = Machine(
        "Machine077",
        "Lift",
        67,
        "running",
        2500
    )
    agent.add_machine(machine)
    current_sensor_readings = agent.run_cycle()
    results = agent.send_sensor_readings_to_backend(
        BACKEND_URL,
        current_sensor_readings,
    )
    assert len(results) == 1
    assert results[0]["http_status_code"] is None
    assert results[0]["response_body"] is None
    assert isinstance(results[0]["error"], httpx.ConnectError)
    assert str(results[0]["error"]) == "Connection Error"
    
def test_send_sensor_readings_continues_after_network_error(monkeypatch):
    monkeypatch.setattr(
       "factory_agent.agent.httpx.post",
        fake_httpx_post_error 
    )
    agent = Agent()
    machine_01 = Machine(
        "Machine077",
        "Lift",
        67,
        "running",
        2500
    )
    machine_02 = Machine(
        "Machine2034",
        "Robotic arm",
        55,
        "running",
        20002
    )
    agent.add_machine(machine_01)
    agent.add_machine(machine_02)
    current_sensor_readings = agent.run_cycle()
    results = agent.send_sensor_readings_to_backend(
        BACKEND_URL,
        current_sensor_readings,
    )
    
    assert len(results) == 2
    
    assert results[0]["http_status_code"] is None
    assert results[1]["http_status_code"] is None
    
    assert results[0]["response_body"] is None
    assert results[1]["response_body"] is None
    
    assert isinstance(results[0]["error"], httpx.ConnectError)
    assert isinstance(results[1]["error"], httpx.ConnectError)
    
    assert str(results[0]["error"]) == "Connection Error"
    assert str(results[1]["error"]) == "Connection Error"
    
    