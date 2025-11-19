import boto3
from schema import Schema, And, Optional
from .artifactRepo import ArtifactRepo
from ...objects.semver import Semver

class S3Repo(ArtifactRepo):
    """
    S3 File System Class

    S3 connection details for saving artifacts in AWS S3 buckets
    """

    schema = Schema({
        'bucket': And(str, error="S3 'bucket' must be a String"),
        'region': And(str, error="S3 'region' must be a String"),
        Optional('profile'): And(str, error="S3 'profile' must be a String"),
    }, ignore_extra_keys=True)

    bucket = None
    region = None
    profile = None

    def __init__(self, bucket, region, profile=None):
        """ Initialize the needed values for any S3 connection """
        self.bucket = bucket
        self.region = region
        self.profile = profile

    def connect(self):
        """ Establish connection to S3 with region and profile and return the client"""
        session = boto3.Session(profile_name=self.profile, region_name=self.region)
        client = session.client('s3')
        return client

    def push(self, artifact, version, force=False, user=None, token=None,
        prefix=None):
        """ Push an artifact to S3 with the given version number """
        client = self.connect()
    
        # Get versioned artifact name
        artifact_name = artifact.getVersionedName(version)
    
        # Split bucket and path components
        bucket_parts = self.bucket.split("/")
        bucket = bucket_parts[0]
    
        # Construct the full S3 key path
        key_parts = bucket_parts[1:]  # Any path parts after bucket name
        if prefix:
            key_parts.append(prefix)
        key_parts.append(artifact_name)
        key = "/".join(key_parts)
    
        # Check if file exists if force=False
        if not force:
            try:
                client.head_object(Bucket=bucket, Key=key)
                raise RuntimeError(f"Artifact {artifact_name} already exists in S3. Use force=True to overwrite.")
            except client.exceptions.ClientError as e:
                if e.response['Error']['Code'] != '404':
                    raise
    
        # Upload the file
        client.upload_file(artifact.file, bucket, key)

    def pull(self, artifact, version, currentVersion=None, override=False, user=None, token=None, in_memory=False):
        """ Pull an artifact from S3 with the given version or the LATEST compatible version """

        # Identify the latest compatible version
        client = self.connect()
        if (version == "LATEST") and (artifact.singular == False):
            version = None
            currentSemver = Semver(currentVersion)
            ext = artifact.file.split(".")[1]
            prefix = "{name}_v{major}".format(name=artifact.name, major=currentSemver.major)

            bucket_parts = self.bucket.split("/")
            bucket = bucket_parts[0]
            bucket_parts.append(prefix)
            path = "/".join(bucket_parts[1:])
            response = client.list_objects_v2(Bucket=bucket, Prefix=path)

            # Iterate through all the artifacts int he bucket
            for content in response["Contents"]:
                artifactName = str(content["Key"]).split("/")[-1]
                artifactSemver = Semver(artifactName.split("_v")[-1].split(ext)[0])

                # Find the most recent backward compatible version AKA Latest Compatible Version (LCV)
                if (currentSemver.isBackwardCompatible(artifactSemver)) and ((version is None) or (version < artifactSemver)):
                    version = artifactSemver

            # Raise an error if no LCV is found
            if (version is None):
                raise RuntimeError(self.ERROR_NOT_COMPATIBLE)

        # Download the artifact based on the version provided or LCV
        artifactName = artifact.getVersionedName(version)
        dest = artifact.file if (override) else artifactName

        bucket_parts = self.bucket.split("/")
        bucket = bucket_parts[0]
        bucket_parts.append(artifactName)
        path = "/".join(bucket_parts[1:])

        obj = None
        if (in_memory == True):
            obj = client.get_object(Bucket=bucket, Key=path)
            obj = obj['Body'].read()
        else:
            client.download_file(bucket, path, dest)

        return obj
