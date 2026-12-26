import pycolmap,os,shutil,time
t=time.time(); NEW=[110,114,115,116,117,121,122,124,127,130,131,132,134,135,137,138,140,143,144,146,148,150,153,156,157,158,161,169,171,173,182,183,184,190,194,195,196,198,199,200,203,205,206,207,210,212,217,228,229,230,232,233,234,239,242,243,245,252,256,260,261,262,270,271,272,277,278,279,280,281,284,286,287,288,289,290,291,292,297,302,303,304,306]
os.makedirs('ph2',exist_ok=True)
for k in NEW:
    if os.path.exists(f'ph/{k:03d}.jpg'): shutil.copy(f'ph/{k:03d}.jpg','ph2/')
if os.path.exists('db2.db'): os.remove('db2.db')
e=pycolmap.FeatureExtractionOptions(); e.num_threads=6; e.max_image_size=1600; e.sift.max_num_features=6000; e.sift.peak_threshold=.004
r=pycolmap.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'; pycolmap.extract_features('db2.db','ph2',camera_mode=pycolmap.CameraMode.PER_IMAGE,reader_options=r,extraction_options=e); print('features',len(os.listdir('ph2')),round(time.time()-t))
