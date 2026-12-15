import re
import warnings
import numpy as np
from astropy.table import Table, Column


# def _rounding(col:Column, decimal:int) -> Column:
#     col_out = col.copy()
#     col_out = col_out.round(decimal)
#     if decimal <= 0:
#         col_out = col_out.astype(int)
#     return col_out

# def _add_sign(col:Column):
#     col_out = col.copy()
#     for i in range(len(col_out)):
#         if bool(re.fullmatch(r"\d+(\.\d*)?|\.\d+", col_out[i])):
#             col_out[i] = "+" + col_out[i]
#     return col_out

def _add_sign(s:str):
    if bool(re.fullmatch(r"\d+(\.\d*)?|\.\d+", s)):
        s = "+" + s
    return s

def _skip(s):
    return s
    

def _to_string(col:Column, decimal:int, sign:bool):
    col_out = col.copy().astype(str)    
    method = _add_sign if sign else _skip
    
    if decimal > 0:
        for i in range(len(col_out)):
            if not np.isnan(col[i]):
                col_out[i] = method(f"{round(col[i], decimal):.{decimal}f}")
    else:
        for i in range(len(col_out)):
            if not np.isnan(col[i]):
                col_out[i] = method(f"{int(round(col[i], decimal)):d}")
    return col_out

def _combine_pm(value:int|float, error:int|float, decimal:int, sign:bool):
    method = _add_sign if sign else _skip
    try:
        if decimal > 0:
            return "$" + method(f"{round(value, decimal):.{decimal}f}") + f" \\pm {round(error, decimal):.{decimal}f}$"
        else:
            return "$" + method(f"{int(round(value, decimal)):d}") + f" \\pm {int(round(error, decimal)):d}$"
    except Exception:
        return np.nan
        
def _combine_up_low(value:int|float, lo:int|float, hi:int|float, decimal:int, sign:bool):
    method = _add_sign if sign else _skip
    try:
        minus = lo - value
        plus = hi - value
        if decimal > 0:
            return "$" + method(f"{round(value, decimal):.{decimal}f}") + f"_{{{round(minus, decimal):+.{decimal}f}}}^{{{round(plus, decimal):+.{decimal}f}}}$"
        else:
            return "$" + method(f"{int(round(value, decimal))}") + f"_{{{int(round(minus, decimal)):+d}}}^{{{int(round(plus, decimal)):+d}}}$"
    except Exception:
        return np.nan

def combine_column(tab:Table, method:str, col:list[str], decimal:int=0, sign:bool=False):
    """
        Combine columns of a table to make table for papers (LaTeX). \n
        The given columnes for combine will be replace by the new column.
        ### Parameter:
            - tab: The table to operate. \n
            - method: `pm` or `up_low`, the result looks like `$XX \\pm XX$ or `$XX_{XX}^{XX}$`, respectively. \n
            - col: If `method=pm`, then input `col=[value, error]`. \n
                    If `method=up_low`, then input `col=[mid, min, max]`.
            - decimal: The rounding decimal, using `round` method in `Astropy.Table`. \n
                    To avoid banker rounding, as you may be curious, \n
                    please add a infinitestimal number to the table entries by yourself. \n
            - sign: Add sign for positive numbers. \n
        ### Return: \n
            An `Astropy.Table`
    """

    # check inputs and assign combining method
    for c in col:
        if c not in tab.colnames:
            warnings.warn("Cannot find the column name in the table.")
            return tab
    if method == "pm":
        if len(col) != 2:
            warnings.warn("Designated column number is unmatched to the combining method.")
            return tab
        conv_str = _combine_pm
    elif method == "up_low":
        if len(col) != 3:
            warnings.warn("Designated column number is unmatched to the combining method.")
            return tab
        conv_str = _combine_up_low
    else:
        warnings.warn("Unknown combining method.")
        return tab


    tab_work = tab.copy()[col]
    
    # get combined texts
    combines = []
    for i in range(len(tab_work)):
        arr = tab_work[i]
        combines.append(conv_str(*arr, decimal=decimal, sign=sign))

    tab_out = tab.copy()
    idx = tab_out.colnames.index(col[0])
    tab_out.remove_columns(col)
    tab_out.add_column(combines, name=col[0], index=idx)
    return tab_out

def format_string(tab:Table, col:str|list[str], decimal:int|list[int], sign:bool|list[bool]=False) -> Table:
    """ 
        Convert values in column(s) to be formatted strings. 
        ### Parameters:
            - tab: the table to operate.
            - col: the column(s) name.
            - decimal: the displayed (rounding) decimal.
            - sign: if `True`, signs are added to the values.
        ### Return:
            - A new table.
        ### Notes:
            - If `decimal` or `sign` is not `list`, \\
                the setting will be applied to all columns in `col`.
    """
    tab_out = tab.copy()
    
    if isinstance(col, str): 
        col = [col]
    if not isinstance(decimal, list):
        decimal = np.full_like(col, decimal, dtype=int).tolist()
    if not isinstance(sign, list):
        if sign == False:
            sign = np.zeros_like(col, dtype=bool).tolist()
        else:
            sign = np.ones_like(col, dtype=bool).tolist()

    # for c, d in zip(col, decimal):
    #     tab_out[c] = _rounding(tab_out[c], d)

    for c, d, s in zip(col, decimal, sign):
        tab_out[c] = _to_string(tab_out[c], d, s)
        # if s:
        #     tab_out[c] = _add_sign(tab_out[c])
                
    return tab_out

    
# == maybe try to combine this method to Astropy.Table ==
# class Table(Table):
#     def __init__(self, *args):
#         Table.__init__(self, *args)
#     def combine_col(self, method:str, col:list[str], decimal:int=0, replace:bool=False) -> list[str]|Table: