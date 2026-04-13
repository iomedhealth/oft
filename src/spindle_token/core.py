"""The core abstractions of spindle-token, including abstract base classes for extending functionality.

The spindle-token library provides base interfaces that cane be extended by users to define custom token
specifications to encrypt with existing versions of OPPRL cryptography protocols, or define entirely new
tokenization protocols.

Warning:
    Extending the base classes in this module to customize the tokenization behavior has no security or
    privacy guarantees. These abstractions -- like all OSS -- are "use at your own risk" and users should
    only use these advanced features if they understand them.

"""

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Generic, TypeVar, Any

from spindle_token.adapters.base import DataFrameAdapter

__all__ = ["PiiAttribute", "Token", "TokenProtocol", "TokenProtocolFactory"]


class PiiAttribute(ABC):
    """An attribute (aka column) of personally identifiable information (PII) to use when constructing tokens."""

    def __init__(self, attr_id: str):
        """Initializes the PiiAttribute with the given globally unique attribute ID."""
        self.attr_id = attr_id

    @abstractmethod
    def transform(self, column: Any, dtype: Any, adapter: DataFrameAdapter) -> Any:
        """Transforms the raw PII column into a normalized representation."""
        pass

    def derivatives(self) -> dict[str, "PiiAttribute"]:
        """A collection of PII attributes that can be derived from this PII attribute, including this PiiAttribute."""
        return {self.attr_id: self}

    def __repr__(self):
        return f"{type(self).__qualname__}({self.attr_id})"

    def __hash__(self):
        return self.__repr__().__hash__()


class TokenProtocol(ABC):
    """An abstract base class for a specific version of the OPPRL tokenization protocol."""

    @abstractmethod
    def tokenize(
        self,
        attribute_ids: list[str],
        adapter: DataFrameAdapter,
    ) -> Any:
        """Creates a Column expression for a single token."""
        ...

    @abstractmethod
    def transcode_out(self, token: Any, adapter: DataFrameAdapter) -> Any:
        """Transcodes the given token into an ephemeral token."""
        ...

    @abstractmethod
    def transcode_in(self, ephemeral_token: Any, adapter: DataFrameAdapter) -> Any:
        """Transcodes the given ephemeral token into a normal token."""
        ...


P = TypeVar("P", bound=TokenProtocol)


class TokenProtocolFactory(ABC, Generic[P]):
    """An abstract base class for factories that instantiate `TokenProtocol` implementations with user provided encryption keys."""

    def __init__(self, factory_id: str):
        """Initializes the `TokenProtocolFactory` with the given globally unique factory ID."""
        self.factory_id = factory_id

    def __repr__(self):
        return f"{type(self).__qualname__}({self.factory_id})"

    @abstractmethod
    def bind(self, private_key: bytes, recipient_public_key: bytes | None) -> P:
        """Creates an instance of the [TokenProtocol][spindle_token.core.TokenProtocol] with the user provided encryption keys."""
        ...


@dataclass(frozen=True)
class Token:
    """A specification of a token."""

    name: str
    protocol: TokenProtocolFactory
    attribute_ids: Iterable[str]
