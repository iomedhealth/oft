from spindle_token.core import PiiAttribute
from spindle_token.adapters.base import DataFrameAdapter


class IdentityAttribute(PiiAttribute):
    """An implementation of [PiiAttribute][spindle_token.core.PiiAttribute] with no transformation (normalization) logic."""

    def transform(self, column: "Column", _: "DataType", adapter: "DataFrameAdapter") -> "Column":
        return column


class _InitialAttribute(PiiAttribute):
    def __init__(self, parent_id: str):
        super().__init__(f"{parent_id}.initial")

    def transform(
        self, column: "Column", dtype: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.first_char(column)


class _SoundexAttribute(PiiAttribute):
    def __init__(self, parent_id: str):
        super().__init__(f"{parent_id}.soundex")

    def transform(
        self, column: "Column", dtype: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.soundex(column)


class _MetaphoneAttribute(PiiAttribute):
    def __init__(self, parent_id: str):
        super().__init__(f"{parent_id}.metaphone")

    def transform(
        self, column: "Column", dtype: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.metaphone(column)


class NameAttribute(PiiAttribute):
    def transform(
        self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.normalize_text(adapter.regexp_replace(column, "[^a-zA-Z ]", ""))

    @property
    def initial(self) -> _InitialAttribute:
        return _InitialAttribute(self.attr_id)

    @property
    def soundex(self) -> _SoundexAttribute:
        return _SoundexAttribute(self.attr_id)

    @property
    def metaphone(self) -> _MetaphoneAttribute:
        return _MetaphoneAttribute(self.attr_id)

    def derivatives(self) -> dict[str, PiiAttribute]:
        attrs = super().derivatives()
        attrs.update(self.initial.derivatives())
        attrs.update(self.soundex.derivatives())
        attrs.update(self.metaphone.derivatives())
        return attrs


class GenderAttribute(PiiAttribute):
    _lookup = {
        "F": "F",
        "W": "F",
        "G": "F",
        "M": "M",
        "B": "M",
    }

    def transform(
        self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.coalesce(
            adapter.remap(
                self._lookup,
                adapter.first_char(adapter.normalize_text(column)),
            ),
            adapter.when(adapter.is_not_null(column), adapter.lit("O")),
        )


class DateAttribute(PiiAttribute):
    def __init__(self, attr_id: str, date_format: str):
        super().__init__(attr_id)
        self.date_format = date_format

    def transform(
        self, column: "Column", dtype: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.to_date(column, dtype, self.date_format)


class EmailAttribute(PiiAttribute):
    @property
    def sha2(self) -> "HashedEmail":
        return HashedEmail(self.attr_id + ".sha2", _already_hashed=False)

    def transform(
        self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"
    ) -> "Column":
        return adapter.empty_to_null(adapter.regexp_replace(adapter.lower(column), "\\s", ""))

    def derivatives(self):
        attrs = super().derivatives()
        attrs.update(self.sha2.derivatives())
        return attrs


class HashedEmail(PiiAttribute):
    """An implementation of PiiAttribute for SHA2 hashed email addresses."""

    def __init__(self, attr_id: str, _already_hashed: bool = True):
        super().__init__(attr_id)
        self._already_hashed = _already_hashed

    def transform(
        self, column: "Column", dtype: "DataType", adapter: "DataFrameAdapter"
    ):
        if not self._already_hashed:
            column = adapter.sha2(column, 256)
        return adapter.lower(column)


class PhoneNumberAttribute(PiiAttribute):
    """An implementation of PiiAttribute for US phone numbers."""

    def __init__(self, attr_id: str, default_region: str = "US"):
        super().__init__(attr_id)
        self.default_region = default_region

    def transform(self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"):
        return adapter.to_e164(column, self.default_region)


class SsnAttribute(PiiAttribute):
    """An implementation of PiiAttribute for US social security numbers."""

    def transform(self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"):
        column = adapter.regexp_replace(adapter.cast(column, "string"), r"\D", "")
        return adapter.when(adapter.is_valid_ssn(column), column)


class GroupNumberAttribute(PiiAttribute):
    """An implementation of PiiAttribute for health insurance "group number" associated with an employer or group plan."""

    def transform(self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"):
        return adapter.empty_to_null(adapter.regexp_replace(adapter.upper(column), "\\s", ""))


class MemberIdAttribute(PiiAttribute):
    """An implementation of PiiAttribute for health insurance "member ID" (aka subscriber ID) that uniquely identifies a covered member of a specific health plan."""

    def transform(self, column: "Column", _: "DataType", adapter: "DataFrameAdapter"):
        return adapter.empty_to_null(adapter.regexp_replace(adapter.upper(column), "\\s", ""))
