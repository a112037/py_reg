import astropy.units as u
from src.region import Region
from astropy.coordinates import SkyCoord

if __name__ == "__main__":
    reg = Region(frame="image")
    # reg = Region(indexing=0, frame="image")
    # reg = Region(indexing=1, frame="physical")
    # print(reg._frame)
    
    arg = {
        # "rotate": 1, 
        "color": "red",
        # "font": "\"roman 10\"",
        # "text": "{a word}",
        # "width": 1, 
        # "dash": 1
    }
    print(reg.frame)
    reg.draw.circle(10, 10, 10, args=arg)
    reg.draw.circle(20, 20, 10 << u.arcsec, args=arg)
    reg.draw.vector(3000, 2000, 20 << u.arcsec, 100 << u.arcsec)
    # print(reg.regions[0])
    reg.printout(header=False)

