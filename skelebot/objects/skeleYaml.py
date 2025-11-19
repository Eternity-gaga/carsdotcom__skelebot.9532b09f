"""SkeleYaml Base Object"""

import copy

class SkeleYaml:
    """
    SkeleYaml Class

    This class acts as a base for any object that needs to be converted to a Dict for YAML file
    generation purposes
    """
    schema = None

    @classmethod
    def loadList(cls, config):
        """Iterates over a list of Dicts that represent SkeleYamls and loads them into a list"""
        if not isinstance(config, list):
            raise ValueError("Expected a list of configurations")
        return [cls.load(item) for item in config]

    @classmethod
    def load(cls, config):
        """Defines the default manner of loading a Component object from a config dict"""
        if cls.schema is not None:
            cls.validate(config)
        obj = cls()
        for key, value in config.items():
            setattr(obj, key, value)
        return obj

    @classmethod
    def validate(cls, config):
        """Executes the schema validation based on the defined Schema for the implemented class"""
        if cls.schema is None:
            return
        if not isinstance(config, dict):
            raise ValueError("Configuration must be a dictionary")
        for key in cls.schema:
            if key not in config:
                raise ValueError(f"Missing required field: {key}")

    def toDict(self):
        """Convert the object attributes into a Dict structure that is ready for YAML generation"""
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}
