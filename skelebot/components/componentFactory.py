"""Component Factory"""

import os
import sys
import shutil
import importlib
from colorama import Fore, Style
from ..objects.component import Activation
from ..common import PLUGINS_HOME, PLUGINS_QUARANTINE
from .plugin import Plugin
from .package import Package
from .jupyter import Jupyter
from .kerberos import Kerberos
from .bump import Bump
from .prime import Prime
from .dexec import Dexec
from .registry import Registry
from .repository.repository import Repository
from .environments import Environments

WARNING_HEADER = Fore.YELLOW + "WARNING" + Style.RESET_ALL
PLUGIN_WARNING = WARNING_HEADER + " | The {} plugin contains errors - Adding plugin to Quarantine"

class ComponentFactory():
    """
    Component Factory Class

    Maintains and builds all of the components in Skelebot including plugin components installed
    in the Skelebot Home folder
    """

    COMPONENTS = None

    def __init__(self):
        """Initializes the default list of components in Skelebot"""
        """TODO: Implement this function"""
        self.COMPONENTS = {
            "Plugin": Plugin,
            "Package": Package,
            "Jupyter": Jupyter,
            "Kerberos": Kerberos,
            "Bump": Bump,
            "Prime": Prime,
            "Dexec": Dexec,
            "Registry": Registry,
            "Repository": Repository,
            "Environments": Environments
        }

    def buildComponents(self, activations=None, ignores=None):
        """Constructs a list of components based on which are active and which should be ignored"""

        activations = activations if activations is not None else [Activation.ALWAYS]
        ignores = ignores if ignores is not None else []
        components = []
        for component in list(self.COMPONENTS.values()):
            if (component.activation in activations) and (component.__name__ not in ignores):
                components.append(component())

        return components

    def buildComponent(self, name, data=None):
        """Builds a single component object based on it's name with the data provided"""

        return self.COMPONENTS[name].load(data) if (name in self.COMPONENTS) else None
