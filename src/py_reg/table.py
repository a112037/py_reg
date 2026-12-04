import warnings
import numpy as np
from astropy.table import Table


def _rounding(tab:Table, decimal:int):
    tab_out = tab.copy()
    for c in tab_out.colnames:
        tab_out[c] = tab_out[c].round(decimal)
        if decimal <= 0:
            tab_out[c] = tab_out[c].astype(int)
    return tab_out

def _combine_pm(value:int|float, error:int|float, decimal:int):
    return f"${value} \\pm {error}$"

def _combine_up_low(value:int|float, lo:int|float, hi:int|float, decimal:int):
    minus = lo - value
    plus = hi - value
    if decimal > 0:
        return f"${value}_{{{minus:+.{decimal}f}}}^{{{plus:+.{decimal}f}}}$"
    else:
        return f"${value}_{{{minus:+d}}}^{{{plus:+d}}}$"


def combine_column(tab:Table, method:str, col:list[str], decimal:int=0, replace:bool=False) -> list[str]|Table:
    """
        Combine columns of a table to make table for papers (LaTeX). \n
        # Parameter:
            - tab: The table to operate. \n
            - method: `pm` or `up_low`, the result looks like `$XX \\pm XX$ or `$XX_{XX}^{XX}$`, respectively. \n
            - col: If `method=pm`, then input `col=[value, min, max]`. \n
                    If `method=up_low`, then input `col=[value, min, max]`.
            - decimal: The rounding decimal, using `round` method in `Astropy.Table`. \n
                    To avoid banker rounding, as you may be curious, \n
                    please add a infinitestimal number to the table entries by yourself. \n
            - replace: To replace to columns by the combine result or not. \n
                    If `True`, `tab[col]` will be replaced by the result. \n
                    If `False`, return a list containing the result.
        # Return: \n
            A `list` if `replace=False`. \n
            An `Astropy.Table` if `replace=True`.
    """

    # check inputs and assign combining method
    for c in col:
        if c not in tab.colnames:
            warnings.warn("Cannot find the column name in the table.")
            return
    if method == "pm":
        if len(col) != 2:
            warnings.warn("Designated column number is unmatched to the combining method.")
            return
        conv_str = _combine_pm
    elif method == "up_low":
        if len(col) != 3:
            warnings.warn("Designated column number is unmatched to the combining method.")
            return
        conv_str = _combine_up_low
    else:
        warnings.warn("Unknown combining method.")
        return


    tab_work = tab.copy()[col]
    tab_work = _rounding(tab_work, decimal)

    # get combined texts
    combines = []
    for i in range(len(tab_work)):
        arr = tab_work[i]
        combines.append(conv_str(*arr, decimal))

    if replace:
        tab_out = tab.copy()
        idx = tab_out.colnames.index(col[0])
        tab_out.remove_columns(col)
        tab_out.add_column(combines, name=col[0], index=idx)
        return tab_out
    else:
        return combines


# == maybe try to combine this method to Astropy.Table ==
# class Table(Table):
#     def __init__(self, *args):
#         Table.__init__(self, *args)
#     def combine_col(self, method:str, col:list[str], decimal:int=0, replace:bool=False) -> list[str]|Table:
        """
            Combine columns of a table to make table for papers (LaTeX). \n
            # Parameter:
                - tab: The table to operate. \n
                - method: `pm` or `up_low`, the result looks like `$XX \\pm XX$ or `$XX_{XX}^{XX}$`, respectively. \n
                - col: If `method=pm`, then input `col=[value, min, max]`. \n
                        If `method=up_low`, then input `col=[value, min, max]`.
                - decimal: The rounding decimal, using `round` method in `Astropy.Table`. \n
                        To avoid banker rounding, as you may be curious, \n
                        please add a infinitestimal number to the table entries by yourself. \n
                - replace: To replace to columns by the combine result or not. \n
                        If `True`, `tab[col]` will be replaced by the result. \n
                        If `False`, return a list containing the result.
            # Return: \n
                A `list` if `replace=False`. \n
                An `Astropy.Table` if `replace=True`.
        """
        tab = self
        # check inputs and assign combining method
        for c in col:
            if c not in tab.colnames:
                warnings.warn("Cannot find the column name in the table.")
                return
        if method == "pm":
            if len(col) != 2:
                warnings.warn("Designated column number is unmatched to the combining method.")
                return
            conv_str = _combine_pm
        elif method == "up_low":
            if len(col) != 3:
                warnings.warn("Designated column number is unmatched to the combining method.")
                return
            conv_str = _combine_up_low
        else:
            warnings.warn("Unknown combining method.")
            return


        tab_work = tab.copy()[col]
        tab_work = _rounding(tab_work, decimal)

        # get combined texts
        combines = []
        for i in range(len(tab_work)):
            arr = tab_work[i]
            combines.append(conv_str(*arr, decimal))

        if replace:
            tab_out = tab.copy()
            idx = tab_out.colnames.index(col[0])
            tab_out.remove_columns(col)
            tab_out.add_column(combines, name=col[0], index=idx)
            return tab_out
        else:
            return combines


