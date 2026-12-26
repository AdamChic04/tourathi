import pycolmap,os,sqlite3,struct,sys,time,numpy as np
t=time.time(); db='db2.db'; W={59,82,97,98,139,140,141,145,146,181,183,184,185,186,187}
if sys.argv[1]=='match':
    e=pycolmap.FeatureExtractionOptions(); e.num_threads=6; e.max_image_size=2600; e.sift.max_num_features=9000; e.sift.peak_threshold=.003
    r=pycolmap.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'
    pycolmap.extract_features(db,'ph2',camera_mode=pycolmap.CameraMode.PER_IMAGE,reader_options=r,extraction_options=e); print('features',round(time.time()-t),flush=True)
    c=sqlite3.connect(db)
    for i,n,cam,w,h in c.execute('select i.image_id,i.name,c.camera_id,c.width,c.height from images i join cameras c on i.camera_id=c.camera_id').fetchall():
        k=int(n[:3]); f=.6645*max(w,h) if k in W else 1.0*max(w,h) if k in(0,189) else None
        if f: c.execute('update cameras set params=?,prior_focal_length=1 where camera_id=?',(struct.pack('<4d',f,w/2,h/2,0),cam))
    c.commit(); c.close()
    m=pycolmap.FeatureMatchingOptions(); m.num_threads=6; m.guided_matching=True; m.sift.max_ratio=.85
    pycolmap.match_exhaustive(db,matching_options=m); print('matches',round(time.time()-t),flush=True)
else:
    os.makedirs('sp2',exist_ok=True); o=pycolmap.IncrementalPipelineOptions(); o.num_threads=6; o.min_model_size=3; o.min_num_matches=12
    M=o.mapper; M.init_min_num_inliers=60; M.init_min_tri_angle=4; M.abs_pose_min_num_inliers=14; M.abs_pose_min_inlier_ratio=.12; M.abs_pose_max_error=10; M.filter_max_reproj_error=5
    for k,r in pycolmap.incremental_mapping(db,'ph2','sp2',options=o).items(): print(k,r.num_reg_images(),r.num_points3D(),round(r.compute_mean_reprojection_error(),2),{int(i.name[:3]):(round(i.camera.focal_length/max(i.camera.width,i.camera.height),2),i.num_points3D) for i in r.images.values() if i.has_pose})
    print(round(time.time()-t))
