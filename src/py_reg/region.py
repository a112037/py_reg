import warnings

from .draw import Draw


def _check_frame(frame:str) -> str:
    if frame.lower() in ["physical", "image", "amplifier", "detector"]:
        return "pixel"
    else:
        return "wcs"

class Region:
    """
        An object to collect regions and write region files. \\
        The parameters and arguments are the same as SAOImageDS9 (ds9). 
        ### Parameters:
            - header: header in the region file for ds9.
            - frame: coordinates frame. e.g., physical, image, fk4, fk5, icrs, etc.
            - indexing: "0" or "1", represent 0-based or 1-based indexing, respectively. 
                    the default is 0-based, as the convention in Python. 
                    only used if the not using WCS frames.
        ### Attribute:
            - regions: a list contains all region objects (in string).
        ### Class: 
            - draw: a class equiped with methods for drawing ds9 objects.
            
    """
    
    def __init__(self, header:dict|None=None, frame:str="physical", indexing:int=0) -> None:
        self.header = {
            "color": "green", 
            "dashlist":"8 3", 
            "width":1, 
            "font":"\"helvetica 10 normal roman\"",
            "select":1,
            "highlite":1, 
            "dash":0,
            "fixed":0, 
            "edit":1,
            "move":1,
            "delete":1, 
            "include":1, 
            "source":1,
        }
        if header is not None:
            for key in header:
                self.header[key] = header[key]

        self.indexing = indexing
        if indexing not in [0, 1]:
            self.indexing = 0
            warnings.warn("The assigned indexing is neither 0-based or 1-based. Adopt 0-based indexing.")
            
        self.frame = frame
        self._frame = _check_frame(frame) # "pixel" or "wcs"
        self.regions = []
        self.draw = Draw(self)

    def printout(self, header:bool=False) -> None:
        """
            Print out all region objects. \\
            If `header` is `True`, then the header for the ds9 region file is also printed.
        """
        if header:
            print("# Region file format: DS9 version 4.1")
            print("global ", end="")
            for key in self.header:
                print(f"{key}={self.header[key]}", end=" ")
            print()
            print(f"{self.frame}")
            
        for reg in self.regions:
            print(reg)
        
    def writeto(self, path:str) -> None:
        """
            Write the region objects to a ds9 region file.
        """
        with open(path, 'w') as f:
            f.write("# Region file format: DS9 version 4.1\n")
            f.write("global ")
            for key in self.header:
                f.write(f"{key}={self.header[key]} ")
            f.write("\n")
            f.write(f"{self.frame}\n")

            for reg in self.regions:
                f.write(f"{reg}\n")

        return



class Tool_temporary:
    def __init__(self) -> None:
        pass

    def pix_to_wcs(self):
        pass

    def wcs_to_pix(self):
        pass
    