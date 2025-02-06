import json

from cdktf import S3Backend, TerraformOutput, TerraformStack
from cdktf_cdktf_provider_aws.dynamodb_table import (
    DynamodbTable,
    DynamodbTableAttribute,
    DynamodbTableTtl,
)
from cdktf_cdktf_provider_aws.iam_access_key import IamAccessKey
from cdktf_cdktf_provider_aws.iam_policy import IamPolicy
from cdktf_cdktf_provider_aws.iam_user import IamUser
from cdktf_cdktf_provider_aws.iam_user_policy_attachment import IamUserPolicyAttachment
from cdktf_cdktf_provider_aws.provider import AwsProvider
from cdktf_cdktf_provider_random.provider import RandomProvider
from constructs import Construct

from .input import AppInterfaceInput, DynamodbTableSpec


class DynamodbStack(TerraformStack):
    """Stack to create dynamodb"""

    def __init__(
        self, scope: Construct, id_: str, app_interface_input: AppInterfaceInput
    ) -> None:
        super().__init__(scope, id_)
        self.data = app_interface_input.data
        self.provision = app_interface_input.provision
        self._init_providers()
        self._run()

    def _outputs(self, dynamodb_tables_map: dict[str, DynamodbTable]) -> None:
        TerraformOutput(
            self,
            f"{self.data.output_prefix}__aws_access_key_id",
            sensitive=True,
            value=self.iam_access_key.id,
        )
        TerraformOutput(
            self,
            f"{self.data.output_prefix}__aws_secret_access_key",
            sensitive=True,
            value=self.iam_access_key.secret,
        )
        for key, val in dynamodb_tables_map.items():
            TerraformOutput(self, f"{self.data.identifier}_{key}", value=val.name)
        TerraformOutput(
            self, f"{self.data.output_prefix}_aws_region", value=self.data.region
        )
        TerraformOutput(
            self,
            f"{self.data.output_prefix}_endpoint",
            value=f"https://dynamodb.{self.data.region}.amazonaws.com",
        )

    def _run(self) -> None:
        dynamodb_tables_map = {
            spec.key: self._create_dynamodb_table(spec) for spec in self.data.specs
        }
        self.user = self._get_user()
        self.iam_access_key = self._get_access_key()
        self.policy = self._create_iam_policy(dynamodb_tables_map)
        self.policy_attachment = self._create_policy_attachment()
        self._outputs(dynamodb_tables_map)

    def _get_access_key(self) -> IamAccessKey:
        return IamAccessKey(
            self,
            id_=self.data.identifier + "_iam_key",
            user=self.user.id,
            depends_on=[self.user],
        )

    def _create_policy_attachment(self) -> IamUserPolicyAttachment:
        return IamUserPolicyAttachment(
            self,
            self.data.identifier + "__attachment",
            user=self.user.name,
            policy_arn=self.policy.arn,
            depends_on=[self.user, self.policy],
        )

    def _get_user(self) -> IamUser:
        return IamUser(
            self,
            id_=self.data.identifier + "_user",
            name=self.data.identifier,
            tags=self.data.tags,
        )

    def _create_iam_policy(
        self, dynamodb_tables: dict[str, DynamodbTable]
    ) -> IamPolicy:
        policy_dict = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": ["dynamodb:*"],
                    "Resource": [
                        f"{dynamodb_table.arn}"
                        for dynamodb_table in dynamodb_tables.values()
                    ],
                }
            ],
        }
        return IamPolicy(
            self,
            self.data.identifier,
            policy=json.dumps(policy_dict),
            depends_on=[self.user],
        )

    @staticmethod
    def _get_dynamodb_ttl(spec: DynamodbTableSpec) -> DynamodbTableTtl | None:
        if spec.ttl:
            return DynamodbTableTtl(
                attribute_name=spec.ttl["attribute_name"],
                enabled=spec.ttl["enabled"],
            )
        return None

    def _create_dynamodb_table(self, spec: DynamodbTableSpec) -> DynamodbTable:
        return DynamodbTable(
            self,
            spec.value,
            attribute=self._get_dynamodb_attributes(spec.attributes),
            billing_mode=spec.billing_mode,
            hash_key=spec.hash_key,
            name=spec.value,
            read_capacity=spec.read_capacity,
            write_capacity=spec.write_capacity,
            ttl=self._get_dynamodb_ttl(spec),
            tags=self.data.tags,
        )

    @staticmethod
    def _get_dynamodb_attributes(
        raw_attributes: list[dict[str, str]],
    ) -> list[DynamodbTableAttribute]:
        dynamodb_table_attributes: list[DynamodbTableAttribute] = [
            DynamodbTableAttribute(
                name=raw_attribute["name"],
                type=raw_attribute["type"],
            )
            for raw_attribute in raw_attributes
        ]
        return dynamodb_table_attributes

    def _init_providers(self) -> None:
        S3Backend(
            self,
            bucket=self.provision.module_provision_data.tf_state_bucket,
            key=self.provision.module_provision_data.tf_state_key,
            encrypt=True,
            region=self.provision.module_provision_data.tf_state_region,
            dynamodb_table=self.provision.module_provision_data.tf_state_dynamodb_table,
            profile="external-resources-state",
        )
        AwsProvider(
            self,
            "Aws",
            region=self.data.region,
            default_tags=self.data.default_tags,
        )
        RandomProvider(self, "Random")
