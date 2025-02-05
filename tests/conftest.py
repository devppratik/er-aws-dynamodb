import pytest
from cdktf import Testing
from external_resources_io.input import parse_model

from er_aws_dynamodb.input import AppInterfaceInput

Testing.__test__ = False


@pytest.fixture
def raw_input_data() -> dict:
    """Fixture to provide test data for the AppInterfaceInput."""
    return {
        "data": {
            "identifier": "app-int-example-01-dynamodb1",
            "output_resource_name": "app-int-example-01-db1-dynamodb",
            "specs": [
                {
                    "key": "example_1_table_name_key",
                    "value": "example_table_name_1",
                    "billing_mode": "PROVISIONED",
                    "read_capacity": 1,
                    "write_capacity": 1,
                    "hash_key": "key",
                    "attributes": [{"name": "key", "type": "S"}],
                    "ttl": {"enabled": True, "attribute_name": "ttl"},
                },
                {
                    "key": "example_2_table_name_key",
                    "value": "example_table_name_2",
                    "billing_mode": "PROVISIONED",
                    "read_capacity": 1,
                    "write_capacity": 1,
                    "hash_key": "key",
                    "attributes": [{"name": "key", "type": "S"}],
                    "ttl": {"enabled": True, "attribute_name": "ttl"},
                },
            ],
            "output_prefix": "app-int-example-01-dynamodb1-dynamodb",
            "tags": {
                "managed_by_integration": "external_resources",
                "cluster": "appint-ex-01",
                "namespace": "example-dynamodb-01",
                "environment": "production",
                "app": "dynamodb-example",
            },
            "default_tags": [{"tags": {"app": "app-sre-infra"}}],
            "region": "us-east-1",
        },
        "provision": {
            "provision_provider": "aws",
            "provisioner": "app-int-example-01",
            "provider": "dynamodb",
            "identifier": "app-int-example-01-dynamodb1",
            "target_cluster": "appint-ex-01",
            "target_namespace": "example-dynamodb-01",
            "target_secret_name": "creds-dynamodb1",
            "module_provision_data": {
                "tf_state_bucket": "external-resources-terraform-state-dev",
                "tf_state_region": "us-east-1",
                "tf_state_dynamodb_table": "external-resources-terraform-lock",
                "tf_state_key": "aws/app-int-example-01/dynamodb/app-int-example-01-dynamodb1/terraform.tfstate",
            },
        },
    }


@pytest.fixture
def ai_input(raw_input_data: dict) -> AppInterfaceInput:
    """Fixture to provide the AppInterfaceInput."""
    return parse_model(AppInterfaceInput, raw_input_data)
