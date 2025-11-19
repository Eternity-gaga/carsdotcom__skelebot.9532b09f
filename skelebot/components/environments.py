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
    commands = ['envs']

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the envs command to list the available skelebot environments.
        """
        envsParser = subparsers.add_parser(
            'envs',
            help=HELP_MESSAGE
        )
        envsParser.set_defaults(func=self.execute)

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executed when the envs command is provided it reads the skelebot files from the local
        project to determine the list of available environments.
        """
        env_files = []
        for filename in os.listdir('.'):
            if re.match(r'skelebot-.*\.yaml', filename):
                env_name = filename.replace('skelebot-', '').replace('.yaml', '')
                env_files.append(env_name)
        
        if len(env_files) > 0:
            print("Available Environments:")
            for env in sorted(env_files):
                print(" - {}".format(env))
        else:
            print("No environment files found (skelebot-*.yaml)")
