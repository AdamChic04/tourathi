import pycolmap,os,shutil,sys,time,json
t=time.time(); step=sys.argv[1]; db='db.db'
if step=='match':
    if os.path.exists(db): os.remove(db)
    e=pycolmap.FeatureExtractionOptions(); e.num_threads=6; e.max_image_size=2000; e.sift.max_num_features=8000; e.sift.peak_threshold=.003
    r=pycolmap.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'
    pycolmap.extract_features(db,'ph1',camera_mode=pycolmap.CameraMode.PER_IMAGE,reader_options=r,extraction_options=e); print('features',round(time.time()-t),flush=True)
    m=pycolmap.FeatureMatchingOptions(); m.num_threads=6; m.guided_matching=True
    pycolmap.match_exhaustive(db,matching_options=m); print('matches',round(time.time()-t),flush=True)
if step=='map':
    os.makedirs('sp',exist_ok=True); o=pycolmap.IncrementalPipelineOptions(); o.num_threads=6; o.min_model_size=3
    M=pycolmap.incremental_mapping(db,'ph1','sp',options=o)
    for k,r in M.items(): print(k,r.num_reg_images(),r.num_points3D(),round(r.compute_mean_reprojection_error(),2),sorted(int(i.name[:3]) for i in r.images.values() if i.has_pose))
    print(round(time.time()-t))
