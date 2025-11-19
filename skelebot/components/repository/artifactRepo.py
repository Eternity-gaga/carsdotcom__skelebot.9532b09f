from ...objects.skeleYaml import SkeleYaml

class ArtifactRepo(SkeleYaml):
    """
    Artifact Repo Interface

    Defines the essential functions for an Artifact Repo to implement
    """

    ERROR_NOT_COMPATIBLE = "No Compatible Version Found"
    ERROR_ALREADY_PUSHED = "This artifact version already exists. Please bump the version or use the force parameter (-f) to overwrite the artifact."

    def push(self, artifact, version, force=False, user=None, token=None,
        prefix=None):
        """ Function to be defined for pushing an artifact to an artifact repository """
        """TODO: Implement this function"""
        # Check if version exists (this would be repository-specific in actual implementation)
        version_exists = self._check_version_exists(artifact, version, prefix)
    
        if version_exists and not force:
            raise ValueError(self.ERROR_ALREADY_PUSHED)
    
        # Authenticate if credentials provided
        if user and token:
            self._authenticate(user, token)
    
        # Push artifact to repository (to be implemented by concrete subclass)
        self._push_artifact(artifact, version, prefix)
    
        # Return success message or some identifier
        return f"Successfully pushed {artifact} version {version}"

    def pull(self, artifact, version, currentVersion=None, override=False, user=None, token=None):
        """ Function to be defined for pulling an artifact from an artifact repository """
        pass
