from abc import ABC, abstractmethod
from functools import wraps
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


class InsufficientBatteryError(Exception):
    def __init__(self, robot_name, required, available):
        self.robot_name = robot_name
        self.required = required
        self.available = available
        message = f"{robot_name} needs {required}% battery for this task but only has {available}%."
        super().__init__(message)


def log_action(func):
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        logging.info("%s is starting %s", self.name, func.__name__)
        result = func(self, *args, **kwargs)
        logging.info("%s finished %s", self.name, func.__name__)
        return result
    return wrapper


class Robot(ABC):
    manufacturer = "RoboTech"
    population = 0

    def __init__(self, name, battery=100):
        self.name = name
        self.battery = battery
        Robot.population += 1

    @property
    def battery(self):
        return self._battery

    @battery.setter
    def battery(self, value):
        # clamp between 0 and 100 so we never go out of range
        self._battery = max(0, min(100, value))

    def __str__(self):
        return f"{self.name} ({self.battery}% battery)"

    def __repr__(self):
        return f"{self.__class__.__name__}(name='{self.name}', battery={self.battery})"

    def use_battery(self, amount):
        if self.battery < amount:
            raise InsufficientBatteryError(self.name, amount, self.battery)
        self.battery -= amount

    @abstractmethod
    def perform_task(self, **kwargs):
        pass

    @classmethod
    def from_config(cls, config):
        return cls(name=config["name"], battery=config.get("battery", 100))


class CleaningRobot(Robot):
    def __init__(self, name, battery=100, dust_capacity=5):
        super().__init__(name, battery)
        self.dust_capacity = dust_capacity

    @log_action
    def perform_task(self, **kwargs):
        self.use_battery(20)
        return f"{self.name} cleaned the area with {self.dust_capacity}L dust capacity."


class DroneRobot(Robot):
    def __init__(self, name, battery=100, max_altitude=100):
        super().__init__(name, battery)
        self.max_altitude = max_altitude

    def perform_task(self, **kwargs):
        altitude = kwargs.get("altitude", self.max_altitude)
        self.use_battery(10)
        return f"{self.name} flew to an altitude of {altitude} meters."


def fleet_report(robots):
    for robot in robots:
        print(str(robot))


def run_task_safely(robot, **kwargs):
    try:
        result = robot.perform_task(**kwargs)
    except InsufficientBatteryError as error:
        logging.error(error)
    else:
        print(result)
    finally:
        print(f"{robot.name} current battery: {robot.battery}%")


# demo of the classic "mutable default / shared class attribute" gotcha

class BadRobot:
    tasks = []

    def __init__(self, name):
        self.name = name


def demonstrate_mutable_class_attribute():
    robot1 = BadRobot("Robot 1")
    robot2 = BadRobot("Robot 2")

    robot1.tasks.append("Cleaning")

    print("Mutable class attribute bug:")
    print("Robot 1 tasks:", robot1.tasks)
    print("Robot 2 tasks:", robot2.tasks)
    print("Both robots share the same list.")


class GoodRobot:
    def __init__(self, name):
        self.name = name
        self.tasks = []


def demonstrate_corrected_class_attribute():
    robot1 = GoodRobot("Robot 1")
    robot2 = GoodRobot("Robot 2")

    robot1.tasks.append("Cleaning")

    print("\nCorrected version:")
    print("Robot 1 tasks:", robot1.tasks)
    print("Robot 2 tasks:", robot2.tasks)
    print("Each robot has its own list.")


if __name__ == "__main__":
    cleaning_robot = CleaningRobot("Roomba", battery=100, dust_capacity=5)
    drone_robot = DroneRobot("Aqua-Drone", battery=15, max_altitude=200)

    print("=== Fleet Report ===")
    fleet_report([cleaning_robot, drone_robot])

    print("\n=== Robot Representations ===")
    print(str(cleaning_robot))
    print(repr(cleaning_robot))
    print(repr(drone_robot))

    print("\n=== Polymorphism ===")
    run_task_safely(cleaning_robot)
    run_task_safely(drone_robot, altitude=150)

    print("\n=== Insufficient Battery Test ===")
    low_battery_drone = DroneRobot("Low-Battery Drone", battery=5)
    run_task_safely(low_battery_drone)

    print("\n=== Alternative Constructor ===")
    config = {"name": "Config Drone", "battery": 80}
    config_drone = DroneRobot.from_config(config)
    print(config_drone)

    print("\n=== Decorator Metadata ===")
    print(CleaningRobot.perform_task.__name__)
    print(CleaningRobot.perform_task.__doc__)

    print("\n=== Mutable Class Attribute Demonstration ===")
    demonstrate_mutable_class_attribute()
    demonstrate_corrected_class_attribute()

    print("\n=== Population ===")
    print("Robot population:", Robot.population)