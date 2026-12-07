from dataclasses import dataclass

import boto3
from botocore.exceptions import ClientError

from podcast_agent.common.settings import CommonSettings


@dataclass
class Mp3:
    data: bytes
    content_range: str | None  # "bytes 0-99/2400000" if only a part was asked for


class RangeError(Exception):
    """The part asked for is past the end of the file."""


class AudioStorage:
    """Episode mp3s in S3-compatible storage (MinIO locally). The bucket is private."""

    def __init__(self, settings: CommonSettings) -> None:
        self.bucket = settings.s3_bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key,
            region_name=settings.s3_region,
        )

    def ensure_bucket(self) -> None:
        try:
            self.client.head_bucket(Bucket=self.bucket)
        except ClientError:
            self.client.create_bucket(Bucket=self.bucket)

    def put_mp3(self, key: str, data: bytes) -> None:
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType="audio/mpeg")

    def get_mp3(self, key: str, byte_range: str | None = None) -> Mp3:
        """The file, or the part in byte_range (an HTTP Range header, "bytes=0-99")."""
        extra = {"Range": byte_range} if byte_range else {}
        try:
            obj = self.client.get_object(Bucket=self.bucket, Key=key, **extra)
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "InvalidRange":
                raise RangeError from exc
            raise
        return Mp3(obj["Body"].read(), obj.get("ContentRange"))
