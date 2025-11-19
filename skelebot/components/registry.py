"""Registry Component"""

from schema import Schema, And, Optional
from ..objects.skeleYaml import SkeleYaml
from ..objects.component import Activation, Component
from ..systems.execution import docker

class Aws(SkeleYaml):
    """
    AWS Specific Registry Details

    Provides the fields necessary for authenticating with an AWS ECR: region and profile.
    """

    schema = Schema({
        'region': And(str, error='Registry AWS \'region\' must be a String'),
        Optional('profile'): And(str, error='Registry AWS \'profile\' must be a String')
    }, ignore_extra_keys=True)

    region = None
    profile = None

    def __init__(self, region=None, profile=None):
        """Instantiate the Registry Class Object based on the provided parameters"""
        self.region = region
        self.profile = profile

class Registry(Component):
    """
    Registry Class

    Provides the ability to define the registry that will be used when publishing the Docker image
    for the project, and provides the capability to publish by logging into the registry through
    the CLI.
    """

    activation = Activation.PROJECT
    commands = ["publish"]

    schema = Schema({
        Optional('host'): And(str, error='Registry \'host\' must be a String'),
        Optional('port'): And(int, error='Registry \'port\' must be an Integer'),
        Optional('user'): And(str, error='Registry \'user\' must be a String'),
        Optional('aws'): And(dict, error='Registry \'aws\' must be a Dictionary')
    }, ignore_extra_keys=True)

    host = None
    port = None
    user = None
    aws = None

    @classmethod
    def load(cls, config):
        """Instantiate the AWS Class Object if it is present"""

        cls.validate(config)
        aws = Aws.load(config["aws"]) if ("aws" in config) else None

        return cls(config.get("host"), config.get("port"), config.get("user"), aws)

    def __init__(self, host=None, port=None, user=None, aws=None):
        """Instantiate the Registry Class Object based on the provided parameters"""
        self.host = host
        self.port = port
        self.user = user
        self.aws = aws

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds a parser for the publish command to allow the user to login and push the project's
        Docker image to the defined registry, or Docker Hub, if one is not defined.
        """

        helpMessage = "Publish your versioned Docker Image to the registry"
        registryParser = subparsers.add_parser("publish", help=helpMessage)
        registryParser.add_argument("-t", "--tags", nargs='*', help="Additional image tags")
        registryParser.add_argument("-v", "--omit-version", action="store_true", help="Do not publish the version as a tag")
        registryParser.add_argument("-l", "--omit-latest", action="store_true", help="Do not publish the 'latest' tag")

        return subparsers

    def execute(self, config, args, host=None):
        """
        Execution Hook

        Executes when the publish command is provided and prompts for username and password before
        building the project's Docker Image and pushing it to the defined registry.
        """
        # Get project name and version from config
        project = config["project"]["name"]
        version = config["project"]["version"]
    
        # Determine registry host
        registry_host = self.host or "docker.io"
        if self.port:
            registry_host = f"{registry_host}:{self.port}"
    
        # Prepare image name with registry and user prefix
        image_user = self.user or ""
        if image_user:
            image_user += "/"
        image_name = f"{registry_host}/{image_user}{project}"
    
        # Prepare tags
        tags = []
        if not args.omit_version:
            tags.append(version)
        if not args.omit_latest:
            tags.append("latest")
        if args.tags:
            tags.extend(args.tags)
    
        # Handle AWS ECR authentication if configured
        if self.aws:
            # Authenticate with AWS ECR
            aws_cmd = f"ecr get-login-password --region {self.aws.region}"
            if self.aws.profile:
                aws_cmd += f" --profile {self.aws.profile}"
        
            password = docker.execute(aws_cmd, capture=True)
            docker.execute(f"login --username AWS --password-stdin {registry_host}", input=password)
        elif self.user:
            # For standard registry, prompt for password if user is specified
            import getpass
            password = getpass.getpass(f"Password for {self.user}: ")
            docker.execute(f"login --username {self.user} --password-stdin {registry_host}", input=password)
    
        # Build and push each tag
        for tag in tags:
            full_tag = f"{image_name}:{tag}"
            docker.execute(f"build -t {full_tag} .")
            docker.execute(f"push {full_tag}")
    
        # Logout from registry if we logged in
        if self.user or self.aws:
            docker.execute(f"logout {registry_host}")
