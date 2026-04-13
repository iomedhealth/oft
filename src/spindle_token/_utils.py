def attr_id_to_col_name(attr_id: str) -> str:
    """A string of an PiiAttribute ID that is safe to be used as an intermediate column name."""
    return "_" + attr_id.lower().replace(".", "_")
