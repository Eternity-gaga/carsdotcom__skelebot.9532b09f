"""Repository Component"""

from schema import Schema, And, Optional, SchemaError
from .s3Repo import S3Repo
from .artifactoryRepo import ArtifactoryRepo
from ...objects.component import Activation, Component
from ...objects.skeleYaml import SkeleYaml

ERROR_NOT_COMPATIBLE = "No Compatible Version Found"
ERROR_ALREADY_PUSHED = "This artifact version already exists. Please bump the version or use the force parameter (-f) to overwrite the artifact."

class Artifact(SkeleYaml):
    """
    Artifact Class

    Object contained within a list of the artifactory configuration in order to specify the
    artifact files and artifact names
    """

    VERSIONED_NAME = "{prefix}{filename}_v{version}.{ext}"
    SINGULAR_NAME = "{prefix}{filename}.{ext}"

    schema = Schema({
        'name': And(str, error="Artifact 'name' must be a String"),
        'file': And(str, error="Artifact 'file' must be a String"),
        Optional('singular'): And(bool, error="Artifact 'singular' must be a Boolean"),
    }, ignore_extra_keys=True)

    name = None
    file = None
    singular = None

    def __init__(self, name, file, singular=False):
        """ Initialize the Artifact object with a name to be used in commands a file path """
        self.name = name
        self.file = file
        self.singular = singular

    def getVersionedName(self, version, prefix=None):
        """
        Constuct the full versioned filename for the artifact with the given version number
        or without the number if it is a 'singular' artifact instead of a versioned artifact
        """
        ext = self.file.split(".")[1]
        ver_name = None
        prefix = prefix if prefix is not None else ""
        if (self.singular):
            ver_name = self.SINGULAR_NAME.format(prefix=prefix, filename=self.name, ext=ext)
        else:
            ver_name = self.VERSIONED_NAME.format(prefix=prefix, filename=self.name, version=version, ext=ext)
        return ver_name


class Repository(Component):
    """
    Repository Component Class

    Provides the ability to push and pull artifacts that are defined in the skelebot config
    file to and from Artifactory or S3 based on the project version number
    """
    activation = Activation.CONFIG
    commands = ['push', 'pull']
    schema = Schema({Optional('artifacts'): And(list, error=
        "Repository 'artifacts' must be a List"), Optional('s3'): And(dict,
        error="Repository 's3' must be an Object"), Optional('artifactory'):
        And(dict, error="Repository 'artifactory' must be an Object")},
        ignore_extra_keys=True)
    artifacts = None
    s3 = None
    artifactory = None

    @classmethod
    def load(cls, config):
        """Instantiate the Repository Class Object based on a config dict"""
        cls.schema.validate(config)
        artifacts = [Artifact(**artifact) for artifact in config.get('artifacts', [])]
        s3 = S3Repo(**config.get('s3', {})) if 's3' in config else None
        artifactory = ArtifactoryRepo(**config.get('artifactory', {})) if 'artifactory' in config else None
        return cls(artifacts, s3, artifactory)

    def __init__(self, artifacts=None, s3=None, artifactory=None):
        """Instantiate the Repository Class Object based on the provided parameters"""
        self.artifacts = artifacts if artifacts is not None else []
        self.s3 = s3
        self.artifactory = artifactory

    def requiresUsername(self):
        """Check if either repository requires a username"""
        s3_requires = self.s3.requiresUsername() if self.s3 else False
        art_requires = self.artifactory.requiresUsername() if self.artifactory else False
        return s3_requires or art_requires

    def requiresToken(self):
        """Check if either repository requires a token"""
        s3_requires = self.s3.requiresToken() if self.s3 else False
        art_requires = self.artifactory.requiresToken() if self.artifactory else False
        return s3_requires or art_requires

    def addParsers(self, subparsers):
        """
        SkeleParser Hook

        Adds the parsers for push and pull commands to the SkeleParser to push artifacts
        with the project version and pull artifacts with the provided version number
        """
        pushParser = subparsers.add_parser('push', help='Push artifacts to repository')
        pushParser.add_argument('-f', '--force', action='store_true', help='Force push and overwrite existing artifacts')
        
        pullParser = subparsers.add_parser('pull', help='Pull artifacts from repository')
        pullParser.add_argument('version', help='Version number of artifacts to pull')

    def execute(self, config, args, host=None):
        """Execute push or pull command based on arguments"""
        if args.command == 'push':
            self.push(config, args.force)
        elif args.command == 'pull':
            self.pull(args.version)

    def push(self, config, force=False):
        """Push artifacts to the configured repository"""
        version = config.version
        if self.s3:
            self.s3.push(self.artifacts, version, force)
        if self.artifactory:
            self.artifactory.push(self.artifacts, version, force)

    def pull(self, version):
        """Pull artifacts from the configured repository"""
        if self.s3:
            self.s3.pull(self.artifacts, version)
        if self.artifactory:
            self.artifactory.pull(self.artifacts, version)
