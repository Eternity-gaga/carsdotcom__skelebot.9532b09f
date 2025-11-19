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
    commands = ['bump']

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the bump command that takes in a single argument called version to define
        whether it should bump the major, minor, or patch version of the project
        """
        parser = subparsers.add_parser('bump', help='Bump project version')
        parser.add_argument(
            'version',
            choices=[MAJOR, MINOR, PATCH],
            help='Version component to bump (major, minor, or patch)'
        )

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executes when the bump command is provided and bumps either the major, minor, or patch
        version of the project depending on which was provided in the command
        """
        current_version = config.get('version', '0.0.0')
        major, minor, patch = map(int, current_version.split('.'))
        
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
        config['version'] = new_version
        
        if host:
            host.echo(f"Version bumped from {current_version} to {new_version}")
        
        return config
