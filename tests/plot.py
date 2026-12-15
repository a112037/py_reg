import numpy as np
import matplotlib.pyplot as plt
from py_reg.io import read_optical_image
from py_reg.plot import plot_image, plot_rgb_image
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u

if __name__ == "__main__":
    center_auto = False
    size_auto = False
    center_RA = "17:30:41.07978"      # unit: hour
    center_Decl = "-21:29:02.00402"    # unit: deg
    width_arcsec  = 80     
    height_arcsec = 80    
    
    plot_region = True
    region_files = [
        # "/Users/kai/Desktop/kepler/search_radius.reg", 
        "/Users/kai/Desktop/kepler/compare_center.reg", 
        "/Users/kai/Desktop/kepler/dr4_5stars_track.reg"]

    files = [
            # "/Users/kai/Desktop/obs/kepler/HST/Sankrit2013/F656N/ibzs01020_drc.fits",
            "/Users/kai/Desktop/obs/kepler/HST/Sankrit2013/F814W/ibzs01010_drc.fits",
            "/Users/kai/Desktop/obs/kepler/HST/Sankrit2013/F547M/ibzs03010_drc.fits",
            "/Users/kai/Desktop/obs/kepler/HST/Sankrit2013/F438W/ibzs02010_drc.fits",
    ]
    
    data, hdr = [], []
    for f in files:
      dat, h, _ = read_optical_image(f)
      data.append(dat)
      hdr.append(h)
    # fig = plot_image(data, hdr, 
    #     center=(center_RA, center_Decl), 
    #     regions=region_files[0],
    #     fov=(200, 200), colorbar=True, rotate_yticklabel=0)
    fig = plot_rgb_image(data, hdr, 
        center=(center_RA, center_Decl),
        # regions=region_files[0], 
        # scale=99,
        scale=[99, 99],
        fov=(200, 200), 
        # colorbar=True, 
        rotate_yticklabel=0
    )
    fig.gca().set_axis_off()
    fig.savefig("test.pdf", dpi=500,
        bbox_inches='tight', pad_inches=0)   # Add when no axis
    # fig.savefig("test.pdf", dpi=500)
