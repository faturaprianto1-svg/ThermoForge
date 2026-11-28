"""Utilities for exporting scientific simulation results."""

import csv
import io
import math
from collections.abc import Sequence


def simulation_to_csv(
    time_values: Sequence[float],
    value_columns: dict[str, Sequence[float]],
    *,
    time_column: str = "time_s",
    time_unit: str = "s",
    value_units: dict[str, str] | None = None,
) -> str:
    """
    Convert simulation data into CSV text.

    Column names include units to make exported data easier
    to interpret and reuse in engineering workflows.

    Example output:
        time (s),temperature (°C)
        0.0,25.0
        1.0,25.87

    Args:
        time_values: Time coordinates for each data point.
        value_columns: Mapping of output names to data sequences.
        time_column: Name of the time variable.
        time_unit: Unit used for the time variable.
        value_units: Optional units for output columns.

    Returns:
        CSV content as a string.

    Raises:
        ValueError: If columns are invalid, lengths differ,
            or values are not finite numeric values.
    """
    if not isinstance(time_column, str) or not time_column.strip():
        raise ValueError("time_column must be a non-empty string.")

    if not isinstance(time_unit, str) or not time_unit.strip():
        raise ValueError("time_unit must be a non-empty string.")

    if not isinstance(value_columns, dict) or not value_columns:
        raise ValueError("value_columns must be a non-empty dictionary.")

    if value_units is None:
        value_units = {}

    if not isinstance(value_units, dict):
        raise ValueError("value_units must be a dictionary.")

    columns = [(time_column, time_unit, time_values)]

    for name, values in value_columns.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Every value column must have a non-empty name.")

        unit = value_units.get(name, "")
        if not isinstance(unit, str):
            raise ValueError(f"Unit for column {name!r} must be a string.")

        columns.append((name, unit, values))

    headers = []
    normalized_columns = []

    for name, unit, values in columns:
        if isinstance(values, (str, bytes)) or not isinstance(
            values, Sequence
        ):
            raise ValueError(f"Column {name!r} must be a numeric sequence.")

        header = f"{name} ({unit})" if unit else name

        if header in headers:
            raise ValueError(f"Duplicate CSV column name: {header!r}")

        headers.append(header)

        normalized_values = []
        for index, value in enumerate(values):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(
                    f"Column {name!r} contains an invalid numeric "
                    f"value at index {index}."
                )

            normalized_values.append(value)

        normalized_columns.append(normalized_values)

    row_count = len(normalized_columns[0])

    if row_count == 0:
        raise ValueError("Simulation data must contain at least one row.")

    for header, values in zip(headers, normalized_columns):
        if len(values) != row_count:
            raise ValueError(
                f"Column {header!r} has {len(values)} rows; "
                f"expected {row_count}."
            )

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(zip(*normalized_columns))

    return buffer.getvalue()
