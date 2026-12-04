import os
import numpy as np
from astropy.table import Table
import py_reg
from py_reg import combine_column

if __name__ == "__main__":
    
    file = "shock_vel_raw.txt"
    tab = Table.read(os.path.join(os.getcwd(), "tests", file), format="ascii.fixed_width")

    decimal = 10
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo", "v_sh_NE_hi"], decimal=decimal, method="up_low")
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo"], decimal=decimal, method="pm")
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo", "v_sh_NE_hi"], decimal=decimal, method="up_low", replace=True)
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo"], decimal=decimal, method="pm", replace=True)
    print(tab_out)