from ...objects.skeleYaml import SkeleYaml

class ArtifactRepo(SkeleYaml):
    """
    Artifact Repo Interface

    Defines the essential functions for an Artifact Repo to implement
    """

    ERROR_NOT_COMPATIBLE = "No Compatible Version Found"
    ERROR_ALREADY_PUSHED = "This artifact version already exists. Please bump the version or use the force parameter (-f) to overwrite the artifact."

    def push(self, artifact, version, force=False, user=None, token=None, prefix=None):
        """ Function to be defined for pushing an artifact to an artifact repository """
        pass

    def pull(self, artifact, version, currentVersion=None, override=False, user
        =None, token=None):
        """ Function to be defined for pulling an artifact from an artifact repository """
        """TODO: Implement this function"""
        if currentVersion is not None and version == currentVersion and not override:
            return  # Skip download if versions match and override is False
    
        # Check if version is compatible (placeholder logic)
        if not self._is_version_compatible(artifact, version):
            raise ValueError(self.ERROR_NOT_COMPATIBLE)
    
        # Authenticate if credentials are provided
        if user and token:
            self._authenticate(user, token)
    
        # Placeholder for actual download logic
        self._download_artifact(artifact, version)
