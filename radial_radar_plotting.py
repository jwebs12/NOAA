
# Import Modules
import numpy as np
from netCDF4 import Dataset
import pyart
import matplotlib as mpl
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import BoundaryNorm

#---------------------------------------------------------------------------------------------------------
# Radar Location, from netcdf file (ncdump)

# StationLatitude
lat0 = 18.1155555555556
# StationLongitude
lon0 = -66.0780555555556
#---------------------------------------------------------------------------------------------------------
# Open netcdf file for reading
data = Dataset('TJUA20190613_191048_V06.nc', 'r')

# Read data
refl_hi = data['Reflectivity_HI'][:] # High Res
refl = data['Reflectivity'][:]

# Close file
data.close()

#---------------------------------------------------------------------------------------------------------
# Reflectivity_HI(scanR_HI, radialR_HI, gateR_HI)

# Choose a level
refl_hi = refl_hi[1,:,:]
refl = refl[1,:,:]

# missing values = 0 (mask out with nan)
refl_hi[refl_hi <= 0] = np.nan
refl[refl <= 0] = np.nan

#---------------------------------------------------------------------------------------------------------
# PLOT
# set up figure for plotting
fig = plt.figure(facecolor='w',dpi=100,figsize=(15,9))

# Create radar, display objects. Grab x,y
radar = pyart.io.read_nexrad_cdm('TJUA20190613_191048_V06.nc')
display = pyart.graph.RadarMapDisplay(radar)
x,y = display._get_x_y(0,True,None)

# Panel One
ax1 = plt.subplot(111)

# set up a basemap with a lambert conformal projection centered
# on the radar location, extending 1.25 degree in the meridional direction
# and 1.25 degrees in the longitudinal in each direction away from the
# center point.
m = Basemap(projection='lcc',lon_0=lon0,lat_0=lat0,
           llcrnrlat=lat0-1.25,llcrnrlon=lon0-1.25,
           urcrnrlat=lat0+1.25,urcrnrlon=lon0+1.25,resolution='h')

# get the plotting grid into lat/lon coordinates
x0,y0 = m(lon0,lat0)
glons,glats = m((x0+x*1000.), (y0+y*1000.),inverse=True)

# set up the plotting parameters (NWSReflectivity colormap, contour levels,
# and colorbar tick labels)
cmap = plt.get_cmap('pyart_NWSRef')
levs = MaxNLocator().tick_values(0,50) # nbins=15
ticks = np.linspace(0,50,5,endpoint=True)
label = 'Radar Reflectivity Factor ($\mathsf{dBZ}$)'
# define the plot axis to the be axis defined above
ax = ax1

# normalize the colormap based on the levels provided above
norm = mpl.colors.BoundaryNorm(levs,ncolors=cmap.N,clip=True) #256 levs,256

# create a colormesh of the reflectivity using with the plot settings defined above
cs = m.pcolormesh(glons,glats,refl_hi,cmap=cmap,ax=ax,latlon=True)

# add geographic boundaries and lat/lon labels
m.drawparallels(np.arange(15,20,0.5),labels=[1,0,0,0],fontsize=12,
                color='k',ax=ax,linewidth=0.001)
m.drawmeridians(np.arange(-70,-60,1),labels=[0,0,1,0],fontsize=12,
               color='k',ax=ax,linewidth=0.001)
m.drawcounties(linewidth=0.5,color='gray',ax=ax)
m.drawstates(linewidth=1.5,color='k',ax=ax)
m.drawcoastlines(linewidth=1.5,color='k',ax=ax)

# mark the radar location with a black dot
m.scatter(lon0,lat0,marker='o',s=20,color='k',ax=ax,latlon=True)

# add the colorbar axes and create the colorbar based on the settings above
cax = fig.add_axes([0.075,0.075,0.85,0.025])
cbar = plt.colorbar(cs,ticks=ticks,norm=norm,cax=cax,orientation='horizontal')
cbar.set_label(label,fontsize=12)
cbar.ax.tick_params(labelsize=11)

# add a title to the figure
fig.text(0.5,0.92,'San Juan Hi Reflectivity',horizontalalignment='center',fontsize=16)

#-------------------
# display the figure
plt.show()





