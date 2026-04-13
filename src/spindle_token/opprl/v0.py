from typing import ClassVar, Callable, Any
from cryptography.hazmat.primitives.hashes import Hash, SHAKE256

from spindle_token.core import Token, TokenProtocol, TokenProtocolFactory
from spindle_token.adapters.base import DataFrameAdapter
from spindle_token._crypto import (
    make_deterministic_encrypter,
    make_deterministic_decrypter,
    make_asymmetric_encrypter,
    make_asymmetric_decrypter,
)
from spindle_token._utils import attr_id_to_col_name
from spindle_token.opprl._common import NameAttribute, GenderAttribute, DateAttribute

__all__ = ["OpprlV0"]


def _derive_aes_key(rsa_key: bytes) -> bytes:
    """Derives an AES key from the given RSA private key using SHAKE"""
    digest = Hash(SHAKE256(32))
    digest.update(rsa_key)
    return digest.finalize()


def _tokenize_impl(
    attribute_cols: list[Any],
    encrypt_aes: Callable[[Any], Any],
    adapter: DataFrameAdapter,
) -> Any:
    sorted_attribute_cols = attribute_cols
    plaintext_str = adapter.array_join(adapter.array(*sorted_attribute_cols), delimiter=":")
    token = adapter.base64(
        encrypt_aes(adapter.to_binary(adapter.sha2(plaintext_str, 512), "hex"))
    )

    return adapter.when(
        adapter.exists(adapter.array(*sorted_attribute_cols), adapter.isnull),
        adapter.lit(None),
        otherwise=token,
    )


def _transcrypt_out_impl(
    token: Any,
    decrypt_aes: Callable[[Any], Any],
    encrypt_rsa: Callable[[Any], Any],
    adapter: DataFrameAdapter,
):
    """The implementation logic for `tokenize_out` introduced by OPPRL v0."""
    return adapter.base64_no_newline(
        encrypt_rsa(decrypt_aes(adapter.to_binary(token, "base64")))
    )


def _transcrypt_in_impl(
    ephemeral_token: Any,
    decrypt_rsa: Callable[[Any], Any],
    encrypt_aes: Callable[[Any], Any],
    adapter: DataFrameAdapter,
):
    """The implementation logic for `tokenize_in` introduced by OPPRL v0."""
    return adapter.base64_no_newline(
        encrypt_aes(decrypt_rsa(adapter.to_binary(ephemeral_token, "base64")))
    )


class _ProtocolV0(TokenProtocol):
    def __init__(self, private_key: bytes, recipient_public_key: bytes | None):
        self.aes_key = _derive_aes_key(private_key)
        self.private_key = private_key
        self.recipient_public_key = recipient_public_key

    def tokenize(self, attribute_ids: list[str], adapter: DataFrameAdapter) -> Any:
        encrypt_aes = adapter.udf(make_deterministic_encrypter(self.aes_key), "binary")
        return _tokenize_impl(attribute_ids, encrypt_aes, adapter)

    def transcode_out(self, token: Any, adapter: DataFrameAdapter) -> Any:
        if not self.recipient_public_key:
            raise ValueError("No recipient public key provided")
        decrypt_aes = adapter.udf(make_deterministic_decrypter(self.aes_key), "binary")
        encrypt_rsa = adapter.udf(
            make_asymmetric_encrypter(self.recipient_public_key), "binary"
        )
        return _transcrypt_out_impl(token, decrypt_aes, encrypt_rsa, adapter)

    def transcode_in(self, ephemeral_token: Any, adapter: DataFrameAdapter) -> Any:
        decrypt_rsa = adapter.udf(
            make_asymmetric_decrypter(self.private_key), "binary"
        )
        encrypt_aes = adapter.udf(make_deterministic_encrypter(self.aes_key), "binary")
        return _transcrypt_in_impl(
            ephemeral_token, decrypt_rsa, encrypt_aes, adapter
        )


class _ProtocolFactoryV0(TokenProtocolFactory[_ProtocolV0]):
    def __init__(self, factory_id: str):
        super().__init__(factory_id)

    def bind(self, private_key: bytes, recipient_public_key: bytes | None) -> _ProtocolV0:
        return _ProtocolV0(private_key, recipient_public_key)


class OpprlV0:
    """All instances of [PiiAttribute][spindle_token.core.PiiAttribute], [Token][spindle_token.core.Token], and
    [TokenProtocolFactory][spindle_token.core.TokenProtocolFactory] for v0 of the OPPRL protocol."""

    first_name: ClassVar[NameAttribute] = NameAttribute("opprl.v0.first")
    last_name: ClassVar[NameAttribute] = NameAttribute("opprl.v0.last")
    gender: ClassVar[GenderAttribute] = GenderAttribute("opprl.v0.gender")
    birth_date: ClassVar[DateAttribute] = DateAttribute(
        "opprl.v0.birth_date", "yyyy-MM-dd"
    )
    protocol: ClassVar[TokenProtocolFactory] = _ProtocolFactoryV0("opprl.v0")
    token1: ClassVar[Token] = Token(
        "opprl_token_1v0",
        protocol,
        (
            first_name.initial.attr_id,
            last_name.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
    token2: ClassVar[Token] = Token(
        "opprl_token_2v0",
        protocol,
        (
            first_name.soundex.attr_id,
            last_name.soundex.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
    token3: ClassVar[Token] = Token(
        "opprl_token_3v0",
        protocol,
        (
            first_name.metaphone.attr_id,
            last_name.metaphone.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
