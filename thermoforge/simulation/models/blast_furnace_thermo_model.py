"""SimulationModel adapter wiring Blast Furnace equipment to NIST-JANAF reduction curves."""

from thermoforge.simulation.base import SimulationModel
from thermoforge.simulation.result import SimulationResult
from thermoforge.thermodynamics.reactions import compute_baur_glassner_curves


class BlastFurnaceReductionEquilibriumModel(SimulationModel):
    """Evaluate Fe-O-C indirect reduction & Boudouard equilibrium curves from NIST-JANAF."""

    @property
    def model_id(self) -> str:
        return "blast_furnace_reduction_equilibrium"

    @property
    def model_name(self) -> str:
        return "Blast Furnace Fe-O-C Equilibrium (NIST-JANAF SRD 13)"

    def run(self, **parameters: float) -> SimulationResult:
        t_min_k = float(parameters.get("t_min_k", 700.0))
        t_max_k = float(parameters.get("t_max_k", 1500.0))
        n_points = int(parameters.get("n_points", 41))
        total_c_gas_bar = float(parameters.get("total_c_gas_pressure_bar", 1.0))

        curves = compute_baur_glassner_curves(
            t_min_k=t_min_k,
            t_max_k=t_max_k,
            n_points=n_points,
            total_c_gas_pressure_bar=total_c_gas_bar,
        )

        return SimulationResult(
            simulation_id=self.model_id,
            model_name=self.model_name,
            outputs={
                "temperature_k": tuple(curves["temperature_k"]),
                "hematite_magnetite_co_pct": tuple(curves["hematite_magnetite_co_pct"]),
                "magnetite_wustite_co_pct": tuple(curves["magnetite_wustite_co_pct"]),
                "wustite_iron_co_pct": tuple(curves["wustite_iron_co_pct"]),
                "boudouard_co_pct": tuple(curves["boudouard_co_pct"]),
            },
            units={
                "temperature_k": "K",
                "hematite_magnetite_co_pct": "% CO/(CO+CO2)",
                "magnetite_wustite_co_pct": "% CO/(CO+CO2)",
                "wustite_iron_co_pct": "% CO/(CO+CO2)",
                "boudouard_co_pct": "% CO/(CO+CO2)",
            },
            metadata={
                "data_source": "NIST-JANAF Thermochemical Tables, 4th Ed. (SRD 13)",
                "assumption": "Pure condensed solids at unit activity; ideal gas mixture",
                "total_c_gas_pressure_bar": str(total_c_gas_bar),
                "limitation": "Equilibrium boundaries only; does not predict reactor kinetics or conversion.",
            },
        )
