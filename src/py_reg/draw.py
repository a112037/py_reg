from typing import TYPE_CHECKING
import warnings
import numpy as np
import astropy.units as u

if TYPE_CHECKING:
    from .region import Region


def _add_unit(unit:str|None) -> str:
    match unit:
        case "arcsec":
            return "\""
        case "arcmin":
            return "\'"
    return ""

def _add_args(args:dict|None) -> str:
    if isinstance(args, dict):
        args_cp = args.copy()
        txt = "# "
        for key in args_cp:
            if key == "text":
                args_cp[key] = f"{{{args_cp[key]}}}"
            txt += f"{key}={args_cp[key]} "
        return txt
    else:
        return ""

def _check_indexing(indexing:int, *points:float) -> list[float]:
    match indexing:
        case 0:
            return [i+0.5 for i in points]
        case 1:
            return list(points)
    return []
    
class Draw:
    def __init__(self, reg:"Region") -> None:
        self.reg = reg        

    def point(self, x0:str|float, y0:str|float, shape:str="cross", args:dict|None=None):
        """
            Draw point. \n
            `shape` options: "cross", "x", "circle", "diamond", "box", "arrow", "boxcircle".
        """
        new_args = {"point": shape}
        if isinstance(args, dict):
            new_args.update(args)
        
        if self.reg._frame == "pixel":
            pt = _check_indexing(self.reg.indexing, *(float(x0), float(y0)))
            txt = f"point({pt[0]}, {pt[1]}) {_add_args(new_args)}"
        else:
            txt = f"point({x0}, {y0}) {_add_args(new_args)}"
        self.reg.regions.append(txt)

    def circle(self, x0:str|float, y0:str|float, r:float|u.Quantity, args:dict|None=None):
        """
            In WCS frames, `u.Quantity` for `r`. \\
            Only input `r` in `float` if using pixel frame.
        """
            
        if isinstance(r, u.Quantity):
            r = r.to_value(u.arcsec)
            
        if self.reg._frame == "pixel":
            pt = _check_indexing(self.reg.indexing, *(float(x0), float(y0)))
            txt = f"circle({pt[0]}, {pt[1]}, {r}) {_add_args(args)}"
        else:
            txt = f"circle({x0}, {y0}, {r}\") {_add_args(args)}"
            
        self.reg.regions.append(txt)

    def vector(self, x0:str|float, y0:str|float, d_ra:u.Quantity, d_dec:u.Quantity, args:dict|None=None):
        """
            Draw vector given a starting point and differences in R.A. and Decl. directions. \\       
        """

        # diff in ra and dec in units of arcsec for calculation
        d_ra = d_ra.to_value(u.arcsec)
        d_dec = d_dec.to_value(u.arcsec)

        # calculate vector length and direction
        vec_length = np.hypot(d_ra, d_dec)
                                                                # pos_angle = np.degrees(np.arctan2(d_ra, d_dec)) % 360.0
                                                                # ds9_angle = (90 - pos_angle) % 360.0
        x, y = -d_ra, d_dec       # map to x-y plane
        ds9_angle = np.arctan2(y, x) * 180/np.pi

        txt = f"vector({x0}, {y0}, {vec_length}\", {ds9_angle}) {_add_args(args)}"
        self.reg.regions.append(txt)
        

    def text():
        pass

    def box():
        pass

