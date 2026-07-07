# Parameter Boundaries

## Purpose

Describe the mock parameter set, units, and boundary interpretation used for deterministic case validation in the SST skill.

This reference explains what validate_parameters checks and how invalid cases are produced.

## When to read

Read this file when you need to:

- understand why a case is written to invalid_cases.csv;
- review parameter units for sweep config authoring;
- explain boundary semantics to users;
- decide which boundary values require engineer confirmation.

## Current Mock Parameter List

- vin_v
- load_kw
- switching_freq_hz
- phase_shift_deg
- dead_time_ns
- leakage_inductance_uh

## Parameter Units

- vin_v: V
- load_kw: kW
- switching_freq_hz: Hz
- phase_shift_deg: deg
- dead_time_ns: ns
- leakage_inductance_uh: uH

## Boundary Example (Mock)

Based on examples/parameter_bounds.yaml:

- vin_v: min 500, max 900
- load_kw: min 10, max 200
- switching_freq_hz: min 10000, max 100000
- phase_shift_deg: min 0, max 60
- dead_time_ns: min 50, max 500
- leakage_inductance_uh: min 5, max 100

Validation behavior:

- below min or above max marks the case invalid;
- invalid reason is recorded per case in invalid_cases.csv;
- invalid cases are excluded from mock simulation stage.

## Boundaries Requiring SST Engineer Confirmation

The following must be confirmed by SST engineers for real workflow adoption:

- acceptable operating voltage/load/frequency envelope;
- phase-shift and dead-time constraints under protection strategy;
- transformer and magnetic constraints represented by leakage_inductance_uh;
- thermal and current stress limits under realistic operating conditions.

## Limitation And Safety Note

- Mock parameter boundaries are workflow defaults only.
- Do not treat mock boundaries as real converter design boundaries.
- Final boundary ownership remains with SST engineering team and validated design documents.
