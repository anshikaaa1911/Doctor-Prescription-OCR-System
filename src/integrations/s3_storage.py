"""Optional S3 storage for prescription inputs and OCR results."""

from __future__ import annotations

import json
import os
from pathlib import PurePosixPath
from typing import Any
from uuid import uuid4


class S3StorageError(RuntimeError):
    """Raised when an enabled S3 integration cannot store an object."""


def store_input(
    *,
    user_id: str,
    filename: str,
    content: bytes,
    job_id: str | None = None,
) -> dict[str, str] | None:
    """Store an uploaded prescription and return its input/result object keys."""
    bucket = os.getenv("AWS_S3_BUCKET")
    if not bucket:
        return None

    extension = PurePosixPath(filename.replace("\\", "/")).suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png", ".pdf"}:
        extension = ".bin"
    item_id = uuid4().hex
    prefix_parts = ["prescriptions", user_id]
    if job_id:
        prefix_parts.append(job_id)
    prefix_parts.append(item_id)
    prefix = "/".join(prefix_parts)
    input_key = f"{prefix}/input{extension}"
    result_key = f"{prefix}/result.json"

    try:
        import boto3

        region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")
        client = boto3.client("s3", region_name=region) if region else boto3.client("s3")
        encryption_key = os.getenv("AWS_S3_KMS_KEY_ID")
        encryption = (
            {"ServerSideEncryption": "aws:kms", "SSEKMSKeyId": encryption_key}
            if encryption_key
            else {"ServerSideEncryption": "AES256"}
        )
        client.put_object(Bucket=bucket, Key=input_key, Body=content, **encryption)
    except Exception as exc:
        raise S3StorageError("Could not store prescription input in S3") from exc

    return {"input_key": input_key, "result_key": result_key}


def store_result(*, key: str, result: dict[str, Any]) -> None:
    """Store an OCR result JSON object at its paired S3 key."""
    bucket = os.getenv("AWS_S3_BUCKET")
    if not bucket:
        return

    try:
        import boto3

        region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")
        client = boto3.client("s3", region_name=region) if region else boto3.client("s3")
        encryption_key = os.getenv("AWS_S3_KMS_KEY_ID")
        encryption = (
            {"ServerSideEncryption": "aws:kms", "SSEKMSKeyId": encryption_key}
            if encryption_key
            else {"ServerSideEncryption": "AES256"}
        )
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=json.dumps(result, ensure_ascii=True).encode("utf-8"),
            ContentType="application/json",
            **encryption,
        )
    except Exception as exc:
        raise S3StorageError("Could not store OCR result in S3") from exc


def store_batch_analytics(
    *,
    user_id: str,
    job_id: str,
    analytics: dict[str, Any],
) -> str | None:
    """Store aggregate Spark output in the configured S3 bucket."""
    bucket = os.getenv("AWS_S3_BUCKET")
    if not bucket:
        return None

    key = f"prescriptions/{user_id}/{job_id}/analytics.json"
    try:
        import boto3

        region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")
        client = boto3.client("s3", region_name=region) if region else boto3.client("s3")
        encryption_key = os.getenv("AWS_S3_KMS_KEY_ID")
        encryption = (
            {"ServerSideEncryption": "aws:kms", "SSEKMSKeyId": encryption_key}
            if encryption_key
            else {"ServerSideEncryption": "AES256"}
        )
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=json.dumps(analytics, ensure_ascii=True).encode("utf-8"),
            ContentType="application/json",
            **encryption,
        )
    except Exception as exc:
        raise S3StorageError("Could not store batch analytics in S3") from exc

    return key
