"""Tests for optional AWS S3 and Apache Spark integrations."""

from __future__ import annotations

import json
import os
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from src.integrations.s3_storage import S3StorageError, store_input, store_result
from src.integrations.spark_analytics import analyze_batch_results


def test_integrations_are_disabled_without_configuration() -> None:
    with patch.dict(os.environ, {}, clear=True):
        assert store_input(user_id="user-1", filename="rx.png", content=b"image") is None
        assert analyze_batch_results([]) is None


def test_s3_stores_input_and_ocr_result_with_kms_encryption() -> None:
    client = Mock()
    boto3 = SimpleNamespace(client=Mock(return_value=client))
    environment = {
        "AWS_S3_BUCKET": "prescriptions",
        "AWS_REGION": "us-east-1",
        "AWS_S3_KMS_KEY_ID": "kms-key",
    }

    with patch.dict(os.environ, environment, clear=True), patch.dict(
        sys.modules, {"boto3": boto3}
    ):
        keys = store_input(
            user_id="user-1",
            filename="scan.png",
            content=b"image",
            job_id="job-1",
        )
        assert keys is not None
        assert keys["input_key"].startswith("prescriptions/user-1/job-1/")

        result = {"extracted_fields": {"medicines": []}}
        store_result(key=keys["result_key"], result=result)

    assert client.put_object.call_count == 2
    input_call, result_call = client.put_object.call_args_list
    assert input_call.kwargs["ServerSideEncryption"] == "aws:kms"
    assert result_call.kwargs["SSEKMSKeyId"] == "kms-key"
    assert json.loads(result_call.kwargs["Body"]) == result


def test_s3_errors_are_not_silently_ignored() -> None:
    client = Mock()
    client.put_object.side_effect = OSError("permission denied")
    boto3 = SimpleNamespace(client=Mock(return_value=client))

    with patch.dict(os.environ, {"AWS_S3_BUCKET": "prescriptions"}, clear=True), patch.dict(
        sys.modules, {"boto3": boto3}
    ):
        with pytest.raises(S3StorageError, match="input"):
            store_input(user_id="user-1", filename="scan.png", content=b"image")
