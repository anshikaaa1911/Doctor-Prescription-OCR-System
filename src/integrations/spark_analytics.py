"""Optional Apache Spark summaries for asynchronous OCR batches."""

from __future__ import annotations

import os
from typing import Any


def analyze_batch_results(results: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Aggregate OCR batch outcomes with Spark when configured."""
    master = os.getenv("SPARK_MASTER")
    if not master:
        return None

    try:
        from pyspark.sql import SparkSession
        from pyspark.sql.functions import avg, sum as spark_sum
        from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType
    except ImportError as exc:
        raise RuntimeError(
            "Spark is enabled but PySpark is not installed; install requirements-integrations.txt"
        ) from exc

    rows = []
    for item in results:
        result = item.get("result") or {}
        ocr = result.get("ocr") or {}
        fields = result.get("extracted_fields") or {}
        confidence = ocr.get("confidence")
        rows.append(
            (
                "failed" if item.get("error") else "success",
                float(confidence) if isinstance(confidence, (int, float)) else None,
                len(fields.get("medicines") or []),
            )
        )

    schema = StructType(
        [
            StructField("status", StringType(), nullable=False),
            StructField("ocr_confidence", DoubleType(), nullable=True),
            StructField("medicine_count", IntegerType(), nullable=False),
        ]
    )
    spark = None
    try:
        spark = SparkSession.builder.master(master).appName("prescription-ocr-batch").getOrCreate()
        data = spark.createDataFrame(rows, schema=schema)
        summary = data.agg(
            avg("ocr_confidence").alias("average_ocr_confidence"),
            spark_sum("medicine_count").alias("medicine_count"),
        ).first()
        # Count statuses and medicines separately so empty/failed batches are included.
        counts = data.groupBy("status").count().collect()
        status_counts = {row["status"]: row["count"] for row in counts}
        average_confidence = summary["average_ocr_confidence"]
        return {
            "total_files": len(rows),
            "successful_files": status_counts.get("success", 0),
            "failed_files": status_counts.get("failed", 0),
            "average_ocr_confidence": (
                round(float(average_confidence), 2) if average_confidence is not None else None
            ),
            "medicine_count": int(summary["medicine_count"] or 0),
        }
    finally:
        if spark is not None:
            spark.stop()
