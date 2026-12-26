import pycolmap,os,time
t=time.time(); db='m.db'
if os.path.exists(db): os.remove(db)
e=pycolmap.FeatureExtractionOptions(); e.num_threads=6; e.max_image_size=2000; e.sift.max_num_features=8000; e.sift.peak_threshold=.002
r=pycolmap.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'
pycolmap.extract_features(db,'ph',camera_mode=pycolmap.CameraMode.PER_IMAGE,reader_options=r,extraction_options=e)
m=pycolmap.FeatureMatchingOptions(); m.num_threads=6; m.guided_matching=True; pycolmap.match_exhaustive(db,matching_options=m)
import sqlite3
c=sqlite3.connect(db); ID={i:n[:3] for i,n in c.execute('select image_id,name from images')}
for p,n in c.execute('select pair_id,rows from two_view_geometries order by rows desc'):
    b=p%2147483647; a=(p-b)//2147483647; print(ID[a],ID[b],n)
print(round(time.time()-t))
