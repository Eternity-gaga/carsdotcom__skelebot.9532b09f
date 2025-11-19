"""Skelebot - Machine Learning Project Development Tool"""

import sys
from schema import SchemaError
from .common import ERROR, SCHEMA_ERROR
from .systems.parsing import skeleParser
from .systems.generators import yaml
from .systems.execution import executor

def main():
    """
    The main function for Skelebot CLI where the config is loaded,
    arguments are parsed, and commands are executed
    """
    try:
        # Get environment from command line args
        env = get_env()
        
        # Load the YAML configuration file
        config = yaml.loadConfig(env)
        
        # Parse the command line arguments
        args = skeleParser.parseArgs(config)
        
        # Execute the command
        executor.execute(config, args)
        
    except SchemaError as error:
        print(SCHEMA_ERROR.format(error))
        sys.exit(1)
    except Exception as error:
        print(ERROR.format(error))
        sys.exit(1)

def get_env():
    """Parse the env manually in order to read the correct yaml configuration"""

    env = None
    prevArg = None
    baseArgs = {None, "-s", "--skip-build", "-n", "--native", "-v", "--version", "-c", "--contact"}
    for arg in sys.argv:
        if (prevArg == "-e") or (prevArg == "--env"):
            env = arg
            break
        elif (prevArg not in baseArgs) and (prevArg.endswith("skelebot") == False):
            break
        else:
            prevArg = arg

    return env
