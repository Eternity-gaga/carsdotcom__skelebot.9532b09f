"""Package Component"""

from subprocess import call
from schema import Schema, And, Optional
from ..objects.component import Activation, Component

HELP_TEMPLATE = "Package the codebase into a single zip file ({path})"
COMMAND_TEMPLATE = "zip -r {path} .{ignores}"

class Package(Component):
    """
    Package Class

    Provides the ability to package the codebase into a zip file artifact for easy distribution
    """

    activation = Activation.PROJECT
    commands = ["package"]

    schema = Schema({
        'path': And(str, error='Package \'path\' must be a String'),
        Optional('ignores'): And(list, error='Package \'ignores\' must be a List')
    }, ignore_extra_keys=True)

    path = None
    ignores = None

    def __init__(self, path=None, ignores=None):
        """Initialize the class with simple default values for path and ignores"""

        self.path = path
        self.ignores = ignores

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the package command that zips up the codebase
        """
        package_parser = subparsers.add_parser(
            'package',
            help=HELP_TEMPLATE.format(path=self.path if self.path else 'path/to/package.zip')
        )
        package_parser.add_argument(
            'path',
            help='Path where the package zip file should be created'
        )
        package_parser.add_argument(
            '--ignores',
            nargs='+',
            help='List of files/directories to ignore when packaging'
        )
        package_parser.set_defaults(execute=self.execute)

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executed when the package command is provided it zips the codebase into a single file
        while ingoring a list of folders and files in the process
        """

        ignores = f" -x {' '.join(self.ignores)}" if (self.ignores is not None) else ""
        command = COMMAND_TEMPLATE.format(path=self.path, ignores=ignores)
        return call(command, shell=True)
