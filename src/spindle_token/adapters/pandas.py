from typing import Any, Callable, Dict
import pandas as pd
import jellyfish as j
import phonenumbers
import hashlib
import base64

from spindle_token.adapters.base import DataFrameAdapter

class PandasAdapter(DataFrameAdapter):
    def normalize_text(self, column: pd.Series) -> pd.Series:
        return column.str.upper().str.replace(r"\\s+", " ", regex=True).str.strip().replace("", pd.NA)

    def soundex(self, column: pd.Series) -> pd.Series:
        return column.apply(j.soundex)

    def metaphone(self, column: pd.Series) -> pd.Series:
        return column.apply(j.metaphone)

    def sha2(self, column: pd.Series, num_bits: int) -> pd.Series:
        def _sha2(value):
            if pd.isna(value):
                return None
            if num_bits == 256:
                return hashlib.sha256(str(value).encode()).hexdigest()
            elif num_bits == 512:
                return hashlib.sha512(str(value).encode()).hexdigest()
        return column.apply(_sha2)

    def first_char(self, column: pd.Series) -> pd.Series:
        return column.str[0]

    def regexp_replace(self, column: pd.Series, pattern: str, replacement: str) -> pd.Series:
        return column.str.replace(pattern, replacement, regex=True)

    def to_e164(self, column: pd.Series, default_region: str) -> pd.Series:
        def _to_e164(phone):
            if pd.isna(phone):
                return None
            try:
                return phonenumbers.format_number(
                    phonenumbers.parse(phone, default_region), phonenumbers.PhoneNumberFormat.E164
                )
            except phonenumbers.NumberParseException:
                return None
        return column.apply(_to_e164)
    
    def remap(self, mapping: Dict[Any, Any], col: pd.Series, default: Any | None = None) -> pd.Series:
        return col.map(mapping).fillna(default if default is not None else col)

    def when(self, condition: pd.Series, value: Any, otherwise: Any = None) -> pd.Series:
        if isinstance(value, pd.Series):
            res = value.where(condition)
        else:
            res = pd.Series(value, index=condition.index).where(condition)
        if otherwise is not None:
            if isinstance(otherwise, pd.Series):
                return res.fillna(otherwise)
            else:
                return res.fillna(pd.Series(otherwise, index=condition.index))
        return res

    def coalesce(self, *columns: pd.Series) -> pd.Series:
        result = columns[0]
        for col in columns[1:]:
            result = result.fillna(col)
        return result

    def lower(self, column: pd.Series) -> pd.Series:
        return column.str.lower()

    def upper(self, column: pd.Series) -> pd.Series:
        return column.str.upper()

    def empty_to_null(self, column: pd.Series) -> pd.Series:
        return column.replace("", pd.NA)

    def cast(self, column: pd.Series, dtype: Any) -> pd.Series:
        if dtype == "string":
            return column.astype(str)
        return column.astype(dtype)

    def isnull(self, column: Any) -> Any:
        if isinstance(column, pd.Series):
            return column.isnull()
        return pd.isnull(column)

    def is_not_null(self, column: pd.Series) -> pd.Series:
        return column.notnull()

    def exists(self, array: pd.Series, predicate: Callable[[Any], Any]) -> pd.Series:
        return array.apply(
            lambda arr: any(predicate(x) for x in arr) if isinstance(arr, list) else False
        )
    
    def array_join(self, array: pd.Series, delimiter: str) -> pd.Series:
        return array.apply(lambda x: delimiter.join(map(str, x)) if isinstance(x, list) else None)

    def array(self, *columns: pd.Series) -> pd.Series:
        return pd.Series(zip(*columns)).apply(list)

    def lit(self, value: Any) -> Any:
        return value
    
    def col(self, name: str) -> str:
        return name

    def to_binary(self, column: pd.Series, encoding: str) -> pd.Series:
        if encoding == "hex":
            return column.apply(lambda x: bytes.fromhex(x) if x else None)
        return column.str.encode(encoding)

    def base64(self, column: pd.Series) -> pd.Series:
        return column.apply(
            lambda x: base64.b64encode(x).decode().replace("\r\n", "")
            if isinstance(x, bytes)
            else None
        )
    
    def udf(self, func: Callable, return_type: Any) -> Callable:
        return func

    def with_columns(self, df: pd.DataFrame, new_columns: Dict[str, Any]) -> pd.DataFrame:
        return df.assign(**new_columns)

    def select(self, df: pd.DataFrame, *columns: Any) -> pd.DataFrame:
        return df[[c for c in columns if isinstance(c, str)]]

    def drop(self, df: pd.DataFrame, *columns: str) -> pd.DataFrame:
        return df.drop(columns=list(columns))

    def get_schema(self, df: pd.DataFrame) -> Any:
        return df.dtypes

    def to_date(self, column: pd.Series, dtype: Any, format: str) -> pd.Series:
        return pd.to_datetime(column, format=format, errors="coerce").dt.date

    def is_valid_ssn(self, ssn: pd.Series) -> pd.Series:
        return ~(
            (ssn.str.len() != 9)
            | (ssn.str[0] == "9")
            | (ssn.str[0:3].isin(["000", "666"]))
            | (ssn.str[3:5] == "00")
            | (ssn.str[5:9] == "0000")
        )

    def get_column_type(self, df: pd.DataFrame, column_name: str) -> Any:
        return df.dtypes[column_name]
