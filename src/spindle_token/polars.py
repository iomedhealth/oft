from collections.abc import Mapping, Iterable
import polars as pl
from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    load_pem_public_key,
)

from spindle_token.core import PiiAttribute, Token, TokenProtocol
from spindle_token._crypto import private_key_from_env, public_key_from_env
from spindle_token._utils import attr_id_to_col_name
from spindle_token.adapters.polars import PolarsAdapter

__all__ = ["tokenize", "transcode_out", "transcode_in"]


def _bound_protocols(tokens: Iterable[Token], private_key: bytes, public_key: bytes | None):
    protocols: dict[str, TokenProtocol] = {}
    for token in tokens:
        if token.protocol.factory_id not in protocols:
            protocols[token.protocol.factory_id] = token.protocol.bind(private_key, public_key)
    return protocols


def tokenize(
    df: pl.DataFrame,
    col_mapping: Mapping[PiiAttribute, str],
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> pl.DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)

    adapter = PolarsAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)

    to_drop: set[str] = set()

    with_normalized = df.with_columns(
        *[
            attr.transform(
                adapter.col(input_col), adapter.get_column_type(df, input_col), adapter
            ).alias(attr_id_to_col_name(attr.attr_id))
            for attr, input_col in col_mapping.items()
        ]
    )
    to_drop.update(
        [attr_id_to_col_name(attr.attr_id) for attr in col_mapping.keys()]
    )

    all_attrs: dict[str, str] = {
        attr.attr_id: attr_id_to_col_name(attr.attr_id) for attr in col_mapping.keys()
    }

    df_with_derivatives = with_normalized
    for attr in col_mapping.keys():
        attr_name = attr_id_to_col_name(attr.attr_id)
        for derivative_id, derivate_attr in attr.derivatives().items():
            if derivative_id in all_attrs:
                continue
            derivative_name = attr_id_to_col_name(derivative_id)
            df_with_derivatives = df_with_derivatives.with_columns(
                derivate_attr.transform(
                    adapter.col(attr_name),
                    adapter.get_column_type(df_with_derivatives, attr_name),
                    adapter,
                ).alias(derivative_name)
            )
            all_attrs[derivative_id] = derivative_name
            to_drop.add(derivative_name)

    with_tokens = df_with_derivatives.with_columns(
        *[
            protocols[token.protocol.factory_id]
            .tokenize(
                [adapter.col(all_attrs[attr_id]) for attr_id in sorted(token.attribute_ids)],
                adapter,
            )
            .alias(token.name)
            for token in tokens
        ]
    )
    return with_tokens.drop(list(to_drop))


def transcode_out(
    df: pl.DataFrame,
    tokens: Iterable[Token],
    recipient_public_key: bytes | None = None,
    private_key: bytes | None = None,
) -> pl.DataFrame:
    if not recipient_public_key:
        recipient_public_key = public_key_from_env()
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)
    load_pem_public_key(recipient_public_key)

    adapter = PolarsAdapter()
    protocols = _bound_protocols(tokens, private_key, recipient_public_key)
    return df.with_columns(
        *[
            protocols[token.protocol.factory_id]
            .transcode_out(adapter.col(token.name), adapter)
            .alias(token.name)
            for token in tokens
        ]
    )


def transcode_in(
    df: pl.DataFrame,
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> pl.DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)

    adapter = PolarsAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)
    return df.with_columns(
        *[
            protocols[token.protocol.factory_id]
            .transcode_in(adapter.col(token.name), adapter)
            .alias(token.name)
            for token in tokens
        ]
    )
