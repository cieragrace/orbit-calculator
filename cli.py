"""
cli.py — the command-line interface (the part the user types into).

This file is the "glue": it reads what the user typed, asks the engine
(orbit.py) to do the math, and prints the answers nicely. It contains NO
physics of its own — that all lives in orbit.py.

Run it like:
    python cli.py --altitude 408
"""

import argparse

from orbit import EARTH, Orbit


def main():
    # argparse is Python's built-in tool for reading command-line options,
    # like the "--altitude 408" a user types after the program name.
    parser = argparse.ArgumentParser(
        description="Calculate the orbit of a satellite around Earth."
    )
    parser.add_argument(
        "--altitude",
        type=float,
        required=True,
        help="Altitude above Earth's surface, in kilometers (e.g. 408 for the ISS).",
    )
    args = parser.parse_args()

    # The user gives kilometers; the physics works in meters. Convert once.
    altitude_meters = args.altitude * 1000

    orbit = Orbit(planet=EARTH, altitude=altitude_meters)

    # Ask the engine for each result, converting to friendlier units to show.
    speed_km_s = orbit.velocity() / 1000
    period_minutes = orbit.period() / 60
    escape_km_s = orbit.escape_velocity() / 1000

    print(f"\nSatellite orbiting {EARTH.name} at {args.altitude:,.0f} km altitude")
    print("-" * 52)
    print(f"  Orbital speed   : {speed_km_s:7.2f} km/s")
    print(f"  Orbital period  : {period_minutes:7.1f} minutes")
    print(f"  Escape velocity : {escape_km_s:7.2f} km/s")
    print()


# This line means: only run main() when the file is executed directly
# (python cli.py), NOT when another file imports it.
if __name__ == "__main__":
    main()
