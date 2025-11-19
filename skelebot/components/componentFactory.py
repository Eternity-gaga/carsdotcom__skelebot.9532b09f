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

class ComponentFactory:
    """
    Component Factory Class

    Maintains and builds all of the components in Skelebot including plugin components installed
    in the Skelebot Home folder
    """
    COMPONENTS = None

    def __init__(self):
        """Initializes the default list of components in Skelebot"""
        self.COMPONENTS = [
            Plugin(),
            Package(),
            Jupyter(),
            Kerberos(),
            Bump(),
            Prime(),
            Dexec(),
            Registry(),
            Repository(),
            Environments()
        ]
        
        # Load plugin components
        if os.path.exists(PLUGINS_HOME):
            for plugin in os.listdir(PLUGINS_HOME):
                if plugin.endswith(".py"):
                    try:
                        plugin_path = os.path.join(PLUGINS_HOME, plugin)
                        spec = importlib.util.spec_from_file_location(plugin[:-3], plugin_path)
                        plugin_module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(plugin_module)
                        
                        if hasattr(plugin_module, "Component"):
                            self.COMPONENTS.append(plugin_module.Component())
                    except Exception:
                        print(PLUGIN_WARNING.format(plugin))
                        if not os.path.exists(PLUGINS_QUARANTINE):
                            os.makedirs(PLUGINS_QUARANTINE)
                        shutil.move(os.path.join(PLUGINS_HOME, plugin), PLUGINS_QUARANTINE)

    def buildComponents(self, activations=None, ignores=None):
        """Constructs a list of components based on which are active and which should be ignored"""
        if activations is None:
            activations = []
        if ignores is None:
            ignores = []
            
        components = []
        for component in self.COMPONENTS:
            if component.name not in ignores:
                if component.name in activations or component.activation == Activation.ALWAYS:
                    components.append(component)
        return components

    def buildComponent(self, name, data=None):
        """Builds a single component object based on it's name with the data provided"""
        for component in self.COMPONENTS:
            if component.name == name:
                if data is not None:
                    component.__dict__.update(data)
                return component
        return None
