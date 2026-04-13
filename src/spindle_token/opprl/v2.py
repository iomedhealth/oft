from typing import ClassVar, Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    load_pem_private_key,
)

import spindle_token.opprl.v0 as v0
from spindle_token.core import Token, TokenProtocol, TokenProtocolFactory
from spindle_token.adapters.base import DataFrameAdapter
from spindle_token._crypto import (
    make_asymmetric_decrypter,
    make_asymmetric_encrypter,
    make_deterministic_decrypter,
    make_deterministic_encrypter,
)
from spindle_token.opprl._common import (
    DateAttribute,
    EmailAttribute,
    GenderAttribute,
    GroupNumberAttribute,
    HashedEmail,
    MemberIdAttribute,
    NameAttribute,
    PhoneNumberAttribute,
    SsnAttribute,
)

__all__ = ["OpprlV2"]


def _derive_aes_key(private_key: bytes) -> bytes:
    """Derive the v2 AES key from a canonicalized RSA private key."""
    key = load_pem_private_key(private_key, None)
    if not isinstance(key, rsa.RSAPrivateKey):
        raise TypeError(f"Incorrect key type. Expected RSA private key, got {type(key)}.")

    canonical_private_key = key.private_bytes(
        encoding=Encoding.DER,
        format=PrivateFormat.PKCS8,
        encryption_algorithm=NoEncryption(),
    )
    hkdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"opprl.v2.aes")
    return hkdf.derive(canonical_private_key)


class _ProtocolV2(TokenProtocol):
    def __init__(self, private_key: bytes, recipient_public_key: bytes | None):
        self.aes_key = _derive_aes_key(private_key)
        self.private_key = private_key
        self.recipient_public_key = recipient_public_key

    def tokenize(self, attribute_cols: list[Any], adapter: DataFrameAdapter) -> Any:
        encrypt_aes = adapter.udf(make_deterministic_encrypter(self.aes_key), "binary")
        return v0._tokenize_impl(attribute_cols, encrypt_aes, adapter)

    def transcode_out(self, token: Any, adapter: DataFrameAdapter) -> Any:
        if not self.recipient_public_key:
            raise ValueError("No recipient public key provided")
        decrypt_aes = adapter.udf(make_deterministic_decrypter(self.aes_key), "binary")
        encrypt_rsa = adapter.udf(
            make_asymmetric_encrypter(self.recipient_public_key), "binary"
        )
        return v0._transcrypt_out_impl(token, decrypt_aes, encrypt_rsa, adapter)

    def transcode_in(self, ephemeral_token: Any, adapter: DataFrameAdapter) -> Any:
        decrypt_rsa = adapter.udf(
            make_asymmetric_decrypter(self.private_key), "binary"
        )
        encrypt_aes = adapter.udf(make_deterministic_encrypter(self.aes_key), "binary")
        return v0._transcrypt_in_impl(
            ephemeral_token, decrypt_rsa, encrypt_aes, adapter
        )


class _ProtocolFactoryV2(TokenProtocolFactory[_ProtocolV2]):
    def __init__(self, factory_id: str):
        super().__init__(factory_id)

    def bind(self, private_key: bytes, recipient_public_key: bytes | None) -> _ProtocolV2:
        return _ProtocolV2(private_key, recipient_public_key)


class OpprlV2:
    """All instances of [PiiAttribute][spindle_token.core.PiiAttribute], [Token][spindle_token.core.Token], and
    [TokenProtocolFactory][spindle_token.core.TokenProtocolFactory] for v2 of the OPPRL protocol."""

    first_name: ClassVar[NameAttribute] = NameAttribute("opprl.v2.first")
    last_name: ClassVar[NameAttribute] = NameAttribute("opprl.v2.last")
    gender: ClassVar[GenderAttribute] = GenderAttribute("opprl.v2.gender")
    birth_date: ClassVar[DateAttribute] = DateAttribute(
        "opprl.v2.birth_date", "yyyy-MM-dd"
    )
    email: ClassVar[EmailAttribute] = EmailAttribute("opprl.v2.email")
    hem: ClassVar[HashedEmail] = HashedEmail(email.sha2.attr_id)
    phone: ClassVar[PhoneNumberAttribute] = PhoneNumberAttribute("opprl.v2.phone")
    ssn: ClassVar[SsnAttribute] = SsnAttribute("opprl.v2.ssn")
    group_number: ClassVar[GroupNumberAttribute] = GroupNumberAttribute(
        "opprl.v2.group_number"
    )
    member_id: ClassVar[MemberIdAttribute] = MemberIdAttribute("opprl.v2.member_id")
    protocol: ClassVar[TokenProtocolFactory] = _ProtocolFactoryV2("opprl.v2")
    token1: ClassVar[Token] = Token(
        "opprl_token_1v2",
        protocol,
        (
            first_name.initial.attr_id,
            last_name.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
    token2: ClassVar[Token] = Token(
        "opprl_token_2v2",
        protocol,
        (
            first_name.soundex.attr_id,
            last_name.soundex.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
    token3: ClassVar[Token] = Token(
        "opprl_token_3v2",
        protocol,
        (
            first_name.metaphone.attr_id,
            last_name.metaphone.attr_id,
            gender.attr_id,
            birth_date.attr_id,
        ),
    )
    token4: ClassVar[Token] = Token(
        "opprl_token_4v2",
        protocol,
        (first_name.initial.attr_id, last_name.attr_id, birth_date.attr_id),
    )
    token5: ClassVar[Token] = Token(
        "opprl_token_5v2",
        protocol,
        (first_name.soundex.attr_id, last_name.soundex.attr_id, birth_date.attr_id),
    )
    token6: ClassVar[Token] = Token(
        "opprl_token_6v2",
        protocol,
        (
            first_name.metaphone.attr_id,
            last_name.metaphone.attr_id,
            birth_date.attr_id,
        ),
    )
    token7: ClassVar[Token] = Token(
        "opprl_token_7v2",
        protocol,
        (first_name.attr_id, phone.attr_id),
    )
    token8: ClassVar[Token] = Token(
        "opprl_token_8v2",
        protocol,
        (birth_date.attr_id, phone.attr_id),
    )
    token9: ClassVar[Token] = Token(
        "opprl_token_9v2",
        protocol,
        (first_name.attr_id, ssn.attr_id),
    )
    token10: ClassVar[Token] = Token(
        "opprl_token_10v2",
        protocol,
        (birth_date.attr_id, ssn.attr_id),
    )
    token11: ClassVar[Token] = Token(
        "opprl_token_11v2",
        protocol,
        (email.attr_id,),
    )
    token12: ClassVar[Token] = Token("opprl_token_12v2", protocol, (hem.attr_id,))
    token13: ClassVar[Token] = Token(
        "opprl_token_13v2",
        protocol,
        (group_number.attr_id, member_id.attr_id),
    )
