"""Mode 5 of the console (Syracuse), as a user runs it from the menu, with a
seed: the main process's random and numpy.random are seeded with it, and
the cfg the mode builds gets SEED = the seed, from which the parallel
islands draw the seeds of their workers (parallel._evolve_parallel). Nothing
else of the console is changed. The answers come from stdin.

    PYTHONPATH=<engine> python driver.py <seed> < answers
"""
import random
import sys


def main():
    seed = int(sys.argv[1])
    import numpy as np
    import gp_elite
    from gp_elite import cli, console
    print("[driver] gp_elite %s, seed %d" % (gp_elite.__file__, seed), flush=True)
    make = console.make_cfg_nd

    def make_cfg_nd(*args, **kwargs):
        cfg = make(*args, **kwargs)
        cfg.SEED = seed
        return cfg

    console.make_cfg_nd = make_cfg_nd
    random.seed(seed)
    np.random.seed(seed)
    cli.main()


if __name__ == "__main__":
    main()
