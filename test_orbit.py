"""
test_orbit.py — automated tests.

These check our math against REAL, well-known satellites. If a future change
ever breaks a formula, these tests fail immediately and point to the problem.
We use Python's built-in 'unittest' library, so nothing extra to install.

Run them with:
    python test_orbit.py
"""

import unittest

from orbit import EARTH, Orbit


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
