"""YAML Generator"""

import os
import copy
import yaml
from ...objects.config import Config

FILE_PATH = "{path}/skelebot.yaml"
VERSION_PATH = "{path}/VERSION"
ENV_FILE_PATH = "{path}/skelebot-{env}.yaml"

def loadConfig(env=None):
    """
    Attempt to load the skelebot.yaml file into a Config object along with all of the activated
    componenets
    """

    config = Config.load(readYaml(env))
    config.env = env
    config.version = loadVersion()
    return config

def saveConfig(config):
    """Generate the skelebot.yaml and VERSION files with the values from the Config object"""

    saveVersion(config.version)
    config.version = None
    yml = yaml.dump(config.toDict(), default_flow_style=False)

    with open(FILE_PATH.format(path=os.getcwd()), "w", encoding="utf-8") as file:
        file.write(yml)

def loadVersion():
    """Load the version number from the VERSION file"""

    version = None
    versionFile = VERSION_PATH.format(path=os.getcwd())
    if os.path.isfile(versionFile):
        with open(versionFile, "r", encoding="utf-8") as file:
            version = file.read().replace("\n", "")
    return version

def saveVersion(version):
    """Overwrite the version number in the VERSION file with a new version"""

    with open(VERSION_PATH.format(path=os.getcwd()), "w", encoding="utf-8") as file:
        file.write(version)

def readYaml(env=None):
    """Load the skelebot.yaml, with environment overrride if present, into the Config object"""
    """TODO: Implement this function"""
    base_path = FILE_PATH.format(path=os.getcwd())
    with open(base_path, "r", encoding="utf-8") as file:
        base_config = yaml.safe_load(file)
    
    if env is not None:
        env_path = ENV_FILE_PATH.format(path=os.getcwd(), env=env)
        if os.path.isfile(env_path):
            with open(env_path, "r", encoding="utf-8") as file:
                env_config = yaml.safe_load(file)
            base_config = override(base_config, env_config)
    
    return base_config

def override(orig, over):
    """Override one dictionary with data from another dictionary"""

    merged = copy.deepcopy(orig)
    for k, v2 in over.items():
        merged[k] = copy.deepcopy(v2)
    return merged
