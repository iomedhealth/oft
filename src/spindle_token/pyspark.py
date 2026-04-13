from collections.abc import Mapping, Iterable
from pyspark.sql import DataFrame
from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    load_pem_public_key,
)

from spindle_token.core import PiiAttribute, Token, TokenProtocol
from spindle_token._crypto import private_key_from_env, public_key_from_env
from spindle_token._utils import attr_id_to_col_name
from spindle_token.adapters.pyspark import PySparkAdapter

__all__ = ["tokenize", "transcode_out", "transcode_in"]


def _bound_protocols(tokens: Iterable[Token], private_key: bytes, public_key: bytes | None):
    protocols: dict[str, TokenProtocol] = {}
    for token in tokens:
        if token.protocol.factory_id not in protocols:
            protocols[token.protocol.factory_id] = token.protocol.bind(private_key, public_key)
    return protocols


def tokenize(
    df: DataFrame,
    col_mapping: Mapping[PiiAttribute, str],
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)

    adapter = PySparkAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)

    to_drop: set[str] = set()

    normalized_cols = []
    for attr, input_col in col_mapping.items():
        if input_col not in df.columns:
            raise ValueError(
                f"Input dataframe does not contain column {input_col} for attribute {attr}"
            )
        norm_name = attr_id_to_col_name(attr.attr_id)
        normalized_col = attr.transform(
            adapter.col(input_col), adapter.get_column_type(df, input_col), adapter
        ).alias(norm_name)
        normalized_cols.append(normalized_col)
        to_drop.add(norm_name)
    normalized = adapter.select(df, adapter.col("*"), *normalized_cols)

    all_attrs: dict[str, "Column"] = {
        attr.attr_id: adapter.col(attr_id_to_col_name(attr.attr_id))
        for attr in col_mapping.keys()
    }

    for attr in col_mapping.keys():
        attr_name = attr_id_to_col_name(attr.attr_id)
        for derivative_id, derivate_attr in attr.derivatives().items():
            if derivative_id in all_attrs:
                continue
            derivative_name = attr_id_to_col_name(derivative_id)
            all_attrs[derivative_id] = derivate_attr.transform(
                adapter.col(attr_name),
                adapter.get_column_type(normalized, attr_name),
                adapter,
            ).alias(derivative_name)
            to_drop.add(derivative_name)

    required_attrs = set()
    token_columns = []
    for token in tokens:
        required_attrs |= set(token.attribute_ids)
        protocol = protocols[token.protocol.factory_id]
        attribute_cols = [
            all_attrs[attr_id] for attr_id in sorted(token.attribute_ids)
        ]
        token_column = protocol.tokenize(attribute_cols, adapter).alias(token.name)
        token_columns.append(token_column)

    used = {
        attr_id: col for attr_id, col in all_attrs.items() if attr_id in required_attrs
    }
    all_pii = adapter.select(normalized, adapter.col("*"), *used.values())

    for attr_id in required_attrs:
        if attr_id_to_col_name(attr_id) not in all_pii.columns:
            raise ValueError(
                f"Required attribute {attr_id} not found in input data or derived attributes."
            )

    with_tokens = adapter.select(all_pii, adapter.col("*"), *token_columns)
    return adapter.drop(with_tokens, *to_drop)


def transcode_out(
    df: DataFrame,
    tokens: Iterable[Token],
    recipient_public_key: bytes | None = None,
    private_key: bytes | None = None,
) -> DataFrame:
    if not recipient_public_key:
        recipient_public_key = public_key_from_env()
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)
    load_pem_public_key(recipient_public_key)

    adapter = PySparkAdapter()
    protocols = _bound_protocols(tokens, private_key, recipient_public_key)
    return adapter.with_columns(
        df,
        {
            token.name: protocols[token.protocol.factory_id].transcode_out(
                adapter.col(token.name), adapter
            )
            for token in tokens
        },
    )


def transcode_in(
    df: DataFrame,
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)
    
    adapter = PySparkAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)
    return adapter.with_columns(
        df,
        {
            token.name: protocols[token.protocol.factory_id].transcode_in(
                adapter.col(token.name), adapter
            )
            for token in tokens
        },
    )
