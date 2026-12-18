from __future__ import annotations

from typing import Any, Type

from apps.configs.constants import KeyProviderType
from apps.configs.exceptions import KeyProviderConfigError, KeyProviderNotImplementedError
from apps.configs.services.key_provider.aws_kms import AWSKMSKeyProvider
from apps.configs.services.key_provider.azure_kv import AzureKeyVaultKeyProvider
from apps.configs.services.key_provider.base import KeyProvider
from apps.configs.services.key_provider.gcp_kms import GCPKMSKeyProvider
from apps.configs.services.key_provider.local_crypto import LocalCryptoKeyProvider
from apps.configs.services.key_provider.vault import VaultKeyProvider


PROVIDER_REGISTRY: dict[str, Type[KeyProvider]] = {
    KeyProviderType.LOCAL_CRYPTO.value: LocalCryptoKeyProvider,
    KeyProviderType.AWS_KMS.value: AWSKMSKeyProvider,
    KeyProviderType.GCP_KMS.value: GCPKMSKeyProvider,
    KeyProviderType.AZURE_KV.value: AzureKeyVaultKeyProvider,
    KeyProviderType.VAULT.value: VaultKeyProvider,
}


def register_provider(provider_type: str, provider_class: Type[KeyProvider]) -> None:
    if not provider_type or not isinstance(provider_class, type) or not issubclass(provider_class, KeyProvider):
        raise KeyProviderConfigError("Provider must be a KeyProvider subclass and provider_type must be provided.")
    PROVIDER_REGISTRY[provider_type] = provider_class


def get_provider_class(provider_type: str) -> Type[KeyProvider]:
    provider = PROVIDER_REGISTRY.get(provider_type)
    if provider is None:
        raise KeyProviderNotImplementedError(f"No provider registered for type '{provider_type}'.")
    return provider


def build_provider(provider_type: str, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> KeyProvider:
    provider_class = get_provider_class(provider_type)
    return provider_class(config=config, credentials=credentials or {}, options=options or {})


def build_provider_for_config(provider_config: Any) -> KeyProvider:
    if provider_config is None:
        raise KeyProviderConfigError("KeyProviderConfig instance is required.")
    return build_provider(getattr(provider_config, "provider_type", ""), config=provider_config, credentials=getattr(provider_config, "credentials", None) or {}, options=getattr(provider_config, "options", None) or {})


def supported_provider_types() -> list[str]:
    return sorted(PROVIDER_REGISTRY.keys())


def provider_available(provider_type: str) -> bool:
    return provider_type in PROVIDER_REGISTRY