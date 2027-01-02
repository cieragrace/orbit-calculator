"""
test_orbit.py — automated tests.

These check our math against REAL, well-known satellites. If a future change
ever breaks a formula, these tests fail immediately and point to the problem.
We use Python's built-in 'unittest' library, so nothing extra to install.

Run them with:
    python test_orbit.py
"""

import math
import unittest

from orbit import EARTH, MOON, MARS, Orbit


class TestOrbit(unittest.TestCase):
    """A group of related tests. Each method starting with 'test_' is one check."""

    def test_iss_orbital_speed(self):
        """The ISS orbits ~408 km up and really travels about 7.66 km/s."""
        iss = Orbit(EARTH, altitude=408_000)            # 408 km, in meters
        speed_km_s = iss.velocity() / 1000
        # assertAlmostEqual passes if the two numbers are within 'delta'.
        self.assertAlmostEqual(speed_km_s, 7.66, delta=0.05)

    def test_iss_orbital_period(self):
        """The ISS really circles the Earth in about 92-93 minutes."""
        iss = Orbit(EARTH, altitude=408_000)
        period_minutes = iss.period() / 60
        self.assertAlmostEqual(period_minutes, 92.6, delta=1.0)

    def test_geostationary_period_is_one_day(self):
        """A satellite ~35,786 km up takes ~24 hours — which is why a TV dish
        can point at one fixed spot in the sky and never move."""
        geo = Orbit(EARTH, altitude=35_786_000)
        period_hours = geo.period() / 3600
        self.assertAlmostEqual(period_hours, 23.93, delta=0.1)  # a sidereal day

    def test_escape_velocity_at_surface(self):
        """Right at Earth's surface, escape velocity is the famous ~11.2 km/s."""
        surface = Orbit(EARTH, altitude=0)
        escape_km_s = surface.escape_velocity() / 1000
        self.assertAlmostEqual(escape_km_s, 11.2, delta=0.1)

    def test_hohmann_leo_to_geo(self):
        """LEO to GEO Hohmann transfer: total Δv ≈ 3.9 km/s."""
        leo = Orbit(EARTH, altitude=400_000)
        result = leo.hohmann_delta_v(35_786_000)
        # Known: ~3.9 km/s total, ~5.3 hours flight time
        self.assertAlmostEqual(result["dv_total"] / 1000, 3.9, delta=0.3)
        self.assertAlmostEqual(result["time_of_flight"] / 3600, 5.3, delta=0.5)
        self.assertAlmostEqual(
            result["dv_total"], result["dv_first"] + result["dv_second"], delta=1.0
        )

    def test_hohmann_same_orbit_zero_dv(self):
        """Transferring to the same altitude requires zero delta-v."""
        iss = Orbit(EARTH, altitude=408_000)
        result = iss.hohmann_delta_v(408_000)
        self.assertAlmostEqual(result["dv_total"], 0.0, delta=1.0)
        self.assertAlmostEqual(result["dv_first"], 0.0, delta=1.0)
        self.assertAlmostEqual(result["dv_second"], 0.0, delta=1.0)

    def test_moon_orbital_speed(self):
        """Low lunar orbit speed is about 1.6 km/s."""
        llo = Orbit(MOON, altitude=100_000)
        speed_km_s = llo.velocity() / 1000
        self.assertAlmostEqual(speed_km_s, 1.6, delta=0.2)

    def test_mars_escape_velocity(self):
        """Escape velocity from Mars' surface is about 5.0 km/s."""
        surface = Orbit(MARS, altitude=0)
        escape_km_s = surface.escape_velocity() / 1000
        self.assertAlmostEqual(escape_km_s, 5.0, delta=0.3)

    def test_orbital_elements_round_trip(self):
        """state -> elements -> state should round-trip within tolerance."""
        iss_pos = (6771000.0, 0.0, 0.0)
        iss_vel = (0.0, 7670.0, 0.0)
        iss = Orbit(EARTH, altitude=408000)
        elems = iss.orbital_elements(iss_pos, iss_vel)
        # Semi-major axis should be close to the radius for near-circular orbit
        self.assertAlmostEqual(elems["a"], 6771000.0, delta=10000.0)
        self.assertAlmostEqual(elems["e"], 0.0, delta=0.01)
        # Round trip: elements -> state should give back similar position
        pos2, vel2 = iss.elements_to_state(
            elems["a"], elems["e"], elems["i"], elems["raan"], elems["argp"], elems["nu"]
        )
        r2 = math.sqrt(sum(c * c for c in pos2))
        self.assertAlmostEqual(r2, 6771000.0, delta=50000.0)

    def test_orbital_elements_circular_equatorial(self):
        """Circular equatorial orbit: e=0, i=0, raan=0, argp=0."""
        r = 7000000.0
        v = math.sqrt(3.986e14 / r)
        pos = (r, 0.0, 0.0)
        vel = (0.0, v, 0.0)
        iss = Orbit(EARTH, altitude=0)
        elems = iss.orbital_elements(pos, vel)
        self.assertAlmostEqual(elems["e"], 0.0, delta=1e-3)
        self.assertAlmostEqual(elems["i"], 0.0, delta=0.1)
        self.assertAlmostEqual(elems["raan"], 0.0, delta=0.1)
        self.assertAlmostEqual(elems["argp"], 0.0, delta=0.1)

    def test_elements_to_state_known(self):
        """elements_to_state with known elements gives expected position."""
        iss = Orbit(EARTH, altitude=0)
        pos, vel = iss.elements_to_state(
            7000000.0, 0.0, 0.0, 0.0, 0.0, 0.0
        )
        # At nu=0, position should be at periapsis along +x
        self.assertAlmostEqual(pos[0], 7000000.0, delta=100.0)
        self.assertAlmostEqual(pos[1], 0.0, delta=100.0)
        self.assertAlmostEqual(pos[2], 0.0, delta=100.0)
        # Velocity should be in +y direction (circular orbit)
        self.assertAlmostEqual(vel[0], 0.0, delta=10.0)
        self.assertAlmostEqual(vel[1], math.sqrt(3.986e14 / 7000000.0), delta=10.0)
        self.assertAlmostEqual(vel[2], 0.0, delta=10.0)

    def test_j2_perturbation_equatorial(self):
        """At equator (z=0), J2 perturbation has no z-component."""
        iss = Orbit(EARTH, altitude=408000)
        pos = (6771000.0, 0.0, 0.0)
        vel = (0.0, 7670.0, 0.0)
        ax, ay, az = iss.j2_perturbation(pos, vel)
        # At equator, az should be non-zero (J2 pulls toward equator)
        self.assertAlmostEqual(az, 0.0, delta=1e-6)
        # ax should be non-zero (J2 reduces effective gravity)
        self.assertNotEqual(ax, 0.0)

    def test_j2_perturbation_pole(self):
        """At pole (x=y=0), J2 perturbation is purely vertical."""
        iss = Orbit(EARTH, altitude=408000)
        pos = (0.0, 0.0, 6771000.0)
        vel = (7670.0, 0.0, 0.0)
        ax, ay, az = iss.j2_perturbation(pos, vel)
        self.assertAlmostEqual(ax, 0.0, delta=1e-6)
        self.assertAlmostEqual(ay, 0.0, delta=1e-6)
        # At pole, J2 creates outward acceleration
        self.assertNotEqual(az, 0.0)

    def test_propagate_with_j2(self):
        """propagate_with_j2 should return a list of states."""
        iss = Orbit(EARTH, altitude=408000)
        pos = (6771000.0, 0.0, 0.0)
        vel = (0.0, 7670.0, 0.0)
        states = iss.propagate_with_j2(pos, vel, dt=60.0, steps=5)
        self.assertEqual(len(states), 6)  # initial + 5 steps
        # Each state should be a tuple of (position, velocity)
        for pos_v, vel_v in states:
            self.assertEqual(len(pos_v), 3)
            self.assertEqual(len(vel_v), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
