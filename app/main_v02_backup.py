import streamlit as st

from thermoforge.core.units import UNITS, UnitConversionError, convert
from thermoforge.calculators.ideal_gas import (
    IdealGasError,
    calculate_amount,
    calculate_pressure,
    calculate_temperature,
    calculate_volume,
)


st.set_page_config(
    page_title="ThermoForge",
    page_icon="⚙️",
    layout="wide",
)

st.title("⚙️ ThermoForge")
st.caption("Engineering Thermodynamics & Scientific Calculations")

st.markdown("---")

unit_tab, gas_tab = st.tabs(
    ["Unit Converter", "Ideal Gas Law"]
)


# ============================================================
# TAB 1: UNIT CONVERTER
# ============================================================

with unit_tab:
    st.header("Unit Converter")

    st.write(
        "Convert engineering units with dimension-aware validation."
    )

    dimensions = sorted(
        {unit.dimension for unit in UNITS.values()}
    )

    dimension_labels = {
        "length": "Length",
        "mass": "Mass",
        "time": "Time",
        "pressure": "Pressure",
        "energy": "Energy",
        "power": "Power",
        "temperature": "Temperature",
    }

    selected_dimension = st.selectbox(
        "Physical quantity",
        dimensions,
        format_func=lambda item: dimension_labels.get(
            item, item.title()
        ),
        key="unit_dimension",
    )

    available_units = [
        symbol
        for symbol, unit in UNITS.items()
        if unit.dimension == selected_dimension
    ]

    col1, col2 = st.columns(2)

    with col1:
        value = st.number_input(
            "Value",
            value=1.0,
            format="%.8g",
            key="unit_value",
        )

        from_unit = st.selectbox(
            "From",
            available_units,
            index=0,
            key="unit_from",
        )

    with col2:
        default_target = min(1, len(available_units) - 1)

        to_unit = st.selectbox(
            "To",
            available_units,
            index=default_target,
            key="unit_to",
        )

    if st.button("Convert", type="primary", key="convert_button"):
        try:
            result = convert(value, from_unit, to_unit)

            st.success("Conversion completed successfully.")

            st.metric(
                label="Result",
                value=f"{result:.10g} {to_unit}",
            )

            st.code(
                f"{value:.10g} {from_unit} = "
                f"{result:.10g} {to_unit}"
            )

        except (UnitConversionError, TypeError, ValueError) as exc:
            st.error(f"Conversion error: {exc}")


# ============================================================
# TAB 2: IDEAL GAS LAW CALCULATOR
# ============================================================

with gas_tab:
    st.header("Ideal Gas Law Calculator")

    st.latex(r"PV = nRT")

    st.write(
        "Calculate one unknown variable using the ideal gas law. "
        "All inputs use SI units."
    )

    st.info(
        "Assumption: the gas behaves ideally. "
        "Use absolute pressure in Pa and absolute temperature in K."
    )

    target = st.selectbox(
        "Calculate",
        ["Pressure", "Volume", "Temperature", "Amount of substance"],
        key="gas_target",
    )

    st.markdown("#### Enter the known variables")

    if target == "Pressure":
        col1, col2, col3 = st.columns(3)

        with col1:
            amount = st.number_input(
                "Amount of substance (mol)",
                min_value=0.0,
                value=1.0,
                key="pressure_amount",
            )

        with col2:
            temperature = st.number_input(
                "Temperature (K)",
                min_value=0.0,
                value=273.15,
                key="pressure_temperature",
            )

        with col3:
            volume = st.number_input(
                "Volume (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="pressure_volume",
            )

        if st.button(
            "Calculate Pressure",
            type="primary",
            key="calculate_pressure_button",
        ):
            try:
                result = calculate_pressure(
                    amount_mol=amount,
                    temperature_k=temperature,
                    volume_m3=volume,
                )

                st.success("Calculation completed.")

                st.metric("Absolute Pressure", f"{result:.8g} Pa")
                st.write(f"Equivalent: {result / 1000:.8g} kPa")
                st.latex(r"P = \frac{nRT}{V}")

            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Volume":
        col1, col2, col3 = st.columns(3)

        with col1:
            amount = st.number_input(
                "Amount of substance (mol)",
                min_value=0.0,
                value=1.0,
                key="volume_amount",
            )

        with col2:
            temperature = st.number_input(
                "Temperature (K)",
                min_value=0.0,
                value=273.15,
                key="volume_temperature",
            )

        with col3:
            pressure = st.number_input(
                "Absolute pressure (Pa)",
                min_value=0.0,
                value=101325.0,
                key="volume_pressure",
            )

        if st.button(
            "Calculate Volume",
            type="primary",
            key="calculate_volume_button",
        ):
            try:
                result = calculate_volume(
                    amount_mol=amount,
                    temperature_k=temperature,
                    pressure_pa=pressure,
                )

                st.success("Calculation completed.")

                st.metric("Volume", f"{result:.8g} m³")
                st.write(f"Equivalent: {result * 1000:.8g} L")
                st.latex(r"V = \frac{nRT}{P}")

            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Temperature":
        col1, col2, col3 = st.columns(3)

        with col1:
            pressure = st.number_input(
                "Absolute pressure (Pa)",
                min_value=0.0,
                value=101325.0,
                key="temperature_pressure",
            )

        with col2:
            volume = st.number_input(
                "Volume (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="temperature_volume",
            )

        with col3:
            amount = st.number_input(
                "Amount of substance (mol)",
                min_value=0.0,
                value=1.0,
                key="temperature_amount",
            )

        if st.button(
            "Calculate Temperature",
            type="primary",
            key="calculate_temperature_button",
        ):
            try:
                result = calculate_temperature(
                    pressure_pa=pressure,
                    volume_m3=volume,
                    amount_mol=amount,
                )

                st.success("Calculation completed.")

                st.metric("Absolute Temperature", f"{result:.8g} K")
                st.write(f"Equivalent: {result - 273.15:.8g} °C")
                st.latex(r"T = \frac{PV}{nR}")

            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Amount of substance":
        col1, col2, col3 = st.columns(3)

        with col1:
            pressure = st.number_input(
                "Absolute pressure (Pa)",
                min_value=0.0,
                value=101325.0,
                key="amount_pressure",
            )

        with col2:
            volume = st.number_input(
                "Volume (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="amount_volume",
            )

        with col3:
            temperature = st.number_input(
                "Temperature (K)",
                min_value=0.0,
                value=273.15,
                key="amount_temperature",
            )

        if st.button(
            "Calculate Amount",
            type="primary",
            key="calculate_amount_button",
        ):
            try:
                result = calculate_amount(
                    pressure_pa=pressure,
                    volume_m3=volume,
                    temperature_k=temperature,
                )

                st.success("Calculation completed.")

                st.metric("Amount of Substance", f"{result:.8g} mol")
                st.latex(r"n = \frac{PV}{RT}")

            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")


st.markdown("---")

st.caption(
    "ThermoForge 0.2 | Engineering thermodynamics calculations"
)