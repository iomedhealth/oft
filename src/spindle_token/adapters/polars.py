from typing import Any, Callable, Dict
import polars as pl
import jellyfish as j
import phonenumbers
import hashlib
import base64

from spindle_token.adapters.base import DataFrameAdapter

class PolarsAdapter(DataFrameAdapter):
    def normalize_text(self, column: pl.Expr) -> pl.Expr:
        return column.str.to_uppercase().str.replace_all(r"\\s+", " ").str.strip_chars().str.replace("^$", None)

    def soundex(self, column: pl.Expr) -> pl.Expr:
        return column.map_elements(j.soundex, return_dtype=pl.Utf8)

    def metaphone(self, column: pl.Expr) -> pl.Expr:
        return column.map_elements(j.metaphone, return_dtype=pl.Utf8)

    def sha2(self, column: pl.Expr, num_bits: int) -> pl.Expr:
        if num_bits == 256:
            return column.map_elements(lambda x: hashlib.sha256(x.encode()).hexdigest() if x is not None else None, return_dtype=pl.Utf8)
        elif num_bits == 512:
            return column.map_elements(lambda x: hashlib.sha512(x.encode()).hexdigest() if x is not None else None, return_dtype=pl.Utf8)
        raise NotImplementedError(f"sha2 for {num_bits} bits not implemented in Polars")

    def first_char(self, column: pl.Expr) -> pl.Expr:
        return column.str.slice(0, 1)

    def regexp_replace(self, column: pl.Expr, pattern: str, replacement: str) -> pl.Expr:
        return column.str.replace_all(pattern, replacement)

    def to_e164(self, column: pl.Expr, default_region: str) -> pl.Expr:
        def _to_e164(phone: str) -> str | None:
            if phone is None:
                return None
            try:
                return phonenumbers.format_number(
                    phonenumbers.parse(phone, default_region), phonenumbers.PhoneNumberFormat.E164
                )
            except phonenumbers.NumberParseException:
                return None
        return column.map_elements(_to_e164, return_dtype=pl.Utf8)
    
    def remap(self, mapping: Dict[Any, Any], col: pl.Expr, default: Any | None = None) -> pl.Expr:
        return col.replace_strict(mapping, default=default if default is not None else col)

    def when(self, condition: pl.Expr, value: Any, otherwise: Any = None) -> pl.Expr:
        res = pl.when(condition).then(value)
        if otherwise is not None:
            return res.otherwise(otherwise)
        return res

    def coalesce(self, *columns: pl.Expr) -> pl.Expr:
        return pl.coalesce(columns)

    def lower(self, column: pl.Expr) -> pl.Expr:
        return column.str.to_lowercase()

    def upper(self, column: pl.Expr) -> pl.Expr:
        return column.str.to_uppercase()

    def empty_to_null(self, column: pl.Expr) -> pl.Expr:
        return pl.when(column == "").then(None).otherwise(column)

    def cast(self, column: pl.Expr, dtype: Any) -> pl.Expr:
        if dtype == "string":
            return column.cast(pl.Utf8)
        return column.cast(dtype)

    def isnull(self, column: pl.Expr) -> pl.Expr:
        return column.is_null()

    def is_not_null(self, column: pl.Expr) -> pl.Expr:
        return column.is_not_null()

    def exists(self, array: pl.Expr, predicate: Callable[[Any], Any]) -> pl.Expr:
        return array.list.eval(predicate(pl.element())).list.any()
    
    def array_join(self, array: pl.Expr, delimiter: str) -> pl.Expr:
        return array.list.join(delimiter)

    def array(self, *columns: pl.Expr) -> pl.Expr:
        return pl.concat_list(columns)

    def lit(self, value: Any) -> pl.Expr:
        return pl.lit(value)

    def col(self, name: str) -> pl.Expr:
        return pl.col(name)

    def to_binary(self, column: pl.Expr, encoding: str) -> pl.Expr:
        if encoding == 'hex':
            return column.str.decode('hex')
        elif encoding == 'base64':
            return column.str.decode('base64')
        else:
            raise NotImplementedError(f"Encoding {encoding} not supported for polars")

    def base64(self, column: pl.Expr) -> pl.Expr:
        return column.map_elements(lambda x: base64.b64encode(x).decode() if isinstance(x, bytes) else None, return_dtype=pl.Utf8)

    def udf(self, func: Callable, return_type: Any) -> Callable:
        if return_type == "binary":
            pl_type = pl.Binary
        elif return_type == "string":
            pl_type = pl.Utf8
        else:
            pl_type = pl.Utf8
        return lambda expr: expr.map_elements(func, return_dtype=pl_type)

    def with_columns(self, df: pl.DataFrame, new_columns: Dict[str, Any]) -> pl.DataFrame:
        return df.with_columns(**new_columns)

    def select(self, df: pl.DataFrame, *columns: Any) -> pl.DataFrame:
        return df.select(*columns)

    def drop(self, df: pl.DataFrame, *columns: str) -> pl.DataFrame:
        return df.drop(list(columns))

    def get_schema(self, df: pl.DataFrame) -> Any:
        return df.schema

    def to_date(self, column: pl.Expr, dtype: Any, format: str) -> pl.Expr:
        if dtype in (pl.Date, pl.Datetime):
            return column.cast(pl.Date)
        elif dtype == pl.Utf8 or dtype == pl.String:
            return column.str.to_date(format, strict=False)
        raise Exception(
            f"Cannot normalize column of type {dtype} into a DateType column. Column: {column}."
        )

    def is_valid_ssn(self, ssn: pl.Expr) -> pl.Expr:
        return ~(
            (ssn.str.len_chars() != 9)
            | (ssn.str.slice(0, 1) == "9")
            | (ssn.str.slice(0, 3).is_in(["000", "666"]))
            | (ssn.str.slice(3, 2) == "00")
            | (ssn.str.slice(5, 4) == "0000")
        )

    def get_column_type(self, df: pl.DataFrame, column_name: str) -> Any:
        return df.schema[column_name]
