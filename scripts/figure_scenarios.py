"""Reproducible stress test and deterministic feasibility inputs for Figures B and C."""

from pathlib import Path
import csv

import numpy as np


SITE_CAPACITY = Path(__file__).resolve().parents[1] / "data" / "figure_launch_capacity.csv"
PAYLOAD = 125
TARGET_TONNES = 100_000_000
SAMPLE_SIZE = 1_000
SEED = 20261208
DAYS_PER_MONTH = 30
LOSS_PROBABILITY = 0.001
GROUNDING_DAYS = 14
POLICIES = ("local", "common_mode")
GROUND_FLIGHT_USD = 150_000_000
APEX_FLIGHT_USD = 52_500_000
LIFT_USD_PER_TONNE = 60_000
SITE_START_USD = 200_000_000
SITE_MONTH_USD = 5_000_000 / 12
APEX_ANNUAL_SLOTS = 3 * 1_432

# Figure C keeps the paper's 50-year elevator manifest and the 75% caps fixed.
LIFT_TONNES = 26_760_250
APEX_FLIGHTS = 214_083
GROUND_REQUIRED = (TARGET_TONNES - LIFT_TONNES + PAYLOAD - 1) // PAYLOAD
GHG_CAP = 0.75 * 2_250_892_709  # t CO2e, cumulative
BLACK_CARBON_CAP = 0.75 * 154_565.1  # t, per year
GROUND_GHG = 1_416.404  # t CO2e per ground attempt
APEX_GHG = 75.125  # t CO2e per apex attempt
LIFT_KWH_PER_TONNE = 150_000


def launch_capacity():
    with SITE_CAPACITY.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    nominal = np.array([int(row["nominal_slots_per_year"]) for row in rows])
    ramp = np.array([int(row["ramp_slots_per_year"]) for row in rows])
    if len({row["site"] for row in rows}) != len(rows) or len(rows) != 10:
        raise ValueError("Expected one capacity row for each of the ten ground sites")
    if nominal.sum() != 12_775 or ramp.sum() != 2_360:
        raise ValueError("Ground launch capacities do not match the paper scenarios")
    return nominal, ramp


def daily_slots(annual_slots):
    days = np.arange(12 * DAYS_PER_MONTH + 1)
    return np.diff(days[:, None] * np.atleast_1d(annual_slots) // days[-1], axis=0)


def simulate_grounding():
    """Pair policies on potential date/site failures, conditioning on healthy lift."""
    rng = np.random.default_rng(SEED)
    nominal, _ = launch_capacity()
    ground_slots = daily_slots(nominal)
    apex_slots = daily_slots(APEX_ANNUAL_SLOTS).ravel()
    year_days = len(ground_slots)
    shape = (len(POLICIES), SAMPLE_SIZE)
    site_shape = (*shape, len(nominal))
    next_open = np.zeros(site_shape, dtype=int)
    used_in_month = np.zeros(site_shape, dtype=bool)
    ground_attempts = np.zeros(shape, dtype=int)
    used_site_months = np.zeros(shape, dtype=int)
    cargo = np.zeros(shape, dtype=np.int64)
    apex_attempts = np.zeros(shape, dtype=int)
    completion_day = np.zeros(shape, dtype=int)

    # Direct and apex rocket trips both take 30 days. A common arrival lag lets
    # us track successful departures and add the arrival lag at completion.
    horizon = 3_600 * DAYS_PER_MONTH
    for day in range(horizon - DAYS_PER_MONTH):
        active = completion_day == 0
        if not active.any():
            break
        capacity = ground_slots[day % year_days]
        failures = rng.binomial(capacity, LOSS_PROBABILITY, size=(SAMPLE_SIZE, len(nominal)))
        open_site = active[..., None] & (day >= next_open)
        attempts = open_site * capacity
        failed = open_site * failures
        used_in_month |= attempts > 0
        ground_attempts += attempts.sum(axis=2)
        apex_today = apex_slots[(day - DAYS_PER_MONTH) % year_days] if day >= DAYS_PER_MONTH else 0
        apex_attempts += active * apex_today
        cargo += (attempts.sum(axis=2) - failed.sum(axis=2) + active * apex_today) * PAYLOAD

        # All attempts scheduled on the incident day take place. A closure
        # cancels the next 14 days, locally or across the full ground fleet.
        reopen = day + GROUNDING_DAYS + 1
        np.copyto(next_open[0], reopen, where=failed[0] > 0)
        np.copyto(next_open[1], reopen, where=(failed[1] > 0).any(axis=1, keepdims=True))

        finished = active & (cargo >= TARGET_TONNES)
        completion_day[finished] = day + DAYS_PER_MONTH + 1
        if (day + 1) % DAYS_PER_MONTH == 0:
            used_site_months += used_in_month.sum(axis=2)
            used_in_month.fill(False)

    if (completion_day == 0).any():
        raise ValueError("Censored paths require an explicit survival-analysis treatment")
    used_site_months += used_in_month.sum(axis=2)
    cost = (ground_attempts * GROUND_FLIGHT_USD
            + apex_attempts * (APEX_FLIGHT_USD + PAYLOAD * LIFT_USD_PER_TONNE)
            + len(nominal) * SITE_START_USD + used_site_months * SITE_MONTH_USD)
    months = (completion_day + DAYS_PER_MONTH - 1) // DAYS_PER_MONTH
    return months, cost / 1e12


def write_paths(path, months, costs):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("scenario", "paired_path", "completion_month", "cost_trillion_2024_usd"))
        for scenario, times, totals in zip(POLICIES, months, costs):
            for index, (month, cost) in enumerate(zip(times, totals), 1):
                writer.writerow((scenario, index, month, f"{cost:.9f}"))


def available_years(ramp_years):
    nominal, ramp = launch_capacity()
    slots = np.full(50, nominal.sum())
    slots[:ramp_years] = ramp.sum()
    # December 2099 attempts arrive in January 2100, after month 600.
    slots[-1] = (nominal * 11 // 12).sum()
    return slots


def emission_limits(ramp_years):
    annual_slots = available_years(ramp_years)
    if annual_slots.sum() < GROUND_REQUIRED:
        raise ValueError("This ramp cannot deliver 100 Mt even before applying emissions caps")
    # Find the smallest uniform integer annual launch cap allowing delivery.
    low, high = 1, int(annual_slots.max())
    while low < high:
        middle = (low + high) // 2
        if np.minimum(annual_slots, middle).sum() >= GROUND_REQUIRED:
            high = middle
        else:
            low = middle + 1
    grid_limit = ((GHG_CAP - APEX_FLIGHTS * APEX_GHG - GROUND_REQUIRED * GROUND_GHG)
                  / (LIFT_TONNES * LIFT_KWH_PER_TONNE * 1e-6))
    return grid_limit, BLACK_CARBON_CAP / low
