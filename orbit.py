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

# Other planets for interplanetary comparisons.
MOON = Planet(name="Moon", mass=7.348e22, radius=1.737e6)
MARS = Planet(name="Mars", mass=6.417e23, radius=3.390e6)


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

    def hohmann_delta_v(self, target_altitude):
        """Delta-v for a Hohmann transfer from this orbit to a target circular
        orbit at the given altitude (meters above the surface).

        Returns a dict with:
          - 'dv_first'   : first burn (raise apoapsis), m/s
          - 'dv_second'  : second burn (circularize), m/s
          - 'dv_total'   : total delta-v, m/s
          - 'time_of_flight': transfer time, seconds

        Both radii are measured from the planet's center.
        """
        r1 = self.radius
        r2 = self.planet.radius + target_altitude
        mu = self.planet.mu

        a_transfer = 0.5 * (r1 + r2)

        v_circ_1 = math.sqrt(mu / r1)
        v_circ_2 = math.sqrt(mu / r2)
        v_transfer_peri = math.sqrt(mu * (2.0 / r1 - 1.0 / a_transfer))
        v_transfer_apo = math.sqrt(mu * (2.0 / r2 - 1.0 / a_transfer))

        dv_first = abs(v_transfer_peri - v_circ_1)
        dv_second = abs(v_circ_2 - v_transfer_apo)
        dv_total = dv_first + dv_second
        time_of_flight = math.pi * math.sqrt(a_transfer ** 3 / mu)

        return {
            "dv_first": dv_first,
            "dv_second": dv_second,
            "dv_total": dv_total,
            "time_of_flight": time_of_flight,
        }

    def orbital_elements(self, position, velocity):
        """Convert state vectors (position, velocity) to classical orbital
        elements.

        Returns a dict with:
          - 'a'        : semi-major axis, meters
          - 'e'        : eccentricity (dimensionless)
          - 'i'        : inclination, degrees
          - 'raan'     : right ascension of ascending node, degrees
          - 'argp'     : argument of periapsis, degrees
          - 'nu'       : true anomaly, degrees
          - 'period'   : orbital period, seconds
          - 'energy'   : specific orbital energy, J/kg

        position and velocity are (x, y, z) tuples in meters and m/s,
        measured from the planet's center. Works for elliptical orbits
        (0 <= e < 1).
        """
        mu = self.planet.mu
        r_x, r_y, r_z = position
        v_x, v_y, v_z = velocity

        r = math.sqrt(r_x * r_x + r_y * r_y + r_z * r_z)
        v2 = v_x * v_x + v_y * v_y + v_z * v_z

        # Specific angular momentum: h = r × v
        h_x = r_y * v_z - r_z * v_y
        h_y = r_z * v_x - r_x * v_z
        h_z = r_x * v_y - r_y * v_x
        h_mag = math.sqrt(h_x * h_x + h_y * h_y + h_z * h_z)

        if h_mag == 0:
            raise ValueError("position and velocity are collinear (radial trajectory)")

        # Eccentricity vector: e = (v × h) / μ - r̂
        e_x = (v_y * h_z - v_z * h_y) / mu - r_x / r
        e_y = (v_z * h_x - v_x * h_z) / mu - r_y / r
        e_z = (v_x * h_y - v_y * h_x) / mu - r_z / r
        e = math.sqrt(e_x * e_x + e_y * e_y + e_z * e_z)

        if e >= 1.0:
            raise ValueError("orbit is not elliptical (e >= 1)")

        # Semi-major axis from vis-viva
        a = 1.0 / (2.0 / r - v2 / mu)

        # Inclination: i = acos(h_z / |h|)
        i = math.degrees(math.acos(max(-1.0, min(1.0, h_z / h_mag))))

        # Node vector: n = k × h
        n_x = -h_y
        n_y = h_x
        n_z = 0.0
        n_mag = math.sqrt(n_x * n_x + n_y * n_y + n_z * n_z)

        # Right ascension of ascending node
        if n_mag == 0:
            raan = 0.0  # Equatorial orbit
        else:
            raan = math.degrees(math.acos(max(-1.0, min(1.0, n_x / n_mag))))
            if n_y < 0:
                raan = 360.0 - raan

        # Argument of periapsis
        if n_mag == 0 or e == 0:
            argp = 0.0  # Equatorial or circular orbit
        else:
            # cos(argp) = n · e / (|n| * |e|)
            dot_ne = n_x * e_x + n_y * e_y + n_z * e_z
            cos_argp = max(-1.0, min(1.0, dot_ne / (n_mag * e)))
            argp = math.degrees(math.acos(cos_argp))
            # Check sign using z-component of n × e
            if (n_x * e_y - n_y * e_x) < 0:
                argp = 360.0 - argp

        # True anomaly
        if e == 0:
            nu = 0.0  # Circular orbit
        else:
            # cos(nu) = e · r / (|e| * |r|)
            dot_er = e_x * r_x + e_y * r_y + e_z * r_z
            cos_nu = max(-1.0, min(1.0, dot_er / (e * r)))
            nu = math.degrees(math.acos(cos_nu))
            # Check sign using r · v
            if r_x * v_x + r_y * v_y + r_z * v_z < 0:
                nu = 360.0 - nu

        # Period
        period = 2 * math.pi * math.sqrt(a ** 3 / mu)

        # Specific orbital energy
        energy = 0.5 * v2 - mu / r

        return {
            "a": a,
            "e": e,
            "i": i,
            "raan": raan,
            "argp": argp,
            "nu": nu,
            "period": period,
            "energy": energy,
        }

    def elements_to_state(self, a, e, i_deg, raan_deg, argp_deg, nu_deg):
        """Convert classical orbital elements to state vectors (position,
        velocity). Returns (position, velocity) as ((x, y, z), (vx, vy, vz))
        in meters and m/s, measured from the planet's center.

        Angles are in degrees. Works for elliptical orbits (0 <= e < 1).
        """
        mu = self.planet.mu
        i = math.radians(i_deg)
        raan = math.radians(raan_deg)
        argp = math.radians(argp_deg)
        nu = math.radians(nu_deg)

        if e < 0 or e >= 1:
            raise ValueError("eccentricity must be in [0, 1)")

        # Position and velocity in perifocal coordinates
        r_pqw = a * (1 - e * e) / (1 + e * math.cos(nu))
        p_x = r_pqw * math.cos(nu)
        p_y = r_pqw * math.sin(nu)
        p_z = 0.0

        f = math.sqrt(mu * a * (1 - e * e))
        q_x = -f * math.sin(nu) / r_pqw
        q_y = f * (e + math.cos(nu)) / r_pqw
        q_z = 0.0

        # Rotation matrix: perifocal -> ECI (3-1-3 Euler sequence)
        # R = R3(raan) * R1(i) * R3(argp)
        cos_r, sin_r = math.cos(raan), math.sin(raan)
        cos_i, sin_i = math.cos(i), math.sin(i)
        cos_a, sin_a = math.cos(argp), math.sin(argp)

        # r11 = cos(raan)*cos(argp) - sin(raan)*sin(argp)*cos(i)
        r11 = cos_r * cos_a - sin_r * sin_a * cos_i
        # r12 = -cos(raan)*sin(argp) - sin(raan)*cos(argp)*cos(i)
        r12 = -cos_r * sin_a - sin_r * cos_a * cos_i
        # r13 = sin(raan)*sin(i)
        r13 = sin_r * sin_i
        # r21 = sin(raan)*cos(argp) + cos(raan)*sin(argp)*cos(i)
        r21 = sin_r * cos_a + cos_r * sin_a * cos_i
        # r22 = -sin(raan)*sin(argp) + cos(raan)*cos(argp)*cos(i)
        r22 = -sin_r * sin_a + cos_r * cos_a * cos_i
        # r23 = -cos(raan)*sin(i)
        r23 = -cos_r * sin_i
        # r31 = sin(argp)*sin(i)
        r31 = sin_a * sin_i
        # r32 = cos(argp)*sin(i)
        r32 = cos_a * sin_i
        # r33 = cos(i)
        r33 = cos_i

        # Transform position
        x = r11 * p_x + r12 * p_y + r13 * p_z
        y = r21 * p_x + r22 * p_y + r23 * p_z
        z = r31 * p_x + r32 * p_y + r33 * p_z

        # Transform velocity
        vx = r11 * q_x + r12 * q_y + r13 * q_z
        vy = r21 * q_x + r22 * q_y + r23 * q_z
        vz = r31 * q_x + r32 * q_y + r33 * q_z

        return ((x, y, z), (vx, vy, vz))

    def j2_perturbation(self, position, velocity, j2=1.08263e-3):
        """Compute J2 (oblateness) perturbation acceleration.

        J2 perturbation accounts for Earth's equatorial bulge. Returns the
        perturbation acceleration (ax, ay, az) in m/s² at the given position
        and velocity.

        position: (x, y, z) in meters from Earth's center
        velocity: (vx, vy, vz) in m/s (unused, included for API consistency)
        j2: J2 coefficient (default: Earth's J2 = 1.08263e-3)

        Returns (ax, ay, az) in m/s².
        """
        mu = self.planet.mu
        r_eq = self.planet.radius  # equatorial radius

        x, y, z = position
        r2 = x * x + y * y + z * z
        r = math.sqrt(r2)

        if r == 0.0:
            return (0.0, 0.0, 0.0)

        # J2 perturbation factor
        factor = -1.5 * j2 * mu * r_eq * r_eq / (r ** 5)
        z2 = z * z
        r2_z2 = r2 - z2

        # ax = factor * x * (1 - 5 * z^2 / r^2)
        # ay = factor * y * (1 - 5 * z^2 / r^2)
        # az = factor * z * (3 - 5 * z^2 / r^2)
        ax = factor * x * (1.0 - 5.0 * z2 / r2)
        ay = factor * y * (1.0 - 5.0 * z2 / r2)
        az = factor * z * (3.0 - 5.0 * z2 / r2)

        return (ax, ay, az)

    def propagate_with_j2(self, position, velocity, dt, steps=1, j2=1.08263e-3):
        """Propagate orbit with J2 perturbation using simple Euler integration.

        position: initial (x, y, z) in meters
        velocity: initial (vx, vy, vz) in m/s
        dt: time step in seconds
        steps: number of integration steps
        j2: J2 coefficient

        Returns list of (position, velocity) tuples.
        """
        states = [(position, velocity)]
        pos = list(position)
        vel = list(velocity)

        for _ in range(steps):
            # Two-body acceleration
            r = math.sqrt(sum(c * c for c in pos))
            if r == 0.0:
                break
            mu = self.planet.mu
            inv_r3 = 1.0 / (r * r * r)
            acc = [-mu * c * inv_r3 for c in pos]

            # Add J2 perturbation
            j2_acc = self.j2_perturbation(tuple(pos), tuple(vel), j2)
            acc = [acc[i] + j2_acc[i] for i in range(3)]

            # Euler step
            vel = [vel[i] + acc[i] * dt for i in range(3)]
            pos = [pos[i] + vel[i] * dt for i in range(3)]

            states.append((tuple(pos), tuple(vel)))

        return states

