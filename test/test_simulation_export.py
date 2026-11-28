import csv
import io

import pytest

from thermoforge.export.simulation_export import simulation_to_csv


def test_exports_time_and_temperature_with_units():
    result = simulation_to_csv(
        time_values=[0.0, 1.0, 2.0],
        value_columns={
            "temperature": [25.0, 30.0, 35.0],
        },
        time_column="time",
        time_unit="s",
        value_units={"temperature": "°C"},
    )

    rows = list(csv.reader(io.StringIO(result)))

    assert rows[0] == ["time (s)", "temperature (°C)"]
    assert rows[1] == ["0.0", "25.0"]
    assert rows[2] == ["1.0", "30.0"]
    assert rows[3] == ["2.0", "35.0"]


def test_exports_multiple_value_columns():
    result = simulation_to_csv(
        time_values=[0.0, 1.0],
        value_columns={
            "temperature": [25.0, 30.0],
            "heat_flux": [100.0, 90.0],
        },
        time_column="time",
        time_unit="s",
        value_units={
            "temperature": "°C",
            "heat_flux": "W/m²",
        },
    )

    rows = list(csv.reader(io.StringIO(result)))

    assert rows[0] == [
        "time (s)",
        "temperature (°C)",
        "heat_flux (W/m²)",
    ]
    assert rows[1] == ["0.0", "25.0", "100.0"]
    assert rows[2] == ["1.0", "30.0", "90.0"]


def test_rejects_empty_value_columns():
    with pytest.raises(ValueError, match="non-empty dictionary"):
        simulation_to_csv(
            time_values=[0.0],
            value_columns={},
        )


def test_rejects_columns_with_different_lengths():
    with pytest.raises(ValueError, match="expected 2"):
        simulation_to_csv(
            time_values=[0.0, 1.0],
            value_columns={"temperature": [25.0]},
        )


def test_rejects_non_finite_values():
    with pytest.raises(ValueError, match="invalid numeric value"):
        simulation_to_csv(
            time_values=[0.0, 1.0],
            value_columns={"temperature": [25.0, float("nan")]},
        )


def test_rejects_boolean_values():
    with pytest.raises(ValueError, match="invalid numeric value"):
        simulation_to_csv(
            time_values=[0.0, 1.0],
            value_columns={"temperature": [25.0, True]},
        )


def test_rejects_empty_time_data():
    with pytest.raises(ValueError, match="at least one row"):
        simulation_to_csv(
            time_values=[],
            value_columns={"temperature": []},
        )
