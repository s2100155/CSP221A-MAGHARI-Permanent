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


if __name__ == "__main__":
    cleaning_robot = CleaningRobot("Roomba", battery=100, dust_capacity=5)
    print(cleaning_robot.perform_task())