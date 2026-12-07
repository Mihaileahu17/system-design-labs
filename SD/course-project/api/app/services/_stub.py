def stub(operation_id: str) -> NotImplementedError:
    """Every service method raises this in section 5; it is served as 501 not_implemented."""
    return NotImplementedError(f"{operation_id} is a section 5 stub")
