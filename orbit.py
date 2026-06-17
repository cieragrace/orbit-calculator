"""
orbit.py — the "engine" of the Orbital Mechanics Calculator.

This file does the actual physics. It knows NOTHING about the command line or
how results get displayed — its only job is to model orbits and do the math.

Keeping the physics (this file) separate from the user interface (cli.py) is
called "separation of concerns." It's why the same engine can be reused by the
command line, by the test suite, or by anything else we build later.
"""

import math


class Planet:
    """A planet (or moon, or any body that something can orbit).

    We store the two physical facts an orbit calculation needs:
      - mass   : how heavy the planet is, in kilograms
      - radius : the planet's radius in meters (center to surface)
    """

    # The gravitational constant G — a fixed number from physics that is the
    # same everywhere in the universe. Units: m^3 / (kg * s^2).
    GRAVITATIONAL_CONSTANT = 6.674e-11

    def __init__(self, name, mass, radius):
        # __init__ runs when we create a Planet. It saves the values onto
        # "self" so the rest of the class can use them.
        self.name = name
        self.mass = mass
        self.radius = radius

    @property
    def mu(self):
        """The 'standard gravitational parameter' (the Greek letter mu, μ).

        Nearly every orbit formula uses G * mass together, so we calculate it
        once here and reuse it everywhere.  μ = G * mass
        """
        return self.GRAVITATIONAL_CONSTANT * self.mass


# A ready-made Earth, so the user never has to look these numbers up.
EARTH = Planet(name="Earth", mass=5.972e24, radius=6.371e6)


class Orbit:
    """A circular orbit around a planet at a given altitude.

    'altitude' is the height ABOVE THE SURFACE — what people mean when they say
    a satellite is "at 400 km." But the physics needs the distance from the
    CENTER of the planet, which we call the orbital radius:

        orbital_radius = planet.radius + altitude
    """

    def __init__(self, planet, altitude):
        self.planet = planet
        self.altitude = altitude

    @property
    def radius(self):
        """Distance from the center of the planet to the satellite, in meters."""
        return self.planet.radius + self.altitude

    def velocity(self):
        """How fast the satellite must travel to hold this orbit (meters/sec).

        From the 'vis-viva' equation, simplified for a circle:
            v = sqrt(mu / r)
        Lower orbits are faster; higher orbits are slower.
        """
        return math.sqrt(self.planet.mu / self.radius)

    def period(self):
        """How long one full lap around the planet takes, in seconds.

        This is Kepler's Third Law for a circular orbit:
            T = 2 * pi * sqrt(r^3 / mu)
        """
        return 2 * math.pi * math.sqrt(self.radius ** 3 / self.planet.mu)

    def escape_velocity(self):
        """The speed needed to break free of the planet's gravity (meters/sec).

            v_escape = sqrt(2 * mu / r)
        It is simply the orbital speed multiplied by the square root of 2.
        """
        return math.sqrt(2 * self.planet.mu / self.radius)
