"""Bump Component"""

from ..objects.component import Activation, Component
from ..systems.generators import yaml

MAJOR = "major"
MINOR = "minor"
PATCH = "patch"

class Bump(Component):
    """
    Bump Class

    Provides the ability to bump the major, minor, or patch version of a project based on Semantic
    Versioning standards with the 'bump' command
    """
    activation = Activation.PROJECT
    commands = ["bump"]

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the bump command that takes in a single argument called version to define
        whether it should bump the major, minor, or patch version of the project
        """

        helpMessage = "Bump the skelebot.yaml project version"
        argHelp = "Select the version number that should be bumped"

        parser = subparsers.add_parser("bump", help=helpMessage)
        parser.add_argument("version", help=argHelp, choices=[MAJOR, MINOR, PATCH])

        return subparsers

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executes when the bump command is provided and bumps either the major, minor, or patch
        version of the project depending on which was provided in the command
        """
        if not hasattr(config, 'version'):
            raise ValueError("Project version not found in config")
    
        try:
            major, minor, patch = map(int, config.version.split('.'))
        except ValueError:
            raise ValueError("Invalid version format. Expected semantic version (e.g. 1.0.0)")
    
        if args.version == MAJOR:
            major += 1
            minor = 0
            patch = 0
        elif args.version == MINOR:
            minor += 1
            patch = 0
        elif args.version == PATCH:
            patch += 1
    
        new_version = f"{major}.{minor}.{patch}"
        config.version = new_version
    
        # Save the updated config
        yaml.saveConfig(config)
    
        print(f"Version bumped to {new_version}")
        return config
