import boto3
from schema import Schema, And, Optional
from .artifactRepo import ArtifactRepo
from ...objects.semver import Semver

class S3Repo(ArtifactRepo):
    """
    S3 File System Class

    S3 connection details for saving artifacts in AWS S3 buckets
    """
    schema = Schema({'bucket': And(str, error=
        "S3 'bucket' must be a String"), 'region': And(str, error=
        "S3 'region' must be a String"), Optional('profile'): And(str,
        error="S3 'profile' must be a String")}, ignore_extra_keys=True)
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
        session = boto3.Session(region_name=self.region, profile_name=self.profile)
        return session.client('s3')

    def push(self, artifact, version, force=False, user=None, token=None,
        prefix=None):
        """ Push an artifact to S3 with the given version number """
        s3_client = self.connect()
        key = f"{prefix}/{artifact.name}/{version}" if prefix else f"{artifact.name}/{version}"
        s3_client.upload_fileobj(artifact.data, self.bucket, key)
        return f"s3://{self.bucket}/{key}"

    def pull(self, artifact, version, currentVersion=None, override=False,
        user=None, token=None, in_memory=False):
        """ Pull an artifact from S3 with the given version or the LATEST compatible version """
        s3_client = self.connect()
        if version == "LATEST":
            # Get the latest compatible version
            versions = []
            paginator = s3_client.get_paginator('list_objects_v2')
            for page in paginator.paginate(Bucket=self.bucket, Prefix=f"{artifact.name}/"):
                for obj in page.get('Contents', []):
                    ver = obj['Key'].split('/')[-1]
                    if Semver.is_valid(ver) and (currentVersion is None or Semver.is_compatible(ver, currentVersion)):
                        versions.append(ver)
            if not versions:
                raise ValueError("No compatible versions found")
            version = max(versions, key=lambda v: Semver(v))
        
        key = f"{artifact.name}/{version}"
        if in_memory:
            import io
            buf = io.BytesIO()
            s3_client.download_fileobj(self.bucket, key, buf)
            buf.seek(0)
            return buf
        else:
            local_path = f"/tmp/{artifact.name}_{version}"
            s3_client.download_file(self.bucket, key, local_path)
            return local_path
