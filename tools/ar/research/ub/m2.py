import pycolmap,time
t=time.time(); m=pycolmap.FeatureMatchingOptions(); m.num_threads=6; m.guided_matching=True; m.sift.max_ratio=.85
pycolmap.match_exhaustive('db2.db',matching_options=m); print('done',round(time.time()-t))
