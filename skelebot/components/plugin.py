"""Plugin Component"""

import os
import zipfile
from ..objects.component import Activation, Component
from ..common import SKELEBOT_HOME, PLUGINS_HOME

class Plugin(Component):
    """
    Plugin Class

    Provides the ability to install plugins into Skelebot at any time
    """
    activation = Activation.ALWAYS
    commands = ['plugin']

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Add parser for the plugin command that installs a plugin from a zip file on the hard drive
        """
        plugin_parser = subparsers.add_parser(
            "plugin",
            help="Install a plugin from a zip file"
        )
        plugin_parser.add_argument(
            "zip_path",
            help="Path to the zip file containing the plugin"
        )

    def execute(self, config, args, host=None):
        """
        Execution Hook

        When the plugin command is provided the plugin from the zip file specified in the plugin
        argument is installed in the Skelebot Plugins folder inside Skelebot Home
        """
        if not os.path.exists(PLUGINS_HOME):
            os.makedirs(PLUGINS_HOME)
        
        if not os.path.exists(args.zip_path):
            raise FileNotFoundError(f"Plugin zip file not found at {args.zip_path}")
        
        try:
            with zipfile.ZipFile(args.zip_path, 'r') as zip_ref:
                zip_ref.extractall(PLUGINS_HOME)
            print(f"Plugin installed successfully to {PLUGINS_HOME}")
        except zipfile.BadZipFile:
            raise ValueError(f"Invalid zip file: {args.zip_path}")
        except Exception as e:
            raise Exception(f"Failed to install plugin: {str(e)}")
