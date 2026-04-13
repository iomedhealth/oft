from abc import ABC, abstractmethod
from typing import Any, Callable, Dict

class DataFrameAdapter(ABC):
    @abstractmethod
    def normalize_text(self, column: Any) -> Any:
        ...

    @abstractmethod
    def soundex(self, column: Any) -> Any:
        ...

    @abstractmethod
    def metaphone(self, column: Any) -> Any:
        ...
    
    @abstractmethod
    def sha2(self, column: Any, num_bits: int) -> Any:
        ...

    @abstractmethod
    def first_char(self, column: Any) -> Any:
        ...

    @abstractmethod
    def regexp_replace(self, column: Any, pattern: str, replacement: str) -> Any:
        ...

    @abstractmethod
    def to_e164(self, column: Any, default_region: str) -> Any:
        ...

    @abstractmethod
    def remap(self, mapping: Dict[Any, Any], col: Any, default: Any | None = None) -> Any:
        ...

    @abstractmethod
    def when(self, condition: Any, value: Any, otherwise: Any = None) -> Any:
        ...

    @abstractmethod
    def coalesce(self, *columns: Any) -> Any:
        ...

    @abstractmethod
    def lower(self, column: Any) -> Any:
        ...

    @abstractmethod
    def upper(self, column: Any) -> Any:
        ...

    @abstractmethod
    def empty_to_null(self, column: Any) -> Any:
        ...

    @abstractmethod
    def cast(self, column: Any, dtype: Any) -> Any:
        ...
        ...

    @abstractmethod
    def is_not_null(self, column: Any) -> Any:
        ...

    @abstractmethod
    def exists(self, array: Any, predicate: Callable[[Any], Any]) -> Any:
        ...

    @abstractmethod
    def array_join(self, array: Any, delimiter: str) -> Any:
        ...
    
    @abstractmethod
    def array(self, *columns: Any) -> Any:
        ...

    @abstractmethod
    def lit(self, value: Any) -> Any:
        ...

    @abstractmethod
    def col(self, name: str) -> Any:
        ...

    @abstractmethod
    def to_binary(self, column: Any, encoding: str) -> Any:
        ...
    
    @abstractmethod
    def base64(self, column: Any) -> Any:
        ...

    @abstractmethod
    def udf(self, func: Callable, return_type: Any) -> Any:
        ...

    @abstractmethod
    def with_columns(self, df: Any, new_columns: Dict[str, Any]) -> Any:
        ...

    @abstractmethod
    def select(self, df: Any, *columns: Any) -> Any:
        ...

    @abstractmethod
    def drop(self, df: Any, *columns: str) -> Any:
        ...

    @abstractmethod
    def get_schema(self, df: Any) -> Any:
        ...
    
    @abstractmethod
    def to_date(self, column: Any, dtype: Any, format: str) -> Any:
        ...

    @abstractmethod
    def is_valid_ssn(self, column: Any) -> Any:
        ...

    @abstractmethod
    def get_column_type(self, df: Any, column_name: str) -> Any:
        ...
