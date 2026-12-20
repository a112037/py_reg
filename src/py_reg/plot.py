import warnings
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
import astropy.units as u
from astropy.wcs import WCS, FITSFixedWarning
from astropy.wcs.utils import proj_plane_pixel_scales
from reproject import reproject_interp
from types import NoneType
import pyregion
import matplotlib.pyplot as plt
import scienceplots
import matplotlib.figure


def plot_image(
    data,
    header:fits.Header,
    center:list[str]|tuple|None=None, 
    fov:list[float]|tuple|None=None,
    regions:str|list[str]|None=None, 
    colorbar:bool=False, 
    rotate_yticklabel:float=0, 
    cmap:str="gray_r",
    scale:int=98) -> matplotlib.figure.Figure:
    """
        Plot a 2D image.
        ### Parameters:
            - data: 2D image data. 
            - header: the header file of the image, contains celestial information.
            - center: the center (RA, Decl) in "deg" or "hmsdms" of the reprojected FOV.
            - fov: the box size of the FOV (RA, Decl), in arcsec.
            - regions: path(s) of region files
            - colorbar: if `True` the figure will include a colorbar.
            - rotate_yticklabel: the angle about which the y axis tick labels rotate.
            - cmap: just as matplotlib.
            - scale: the scale to clip the intensity range.
        ### Return:
            - matplotlib figure

        ### Notes:
            - Use the following codes to remove coordinate ticks:
                ``
                    fig = plot_img(data, ...)
                    fig.gca().set_axis_off()
                    fig.savefig("test.pdf", dpi=500,
                        bbox_inches='tight', pad_inches=0)
                ``

    """
    warnings.filterwarnings('ignore', category=FITSFixedWarning)

    # read data
    data_in = data.copy()
    hdr = header.copy()
    wcs_in = WCS(hdr)
    
    ##### Reprojection #####
    ### Make center（FK5/J2000）###
    # Auto
    crval1 = hdr["CRVAL1"]     #/ [deg] Coordinate value at reference point      
    crval2 = hdr["CRVAL2"]     #/ [deg] Coordinate value at reference point      
    cunit1 = hdr["CUNIT1"]     #/ Units of coordinate increment and value        
    cunit2 = hdr["CUNIT2"]     #/ Units of coordinate increment and value        
    proj_center = SkyCoord(crval1, crval2, unit=(cunit1, cunit2))
    
    # Custom
    if center is not None:
        try:
            if ":" in center[0]:
                unit = (u.hourangle, u.deg)
            else:
                unit = (u.deg, u.deg)
            proj_center = SkyCoord(center[0], center[1], unit=unit, frame="fk5")
        except Exception:
            print("Unusable center: use auto instead.")
    #######
    
    ### Pixel size（deg/pix）
    sx_deg, sy_deg = proj_plane_pixel_scales(wcs_in)  # (x,y)
    cdelt1 = -abs(sx_deg)   # ★ RA 負號 → 東在左
    cdelt2 =  abs(sy_deg)   # ★ Dec 正號 → 北在上
    
    ### FOV（arcsec, pix）
    w_pix = hdr["NAXIS1"]      
    h_pix = hdr["NAXIS2"]              
    
    if fov is not None:
        try:                # cunstom
            w_pix = int(np.round((float(fov[0]) * u.arcsec).to(u.deg).value  / abs(cdelt1)))
            h_pix = int(np.round((float(fov[1]) * u.arcsec).to(u.deg).value  / abs(cdelt2)))
        except Exception:   # auto
            print("Unusable fov: use auto instead.")       
    ######
    
    ### N-E WCS
    wcs_out = WCS(naxis=2)
    wcs_out.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs_out.wcs.cunit = ["deg", "deg"]
    wcs_out.wcs.cdelt = [cdelt1, cdelt2]
    wcs_out.wcs.crval = [proj_center.ra.deg, proj_center.dec.deg]      # 天球中心在影像中心
    wcs_out.wcs.crpix = [w_pix/2.0 + 0.5, h_pix/2.0 + 0.5]   # 1-based 中心像素
    ######
    
    ### Reproject
    data_out, _ = reproject_interp((data_in, wcs_in), wcs_out, shape_out=(h_pix, w_pix))
    ###################
    
    
    ##### Image format #####
    plt.style.use(["science", "nature"])
    # fig = plt.figure(figsize=(5, 5))
    fig = plt.figure()
    ax = plt.subplot(projection=wcs_out)
    ###################
    
    
    ##### Plot image #####
    if (scale > 100) or (scale < 0):
        print("Absurd scale: use scale=98 insteas.")
        scale = 98
    num = (100 - scale)/2
    vmin = np.percentile(data_in[np.isfinite(data_in)], num) # min, max = 5, 95
    vmax = np.percentile(data_in[np.isfinite(data_in)], 100-num)
        
    im = ax.imshow(data_out, origin="lower", cmap=cmap, vmin=vmin, vmax=vmax)
    if colorbar:
        plt.colorbar(im, ax=ax)#, shrink=.75)
    ###################
    
    
    ##### Plot regions #####
    if isinstance(regions, NoneType):
        regions = []
    elif isinstance(regions, str):
        regions = [regions]
    if len(regions) != 0:
        for reg_file in regions:
            try:
                regions = pyregion.open(reg_file)
                target_header = wcs_out.to_header()
                
                ##### Add this if "NAXIS1" not found #####
                target_header["NAXIS1"] = 0
                target_header["NAXIS2"] = 0
                ###################
                
                regions_img = regions.as_imagecoord(target_header)
                patch_list, text_list = regions_img.get_mpl_patches_texts(origin=0)
                pix_transform = ax.get_transform("pixel")
                for p in patch_list:
                    p.set_transform(pix_transform)
                    p.set_clip_on(True)
                    ax.add_patch(p)
                for t in text_list:
                    t.set_transform(pix_transform)
                    t.set_clip_on(True)
                    ax.add_artist(t)
            except Exception as e:
                print(f"Failed to plot regions: {e}")
    ###################
    
    ###### plot setting #####
    ax.set_xlabel("Right Ascension (J2000)")
    ax.set_ylabel("Declination (J2000)")
    pad = 3
    if rotate_yticklabel:
        pad = 0
    ax.coords['dec'].set_ticklabel(rotation=rotate_yticklabel, horizontalalignment='right', rotation_mode='anchor', pad=pad)
    fig.set_size_inches(*fig.get_size_inches()*1.5)
    ax.tick_params(width=1, length=8)
    ax.tick_params(which="minor", length=4)
    # ax.tick_params(which="minor",)
    # ax.set_xlabel("Right Ascension (J2000)", fontsize=10)
    # ax.set_ylabel("Declination (J2000)", fontsize=10)
    # ax.tick_params(width=1, length=8)
    ########################

    return fig


