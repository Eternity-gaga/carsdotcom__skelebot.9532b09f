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

    def push(self, artifact, version, force=False, user=None, token=None, prefix=None):
        """ Push an artifact to S3 with the given version number """

        bucket_parts = self.bucket.split("/")
        bucket_parts.append(artifact.getVersionedName(version, prefix=prefix))
        bucket = bucket_parts[0]
        path = "/".join(bucket_parts[1:])

        # If the object exists and we are not force pushing, raise an error
        client = self.connect()
        if (not force):
            response = client.list_objects_v2(Bucket=bucket, Prefix=path)
            if ("Contents" in response.keys()):
                print(response["Contents"][0]["Key"])
                raise RuntimeError(self.ERROR_ALREADY_PUSHED)

        # Upload the artifact with the versioned name
        client.upload_file(artifact.file, bucket, path)

    def pull(self, artifact, version, currentVersion=None, override=False, user
        =None, token=None, in_memory=False):
        """ Pull an artifact from S3 with the given version or the LATEST compatible version """
        client = self.connect()
    
        # Construct bucket and path
        bucket_parts = self.bucket.split("/")
        bucket = bucket_parts[0]
    
        # Handle version resolution
        if version == "LATEST":
            if currentVersion is None:
                raise ValueError("currentVersion must be specified when using LATEST")
        
            # List all versions and find the latest compatible one
            prefix = f"{artifact.name}-"
            response = client.list_objects_v2(Bucket=bucket, Prefix=prefix)
            if "Contents" not in response:
                raise RuntimeError("No versions found for artifact")
            
            versions = []
            for obj in response["Contents"]:
                try:
                    ver = Semver.fromString(obj["Key"].split("-")[-1])
                    if ver.isCompatible(currentVersion):
                        versions.append(ver)
                except:
                    continue
                
            if not versions:
                raise RuntimeError("No compatible versions found")
            
            version = str(max(versions))
    
        # Construct full path
        bucket_parts.append(artifact.getVersionedName(version))
        path = "/".join(bucket_parts[1:])
    
        # Check if file exists locally and handle override
        if not override and artifact.exists():
            raise RuntimeError("File already exists locally and override is False")
    
        # Download the file
        if in_memory:
            response = client.get_object(Bucket=bucket, Key=path)
            return response["Body"].read()
        else:
            client.download_file(bucket, path, artifact.file)
            return None
