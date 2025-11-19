"""Prime Component"""

from ..objects.component import Activation, Component
from ..systems.execution import docker

class Prime(Component):
    """
    Prime Class

    This component provides the ability to prime a skelebot build by constructing the Dockerfile,
    the .dockerignore file, and building the docker image for the project
    """

    activation = Activation.PROJECT
    commands = ["prime"]

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the prime command that primes the docker image for deployment or
        subsequent job execution
        """
        primeParser = subparsers.add_parser(
            "prime",
            help="prime the docker image by building it and optionally saving it to a file"
        )
        primeParser.add_argument(
            "--output",
            "-o",
            help="path to save the built docker image",
            required=False
        )

    def execute(self, config, args, host=None):
        """
        Execution Hook

        When the prime command is provided the Dockerfile, dockerignore file, and docker image are
        built so as to be ready for deployment
        """

        status = docker.build(config, host=host, verbose=args.verbose_global)
        if (status == 0) & (args.output is not None):
            status = docker.save(config, args.output, host=host, verbose=args.verbose_global)

        if (status > 0):
            raise Exception("Priming Failed")
