# Orbital Mechanics Calculator

A small command-line tool that calculates a satellite's **orbital speed**,
**orbital period**, and **escape velocity** from its altitude above Earth —
using the same physics (Kepler's Third Law and the vis-viva equation) that
aerospace engineers use.

Written in object-oriented Python with no third-party dependencies, and
unit-tested against real satellites (the ISS and geostationary satellites).

## Run it

```bash
python cli.py --altitude 408      # the International Space Station
python cli.py --altitude 35786    # a geostationary (TV / weather) satellite
```

Example output:

```
Satellite orbiting Earth at 408 km altitude
----------------------------------------------------
  Orbital speed   :    7.67 km/s
  Orbital period  :    92.6 minutes
  Escape velocity :   10.84 km/s
```

## Run the tests

```bash
python test_orbit.py
```

The tests verify the math against known real-world values — for example, the
ISS really does orbit in ~92 minutes at ~7.66 km/s, and a geostationary
satellite really does take ~24 hours (which is why a satellite dish can point
at one fixed spot in the sky).

## How it's organized

| File             | Role                                                        |
|------------------|-------------------------------------------------------------|
| `orbit.py`       | The engine — `Planet` and `Orbit` classes do all the physics |
| `cli.py`         | The interface — reads input, calls the engine, prints results |
| `test_orbit.py`  | Automated tests that check the math against real satellites  |

The physics is kept separate from the interface ("separation of concerns") so
the engine can be reused and tested on its own.
