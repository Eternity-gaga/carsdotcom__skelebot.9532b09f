import shutil
import os
import json
from getpass import getpass
import artifactory
import boto3
from schema import Schema, And, Optional, Or
from .artifactRepo import ArtifactRepo
from ...objects.skeleYaml import SkeleYaml
from ...objects.semver import Semver

ARTIFACT_PATH = "{url}/{repo}/{path}/{file}"
AUTH_TYPES = {"user_pass", "token", "apikey"}

class Auth(SkeleYaml):
    """
    Artifactory Specific Authentication Details

    Provides the fields necessary for authenticating with Artifactory.
    """

    schema = Schema({
        Optional('authType'): And(str, Or(*AUTH_TYPES), error="Artifactory Auth 'authType' must be one of: " + ', '.join(AUTH_TYPES)),
        Optional('aws'): And(bool, error="Artifactory Auth 'aws' must be a Boolean"),
        Optional('awsSecret'): And(str, error="Artifactory Auth 'awsSecret' must be a String"),
        Optional('awsProfile'): And(str, error="Artifactory Auth 'awsProfile' must be a String"),
        Optional('awsRegion'): And(str, error="Artifactory Auth 'awsRegion' must be a String"),
    }, ignore_extra_keys=True)

    authType = None
    aws = None
    awsSecret = None
    awsProfile = None
    awsRegion = None

    def __init__(self, authType="user_pass", aws=False, awsSecret="Artifactory", awsProfile=None,
                 awsRegion="us-east-1"):
        """Instantiate the Auth Class Object based on the provided parameters"""
        self.authType = authType
        self.aws = aws
        self.awsSecret = awsSecret
        self.awsProfile = awsProfile
        self.awsRegion = awsRegion

    def loadAwsCredentials(self):
        """Load authentication credentials from AWS Secrets Manager."""
        session = boto3.Session(profile_name=self.awsProfile)
        client = session.client(service_name="secretsmanager", region_name=self.awsRegion)
        return json.loads(client.get_secret_value(SecretId=self.awsSecret)["SecretString"])

    def getUsername(self):
        """ Prompt for an Artifactory username """
        return input("Please provide a valid Artifactory user: ")

    def getToken(self):
        """ Prompt for an Artifactory password/token/apikey """
        cred = "password" if self.authType == "user_pass" else self.authType
        return getpass(f"Please provide a valid Artifactory {cred}: ")

    def getCredentials(self, user=None, token=None):
        """Get authentication credentials either from user input or AWS."""
        if self.aws:
            aws_creds = self.loadAwsCredentials()
            user = aws_creds.get('user', None)
            token = aws_creds.get('token', None)
        else:
            # Obtain any missing credentials
            if (user is None) and (self.authType == "user_pass"):
                user = self.getUsername()
            if (token is None):
                token = self.getToken()

        creds = {}
        if self.authType == "user_pass":
            creds = {"auth": (user, token)}
        elif self.authType == "token":
            creds = {"token": token}
        elif self.authType == "apikey":
            creds = {"apikey": token}

        return creds


class ArtifactoryRepo(ArtifactRepo):
    """
    Artifactory Repository Class

    Contains details and functions for pushing and pulling artifacts from Artifactory
    """
    schema = Schema({'url': And(str, error=
        "Artifactory 'url' must be a String"), 'repo': And(str, error=
        "Artifactory 'repo' must be a String"), 'path': And(str, error=
        "Artifactory 'path' must be a String"), Optional('auth'): And(dict,
        error="Artifactory 'auth' must be an Object")}, ignore_extra_keys=True)
    url = None
    repo = None
    path = None
    auth = None

    @classmethod
    def load(cls, config):
        """Instantiate the Artifactory Auth Class Object if it is present"""
        auth = Auth(**config['auth']) if 'auth' in config else None
        return cls(config['url'], config['repo'], config['path'], auth)

    def __init__(self, url, repo, path, auth=None):
        """ Initialize the values for an Artifactory connection and set the global config """
        self.url = url
        self.repo = repo
        self.path = path
        self.auth = auth

    def requiresUsername(self):
        """Check if authentication requires username from user input."""
        return (self.auth is not None and 
                not self.auth.aws and 
                self.auth.authType == "user_pass")

    def requiresToken(self):
        """Check if authentication requires password/token/apikey from user input."""
        return (self.auth is not None and not self.auth.aws)

    def getLatestCompatibleVersion(self, artifact, currentVersion, creds):
        """ Search for the latest compatible version for the provided version number """
        current_semver = Semver(currentVersion)
        artifact_path = f"{self.url}/{self.repo}/{self.path}/{artifact}"
        
        # Get all versions from artifactory
        versions = []
        try:
            repo = artifactory.ArtifactoryPath(artifact_path, **creds)
            for item in repo:
                if item.is_dir():
                    try:
                        versions.append(Semver(item.name))
                    except ValueError:
                        continue
        except Exception as e:
            raise Exception(f"Failed to fetch versions from Artifactory: {str(e)}")

        # Find latest compatible version
        latest = None
        for version in versions:
            if version.isCompatible(current_semver):
                if latest is None or version > latest:
                    latest = version

        return str(latest) if latest else None

    def push(self, artifact, version, force=False, user=None, token=None, prefix=None):
        """ Push the artifact with the given version number to Artifactory """
        if self.auth:
            creds = self.auth.getCredentials(user, token)
        else:
            creds = {}

        file_path = os.path.abspath(artifact)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Artifact file not found: {file_path}")

        artifact_name = os.path.basename(file_path)
        if prefix:
            artifact_name = f"{prefix}_{artifact_name}"

        target_path = ARTIFACT_PATH.format(
            url=self.url,
            repo=self.repo,
            path=self.path,
            file=f"{version}/{artifact_name}"
        )

        try:
            artifactory_path = artifactory.ArtifactoryPath(target_path, **creds)
            if artifactory_path.exists() and not force:
                raise Exception(f"Artifact already exists at {target_path}. Use force=True to overwrite.")
            
            artifactory_path.deploy_file(file_path)
        except Exception as e:
            raise Exception(f"Failed to push artifact to Artifactory: {str(e)}")

    def pull(self, artifact, version, currentVersion=None, override=False, user=None, token=None):
        """ Pull the artifact with the given version number (or LATEST) from Artifactory """
        if self.auth:
            creds = self.auth.getCredentials(user, token)
        else:
            creds = {}

        if version.upper() == "LATEST" and currentVersion:
            version = self.getLatestCompatibleVersion(artifact, currentVersion, creds)
            if not version:
                raise Exception("No compatible version found")

        artifact_path = ARTIFACT_PATH.format(
            url=self.url,
            repo=self.repo,
            path=self.path,
            file=f"{version}/{artifact}"
        )

        local_path = os.path.abspath(artifact)
        if os.path.exists(local_path) and not override:
            raise Exception(f"File already exists at {local_path}. Use override=True to overwrite.")

        try:
            artifactory_path = artifactory.ArtifactoryPath(artifact_path, **creds)
            if not artifactory_path.exists():
                raise FileNotFoundError(f"Artifact not found at {artifact_path}")
            
            with artifactory_path.open() as fd:
                with open(local_path, "wb") as out:
                    shutil.copyfileobj(fd, out)
        except Exception as e:
            raise Exception(f"Failed to pull artifact from Artifactory: {str(e)}")
