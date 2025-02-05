from collections.abc import Sequence
from typing import Any

from external_resources_io.input import AppInterfaceProvision
from pydantic import BaseModel


class DynamodbTableSpec(BaseModel):
    """Data class to hold properties of dynamodb"""

    key: str
    value: str
    billing_mode: str
    read_capacity: int
    write_capacity: int
    hash_key: str
    attributes: list[dict[str, str]]
    ttl: dict[str, Any]


class DynamodbData(BaseModel):
    """Class to store dynamodb input data"""

    region: str
    identifier: str
    output_resource_name: str | None = None
    output_prefix: str
    tags: dict[str, Any] | None = None
    default_tags: Sequence[dict[str, Any]] | None = None
    # dynamodb specific
    specs: list[DynamodbTableSpec]


class AppInterfaceInput(BaseModel):
    """Input model for AWS MSK"""

    data: DynamodbData
    provision: AppInterfaceProvision
