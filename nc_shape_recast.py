#!/bin/python

import sys
import os
#import logging 
import netCDF4 as nc 
from argparse import ArgumentParser
from datetime import datetime

#--------------------------------------------------------------------------
# Logging
#logging.basicConfig(filename='nc_shape_recast.log', level=logging.INFO)
# Can do a try and except around the code
# try:
#    code
# except Exception as e:
#    logging.error('Exception occured', exc_info=True)
#or  logging.excpetion('Exception occured')

#--------------------------------------------------------------------------
# Start time 
startTime = datetime.now()

#--------------------------------------------------------------------------
parser = ArgumentParser()
parser.add_argument('-i',help='input netcdf file')
parser.add_argument('-o',help='output netcdf file')

# Parse the arguments and assign 
args = parser.parse_args()

#--------------------------------------------------------------------------
# Emit error if no/incomplete args are given 
if not args.i:
    parser.error('-i (input file path) required') 
if not args.o:
    parser.error('-o (output path) required')

#--------------------------------------------------------------------------
# Input
input_path = args.i
input_dir, basename = os.path.split(input_path)

# Output
output_dir = args.o
output_path = output_dir + basename + '.T'
tmp_path = output_dir + '.tmp/' + basename + '.T'

#--------------------------------------------------------------------------
# Pull list of all 3d variables in the netcdf file (these will be edited)
dataset = nc.Dataset(input_path)
toexclude = [] # list that will be excluded from initial data copy

for name,var in dataset.variables.items():
    if 'isoLevel' in var.dimensions:
        if 'record' in var.dimensions:
            toexclude.append(name)
dataset.close()

#--------------------------------------------------------------------------
# Read in source and destination netcdf files, make copies of vars and edit the 'toexclude' vars
with nc.Dataset(input_path) as src, nc.Dataset(tmp_path, "w") as dst:
    #logging.info('Opened {} as source file path'.format(input_path))
    #logging.info('Opened {} as .tmp destination path'.format(tmp_path))   

    # copy global attributes all at once via dictionary
    dst.setncatts(src.__dict__)
    # copy dimensions
    for name, dimension in src.dimensions.items():
        dst.createDimension(
            name, (len(dimension) if not dimension.isunlimited() else None))
    
    # copy all file data except for the excluded
    for name, variable in src.variables.items():
        if name not in toexclude:
            x = dst.createVariable(name, variable.datatype, variable.dimensions)
            # copy variable attributes all at once via dictionary            
            dst[name].setncatts(src[name].__dict__)
            dst[name][:] = src[name][:]
    
    # create "new" edited variables
    for name, variable in src.variables.items():
        if name in toexclude:
            x = dst.createVariable(name, variable.datatype, ('record','y','x','isoLevel'))
            dst[name].setncatts(src[name].__dict__)
            dst[name][:] = src[name][:].transpose(0,2,3,1)
            # Might want to flip the direction of the isoLevel cordinate

#--------------------------------------------------------------------------
# Move the /.tmp file up when it completes (above)
os.rename(tmp_path,output_path)
#logging.info('Moved {} to {} upon file completion'.format(tmp_path,output_path))
#--------------------------------------------------------------------------
# Completion time
#logging.info('Elapsed time: {}'.format(datetime.now() - startTime))








































#--------------------------------------------------------------------------
"""
# Read in source and destination netcdf files, make copies of vars and edit the 'toexclude' vars

src = nc.Dataset(input_path)
dst = nc.Dataset(tmp_path,'w')

# copy global attributes all at once via dictionary
dst.setncatts(src.__dict__)
# copy dimensions
for name, dimension in src.dimensions.items():
    dst.createDimension(name, (len(dimension) if not dimension.isunlimited() else None))
   
# copy all file data except for the excluded
for name, variable in src.variables.items():
    if name not in toexclude:
        x = dst.createVariable(name, variable.datatype, variable.dimensions)
        # copy variable attributes all at once via dictionary            
        dst[name].setncatts(src[name].__dict__)
        dst[name][:] = src[name][:]
        #print(variable.dimensions)
    
# create "new" edited variables
for name, variable in src.variables.items():
    if name in toexclude:
        x = dst.createVariable(name, variable.datatype, ('record','y','x','isoLevel'))
        dst[name].setncatts(src[name].__dict__)
        dst[name][:] = src[name][:].transpose(0,2,3,1)

# Tmp file location and rename
dst.flush()
os.fsync(dst.fileno())
dst.close()

os.rename(tmp_path, output_path)
"""




















































"""
import sys
import subprocess

# '/public/data/grids/gfs/0p5deg/netcdf/'
mypath = '/home/weber/scripts/files/'
# Get listing of all .nc files in the dir
nc_files = [f for f in listdir(mypath) if isfile(join(mypath,f))]

# Test sample of .nc files
nc_files = nc_files[0:3]

#----------------------------------------------------------------------
for nc_file in nc_files: 
    # cdl file
    cdl_file = nc_file + '.cdl'
    # File path strings
    nc_file_path = mypath + nc_file
    cdl_file_path = mypath + cdl_file
    # Run ncdump command line 
    subprocess.call(['ncdump', nc_file_path, '>', cdl_file_path],shell=False)
"""

