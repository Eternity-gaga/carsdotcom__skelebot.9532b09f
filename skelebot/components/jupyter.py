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
    commands = ["jupyter"]

    schema = Schema({
        Optional('port'): And(int, error='Jupyter \'port\' must be an Integer'),
        Optional('folder'): And(str, error='Jupyter \'folder\' must be a String'),
        Optional('mappings'): And(list, error='Jupyter \'mappings\' must be a List'),
        Optional('lab'): And(bool, error='Jupyter \'lab\' must be a Boolean'),
    }, ignore_extra_keys=True)

    port = None
    folder = None
    mappings = None
    lab = None

    def __init__(self, port=8888, folder=".", mappings=None, lab=False):
        """Initialize the class with simple default values for port and folder"""
        self.port = port
        self.folder = folder
        self.mappings = ["."] if mappings is None else mappings
        self.lab = lab

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the jupter command the starts up the notebooks in Docker
        """

        helpMessage = HELP_TEMPLATE.format(port=self.port, folder=self.folder)
        subparsers.add_parser("jupyter", help=helpMessage)
        return subparsers

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executed when the jupyter command is provided it reads from the config to spin up a volume
        mapped container on the configured port with the configured folder based on the same image
        that the rest of the project utilizes
        """
        job = "lab" if self.lab else "notebook"
        command = COMMAND_TEMPLATE.format(job=job, folder=self.folder)
    
        volumes = []
        for mapping in self.mappings:
            volumes.append(f"{mapping}:{mapping}")
    
        docker.run(
            image=config.image,
            command=command,
            ports={f"{self.port}/tcp": self.port},
            volumes=volumes,
            host=host
        )
