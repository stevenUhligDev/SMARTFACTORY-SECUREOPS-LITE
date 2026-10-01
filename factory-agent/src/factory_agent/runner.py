from factory_agent.agent import Agent, BACKEND_URL
from factory_agent.machine import Machine




def main():
    machine_01 = Machine("Maschine01", "Lift", 65.3, "running", 3600)
    agent = Agent()

    agent.add_machine(machine_01)
    current_sensor_readings = agent.run_cycle()
    results = agent.send_sensor_readings_to_backend(BACKEND_URL, current_sensor_readings)
    
if __name__ == "__main__":
    main() 