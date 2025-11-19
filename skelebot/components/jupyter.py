"""Jupyter Component"""

from schema import Schema, And, Optional
from ..objects.component import Activation, Component
from ..systems.execution import docker

HELP_TEMPLATE = "Spin up Jupyter in a Docker Container (port={port}, folder={folder})"
COMMAND_TEMPLATE = "jupyter {job} --ip=0.0.0.0 --port=8888 --allow-root --notebook-dir={folder}"

class Jupyter(Component):
    """
    Jupyter Class

    Provides the ability to spin up Jupyter notebooks inside a Docker container with the exact
    configuration as the rest of the project and it's jobs
    """
    activation = Activation.PROJECT
    commands = ['jupyter']
    schema = Schema({Optional('port'): And(int, error=
        "Jupyter 'port' must be an Integer"), Optional('folder'): And(str,
        error="Jupyter 'folder' must be a String"), Optional('mappings'):
        And(list, error="Jupyter 'mappings' must be a List"), Optional(
        'lab'): And(bool, error="Jupyter 'lab' must be a Boolean")},
        ignore_extra_keys=True)
    port = None
    folder = None
    mappings = None
    lab = None

    def __init__(self, port=8888, folder='.', mappings=None, lab=False):
        """Initialize the class with simple default values for port and folder"""
        self.port = port
        self.folder = folder
        self.mappings = mappings if mappings is not None else []
        self.lab = lab

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the jupter command the starts up the notebooks in Docker
        """
        help_text = HELP_TEMPLATE.format(port=self.port, folder=self.folder)
        parser = subparsers.add_parser('jupyter', help=help_text)
        parser.add_argument('--port', type=int, default=self.port,
                          help='Port to run Jupyter on')
        parser.add_argument('--folder', type=str, default=self.folder,
                          help='Folder to mount as notebook directory')
        parser.add_argument('--lab', action='store_true', default=self.lab,
                          help='Use Jupyter Lab instead of Notebook')

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executed when the jupyter command is provided it reads from the config to spin up a volume
        mapped container on the configured port with the configured folder based on the same image
        that the rest of the project utilizes
        """
        job_type = 'lab' if args.lab else 'notebook'
        command = COMMAND_TEMPLATE.format(job=job_type, folder=args.folder)
        
        # Set up port mapping
        ports = {f'{args.port}/tcp': args.port}
        
        # Set up volume mappings
        volumes = {args.folder: {'bind': args.folder, 'mode': 'rw'}}
        for mapping in self.mappings:
            src, dest = mapping.split(':')
            volumes[src] = {'bind': dest, 'mode': 'rw'}
        
        # Run the container
        docker.run(
            config.image,
            command,
            ports=ports,
            volumes=volumes,
            host=host,
            detach=True,
            remove=True
        )
