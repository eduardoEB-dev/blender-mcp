import sys,numpy as np
from scipy.ndimage import distance_transform_edt
d=np.load(sys.argv[1]);a=d['safe'];h=float(d['h'])
phi=(distance_transform_edt(a)-distance_transform_edt(~a))*h
np.savez_compressed(sys.argv[2],phi=phi)