def plot_rgb_image(
    data:list|tuple,
    headers:list[fits.Header]|tuple,
    center:list[str]|tuple|None=None, 
    fov:list[float]|tuple|None=None,
    regions:str|list[str]|None=None, 
    colorbar:bool=False, 
    rotate_yticklabel:float=0, 
    scale:list[float]|float=98) -> matplotlib.figure.Figure|None:
    """
        Plot a 2D image.
        ### Parameters:
            - data: 2D image data. 
            - header: the header file of the image, contains celestial information.
            - center: the center (RA, Decl) in "deg" or "hmsdms" of the reprojected FOV.
            - fov: the box size of the FOV (RA, Decl), in arcsec.
            - regions: path(s) of region files
            - colorbar: if `True` the figure will include a colorbar.
            - rotate_yticklabel: the angle about which the y axis tick labels rotate.
            - cmap: just as matplotlib.
            - scale: the scale to clip the intensity range.
        ### Return:
            - matplotlib figure
    """
    warnings.filterwarnings('ignore', category=FITSFixedWarning)
    
    # read data
    if (len(data) == 0) or (len(headers) == 0):
        return

    flag = 0
    wcs_out, h_pix, w_pix = None, None, None
    rgb_list = []
    for dat, header in zip(data, headers):
        data_in = dat.copy()
        hdr = header.copy()
        wcs_in = WCS(hdr)

        if flag == 0:
            ##### Reprojection #####
            ### Make center（FK5/J2000）###
            # Auto
            crval1 = hdr["CRVAL1"]     #/ [deg] Coordinate value at reference point      
            crval2 = hdr["CRVAL2"]     #/ [deg] Coordinate value at reference point      
            cunit1 = hdr["CUNIT1"]     #/ Units of coordinate increment and value        
            cunit2 = hdr["CUNIT2"]     #/ Units of coordinate increment and value        
            proj_center = SkyCoord(crval1, crval2, unit=(cunit1, cunit2))
            
            # Custom
            if center is not None:
                try:
                    if ":" in center[0]:
                        unit = (u.hourangle, u.deg)
                    else:
                        unit = (u.deg, u.deg)
                    proj_center = SkyCoord(center[0], center[1], unit=unit, frame="fk5")
                except Exception:
                    print("Unusable center: use auto instead.")
            #######
            
            ### Pixel size（deg/pix）
            sx_deg, sy_deg = proj_plane_pixel_scales(wcs_in)  # (x,y)
            cdelt1 = -abs(sx_deg)   # ★ RA 負號 → 東在左
            cdelt2 =  abs(sy_deg)   # ★ Dec 正號 → 北在上
            
            ### FOV（arcsec, pix）
            w_pix = hdr["NAXIS1"]      
            h_pix = hdr["NAXIS2"]              
            
            if fov is not None:
                try:                # cunstom
                    w_pix = int(np.round((float(fov[0]) * u.arcsec).to(u.deg).value  / abs(cdelt1)))
                    h_pix = int(np.round((float(fov[1]) * u.arcsec).to(u.deg).value  / abs(cdelt2)))
                except Exception:   # auto
                    print("Unusable fov: use auto instead.")       
            ######
            
            ### N-E WCS
            wcs_out = WCS(naxis=2)
            wcs_out.wcs.ctype = ["RA---TAN", "DEC--TAN"]
            wcs_out.wcs.cunit = ["deg", "deg"]
            wcs_out.wcs.cdelt = [cdelt1, cdelt2]
            wcs_out.wcs.crval = [proj_center.ra.deg, proj_center.dec.deg]      # 天球中心在影像中心
            wcs_out.wcs.crpix = [w_pix/2.0 + 0.5, h_pix/2.0 + 0.5]   # 1-based 中心像素
            ######

            flag = 1
        
        ### Reproject
        data_out, _ = reproject_interp((data_in, wcs_in), wcs_out, shape_out=(h_pix, w_pix))
        rgb_list.append(data_out)
        ###################
    

    rgb_list = np.array(rgb_list)
    rgb_list[np.isnan(rgb_list)] = -np.inf
    
    
    ##### Rotate and Flipe Image #####
    rgb_img = np.array(rgb_list).transpose()
    temp = np.zeros(shape=(rgb_img.shape[1], rgb_img.shape[0], rgb_img.shape[-1]))
    for i in range(len(rgb_list)):
        temp[:, :, i] = rgb_img[:, :, i].transpose()
    ###################
    rgb_img = temp

    
    ##### Nomralize image #####
    if not isinstance(scale, list):
        scale = np.full(len(data), fill_value=scale, dtype=float).tolist()
    elif (len(scale) != len(data)): 
        scale = np.full(len(data), fill_value=scale[0], dtype=float).tolist()

    for i in range(len(data)):
        if (scale[i] > 100) or (scale[i] < 0):
            print("Absurd scale: use scale=98 insteas.")
            scale[i] = 98
        num = (100 - scale[i])/2
        vmin = np.percentile(data[i][np.isfinite(data[i])], num)
        vmax = np.percentile(data[i][np.isfinite(data[i])], 100-num)
        vmin = max(vmin, 0)
        
        temp = (rgb_img[:, :, i] - vmin) / (vmax - vmin)
        temp[temp < 0.] = 0
        temp[temp > 1.] = 1
        rgb_img[:, :, i] = temp
    ###################

    ##### Image format #####
    plt.style.use(["science", "nature"])
    fig = plt.figure()
    ax = plt.subplot(projection=wcs_out)
    ###################
    
    
    ##### Plot image #####
    im = ax.imshow(rgb_img, origin="lower")
    if colorbar:
        plt.colorbar(im, ax=ax)
    ###################
    
    
    ##### Plot regions #####
    if isinstance(regions, NoneType):
        regions = []
    elif isinstance(regions, str):
        regions = [regions]
    if len(regions) != 0:
        for reg_file in regions:
            try:
                regions = pyregion.open(reg_file)
                target_header = wcs_out.to_header()
                
                ##### Add this if "NAXIS1" not found #####
                target_header["NAXIS1"] = 0
                target_header["NAXIS2"] = 0
                ###################
                
                regions_img = regions.as_imagecoord(target_header)
                patch_list, text_list = regions_img.get_mpl_patches_texts(origin=0)
                pix_transform = ax.get_transform("pixel")
                for p in patch_list:
                    p.set_transform(pix_transform)
                    p.set_clip_on(True)
                    ax.add_patch(p)
                for t in text_list:
                    t.set_transform(pix_transform)
                    t.set_clip_on(True)
                    ax.add_artist(t)
            except Exception as e:
                print(f"Failed to plot regions: {e}")
    ###################
    
    ###### plot setting #####
    ax.set_xlabel("Right Ascension (J2000)")
    ax.set_ylabel("Declination (J2000)")
    pad = 3
    if rotate_yticklabel:
        pad = 0
    ax.coords['dec'].set_ticklabel(rotation=rotate_yticklabel, horizontalalignment='right', rotation_mode='anchor', pad=pad)
    fig.set_size_inches(*fig.get_size_inches()*1.5)
    ########################

    return fig
