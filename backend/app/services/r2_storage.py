import boto3
from botocore.config import Config

from app.core.config import get_settings


def _get_client():
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint_url,
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        config=Config(signature_version="s3v4"),
    )


def upload_xml(
    rfc: str,
    year: int,
    month: int,
    direction: str,
    taxo_ref: str,
    content: bytes,
) -> str:
    """
    Upload XML to R2 storage.
    Returns the storage path.
    """
    settings = get_settings()
    client = _get_client()

    path = f"{rfc}/{year}/{month:02d}/{direction}/{taxo_ref}.xml"

    client.put_object(
        Bucket=settings.r2_bucket_name,
        Key=path,
        Body=content,
        ContentType="application/xml",
    )

    return path


def download_xml(path: str) -> bytes:
    """Download XML from R2 storage."""
    settings = get_settings()
    client = _get_client()

    response = client.get_object(
        Bucket=settings.r2_bucket_name,
        Key=path,
    )

    return response["Body"].read()


def generate_presigned_url(path: str, expires: int = 3600) -> str:
    """Generate a presigned URL for downloading XML."""
    settings = get_settings()
    client = _get_client()

    return client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.r2_bucket_name,
            "Key": path,
        },
        ExpiresIn=expires,
    )


def delete_xml(path: str) -> None:
    """Delete XML from R2 storage."""
    settings = get_settings()
    client = _get_client()

    client.delete_object(
        Bucket=settings.r2_bucket_name,
        Key=path,
    )
