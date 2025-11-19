"""Environments Component"""

import os
import re

from ..objects.component import Activation, Component

HELP_MESSAGE = "Display the available environments for the project"

class Environments(Component):
    """
    Envs Class

    Provides the ability to inspect the available environments for the project.
    """

    activation = Activation.PROJECT
    commands = ["envs"]

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the envs command to list the available skelebot environments.
        """

        subparsers.add_parser("envs", help=HELP_MESSAGE)
        return subparsers

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executed when the envs command is provided it reads the skelebot files from the local
        project to determine the list of available environments.
        """
        env_files = []
        env_pattern = re.compile(r'^skelebot(?:\.([^.]+))?\.env$')
    
        # Scan current directory for environment files
        for filename in os.listdir('.'):
            match = env_pattern.match(filename)
            if match:
                env_name = match.group(1) or 'default'
                env_files.append(env_name)
    
        # Sort environments alphabetically
        env_files.sort()
    
        # Print the list of available environments
        print("Available environments:")
        for env in env_files:
            print("- {}".format(env))
    
        return env_files
