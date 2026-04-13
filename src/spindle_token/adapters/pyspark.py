from typing import Any, Callable, Dict
from pyspark.sql import Column, DataFrame
from pyspark.sql.functions import (
    when,
    coalesce,
    soundex,
    regexp_replace,
    try_to_timestamp,
    lower,
    udf,
    lit,
    length,
    substring,
    upper,
    sha2,
    array,
    array_join,
    exists,
    isnull,
    to_binary,
    base64,
    col,
)
import jellyfish as j
import phonenumbers

from spindle_token.adapters.base import DataFrameAdapter

class PySparkAdapter(DataFrameAdapter):
    def normalize_text(self, column: Column) -> Column:
        from spindle_token._utils import normalize_text
        return normalize_text(column)

    def soundex(self, column: Column) -> Column:
        return soundex(column)

    def metaphone(self, column: Column) -> Column:
        from spindle_token._utils import metaphone
        return metaphone(column)
    
    def sha2(self, column: Column, num_bits: int) -> Column:
        return sha2(column, num_bits)

    def first_char(self, column: Column) -> Column:
        return substring(column, 1, 1)

    def regexp_replace(self, column: Column, pattern: str, replacement: str) -> Column:
        return regexp_replace(column, pattern, replacement)

    def to_e164(self, column: Column, default_region: str) -> Column:
        from spindle_token.opprl._common import _to_e164
        return _to_e164(column.cast("string"), lit(default_region))
    
    def remap(self, mapping: Dict[Any, Any], column: Column, default: Any | None = None) -> Column:
        from spindle_token._utils import remap
        return remap(mapping, column, default)

    def when(self, condition: Column, value: Any, otherwise: Any = None) -> Column:
        res = when(condition, value)
        if otherwise is not None:
            return res.otherwise(otherwise)
        return res

    def coalesce(self, *columns: Column) -> Column:
        return coalesce(*columns)

    def lower(self, column: Column) -> Column:
        from pyspark.sql.functions import lower
        return lower(column)

    def upper(self, column: Column) -> Column:
        from pyspark.sql.functions import upper
        return upper(column)

    def empty_to_null(self, column: Column) -> Column:
        from pyspark.sql.functions import when, lit
        return when(column == "", lit(None)).otherwise(column)

    def isnull(self, column: Column) -> Column:
        return column.isNull()

    def cast(self, column: Column, dtype: Any) -> Column:
        return column.cast(dtype)
        return column.isNull()

    def is_not_null(self, column: Column) -> Column:
        return column.isNotNull()

    def exists(self, array: Column, predicate: Callable[[Any], Any]) -> Column:
        return exists(array, predicate)

    def array_join(self, array: Column, delimiter: str) -> Column:
        return array_join(array, delimiter)

    def array(self, *columns: Column) -> Column:
        return array(*columns)

    def lit(self, value: Any) -> Column:
        return lit(value)
    
    def col(self, name: str) -> Column:
        return col(name)

    def to_binary(self, column: Column, encoding: str) -> Column:
        return to_binary(column, lit(encoding))

    def base64(self, column: Column) -> Column:
        from spindle_token._utils import base64_no_newline
        return base64_no_newline(column)
    
    def udf(self, func: Callable, return_type: Any) -> Column:
        return udf(func, returnType=return_type)

    def with_columns(self, df: DataFrame, new_columns: Dict[str, Any]) -> DataFrame:
        return df.withColumns(new_columns)

    def select(self, df: DataFrame, *columns: Any) -> DataFrame:
        return df.select(*columns)

    def drop(self, df: DataFrame, *columns: str) -> DataFrame:
        return df.drop(*columns)

    def get_schema(self, df: DataFrame) -> Any:
        return df.schema

    def to_date(self, column: Column, dtype: Any, format: str) -> Column:
        from pyspark.sql.types import DateType, TimestampType, TimestampNTZType, StringType
        if isinstance(dtype, (DateType, TimestampType, TimestampNTZType)):
            return column.cast(DateType())
        if isinstance(dtype, StringType):
            return try_to_timestamp(column, lit(format)).cast(DateType())
        raise Exception(
            f"Cannot normalize column of type {dtype} into a DateType column. Column: {column}."
        )

    def is_valid_ssn(self, ssn: Column) -> Column:
        return ~(
            (length(ssn) != lit(9))
            | (self.first_char(ssn) == "9")
            | (substring(ssn, 1, 3).isin("000", "666"))
            | (substring(ssn, 4, 2) == "00")
            | (substring(ssn, 6, 4) == "0000")
        )

    def get_column_type(self, df: DataFrame, column_name: str) -> Any:
        return df.schema[column_name].dataType
