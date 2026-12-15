import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from astropy.stats.funcs import ArrayLike

def read_optical_image(file:str) -> tuple[ArrayLike, fits.Header, fits.HDUList]:   
    """
        Read optical image from `.fits` file. e.g., HST image.
        ### Parameter:
            - file: the path to file.
        ### Returns:
            - image: The 2D image in the file.
            - header: The corresponding header file.
            - hdul: the list of all `HDU` in the file.
    """
    warnings.filterwarnings('ignore', category=FITSFixedWarning)
    
    hdul = fits.open(file)
    idx = None
    for i, hdu in enumerate(hdul):
        try:
            wcs = WCS(hdu.header)
            if wcs.has_celestial:
                idx = i
                break
        except Exception:
            pass
    if idx is None:
        raise RuntimeError("No image is found.")

    image = hdul[idx].data
    header = hdul[idx].header
    
    return image, header, hdul