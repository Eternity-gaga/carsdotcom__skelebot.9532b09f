"""Docker Exec Component"""

from ..objects.component import Activation, Component
from ..systems.execution import docker

class Dexec(Component):
    """
    Docker Exec Class

    Provides a command to access the project container via bash prompt with the option volume map
    the contents of the project into the container so that they can be modified as root
    """
    activation = Activation.PROJECT
    commands = ['exec']

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the exec command that allows for bash access to the project container
        along with full project volume mapping support via an optional parameter flag
        """
        parser = subparsers.add_parser(
            'exec',
            help='exec into the project container with bash prompt'
        )
        parser.add_argument(
            '--map-volumes',
            action='store_true',
            help='map project volumes into the container'
        )
        parser.set_defaults(func=self.execute)

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executes when the exec command is provided and runs the container with the /bin/bash
        command in order to provide access to the user
        """
        volumes = None
        if args.map_volumes:
            volumes = {
                config.project_root: {
                    'bind': config.project_root,
                    'mode': 'rw'
                }
            }
        
        docker.exec(
            config.container_name,
            '/bin/bash',
            volumes=volumes,
            interactive=True,
            tty=True
        )
