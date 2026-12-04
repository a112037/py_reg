from astropy.table import Table
from src.table import combine_column

if __name__ == "__main__":

    tab = Table.read("/Users/kai/Desktop/koala/shock_vel_raw.txt", format="ascii.fixed_width")
    # tab.combine_col(col=["v_sh_NE", "v_sh_NE_lo", "v_sh_NE_hi"], decimal=10, method="up_low")
    # tab.pprint()
    decimal = 10
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo", "v_sh_NE_hi"], decimal=decimal, method="up_low")
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo"], decimal=decimal, method="pm")
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo", "v_sh_NE_hi"], decimal=decimal, method="up_low", replace=True)
    print(tab_out)
    tab_out = combine_column(tab, col=["v_sh_NE", "v_sh_NE_lo"], decimal=decimal, method="pm", replace=True)
    print(tab_out)