import numpy as np
import astropy.units as u
from py_reg.region import Region
from astropy.coordinates import SkyCoord

if __name__ == "__main__":
    reg = Region(frame="fk5")
    tstr = [
        [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]
    ] << u.arcsec
    for t in tstr:
        reg.draw.vector(3000, 2000, *t)
    reg.printout(header=False)

