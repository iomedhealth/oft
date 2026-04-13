from collections.abc import Mapping, Iterable
import pandas as pd
from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    load_pem_public_key,
)

from spindle_token.core import PiiAttribute, Token, TokenProtocol
from spindle_token._crypto import private_key_from_env, public_key_from_env
from spindle_token._utils import attr_id_to_col_name
from spindle_token.adapters.pandas import PandasAdapter

__all__ = ["tokenize", "transcode_out", "transcode_in"]


def _bound_protocols(tokens: Iterable[Token], private_key: bytes, public_key: bytes | None):
    protocols: dict[str, TokenProtocol] = {}
    for token in tokens:
        if token.protocol.factory_id not in protocols:
            protocols[token.protocol.factory_id] = token.protocol.bind(private_key, public_key)
    return protocols


def tokenize(
    df: pd.DataFrame,
    col_mapping: Mapping[PiiAttribute, str],
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> pd.DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)

    adapter = PandasAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)

    to_drop: set[str] = set()

    df_copy = df.copy()

    for attr, input_col in col_mapping.items():
        if input_col not in df.columns:
            raise ValueError(
                f"Input dataframe does not contain column {input_col} for attribute {attr}"
            )
        norm_name = attr_id_to_col_name(attr.attr_id)
        df_copy[norm_name] = attr.transform(
            df_copy[input_col], adapter.get_column_type(df, input_col), adapter
        )
        to_drop.add(norm_name)

    all_attrs: dict[str, str] = {
        attr.attr_id: attr_id_to_col_name(attr.attr_id) for attr in col_mapping.keys()
    }

    for attr in col_mapping.keys():
        attr_name = attr_id_to_col_name(attr.attr_id)
        for derivative_id, derivate_attr in attr.derivatives().items():
            if derivative_id in all_attrs:
                continue
            derivative_name = attr_id_to_col_name(derivative_id)
            df_copy[derivative_name] = derivate_attr.transform(
                df_copy[attr_name],
                adapter.get_column_type(df_copy, attr_name),
                adapter,
            )
            all_attrs[derivative_id] = derivative_name
            to_drop.add(derivative_name)

    for token in tokens:
        protocol = protocols[token.protocol.factory_id]
        attribute_cols = [
            df_copy[all_attrs[attr_id]] for attr_id in sorted(token.attribute_ids)
        ]
        df_copy[token.name] = protocol.tokenize(
            attribute_cols, adapter
        )

    return df_copy.drop(columns=list(to_drop))


def transcode_out(
    df: pd.DataFrame,
    tokens: Iterable[Token],
    recipient_public_key: bytes | None = None,
    private_key: bytes | None = None,
) -> pd.DataFrame:
    if not recipient_public_key:
        recipient_public_key = public_key_from_env()
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)
    load_pem_public_key(recipient_public_key)

    adapter = PandasAdapter()
    protocols = _bound_protocols(tokens, private_key, recipient_public_key)

    df_copy = df.copy()
    for token in tokens:
        df_copy[token.name] = protocols[token.protocol.factory_id].transcode_out(
            df_copy[token.name], adapter
        )
    return df_copy


def transcode_in(
    df: pd.DataFrame,
    tokens: Iterable[Token],
    private_key: bytes | None = None,
) -> pd.DataFrame:
    if not private_key:
        private_key = private_key_from_env()

    load_pem_private_key(private_key, None)

    adapter = PandasAdapter()
    protocols = _bound_protocols(tokens, private_key, public_key=None)
    
    df_copy = df.copy()
    for token in tokens:
        df_copy[token.name] = protocols[token.protocol.factory_id].transcode_in(
            df_copy[token.name], adapter
        )
    return df_copy
