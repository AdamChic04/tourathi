"""Private holdout photo audit for TouRathi landmark maps (not an AR tracking test).
Prep: python field_photo_audit.py prepare --archives ZIP ZIP ... --manifest manifest.json --out private_audit
Audit: python field_photo_audit.py recognize --manifest private_audit/samples.json --map assets/ar/jerash-nymphaeum/landmarks.json --out report.json
Dependencies: Pillow/numpy; OpenCV for recognize only. No files uploaded.
"""
import argparse, base64, hashlib, io, json, zipfile
from pathlib import Path
from PIL import Image, ImageOps

def prepare(archives, manifest, out):
    labels=json.loads(Path(manifest).read_text(encoding='utf-8'))
    target=Path(out);target.mkdir(parents=True,exist_ok=True)
    seen=set();samples=[];total=0
    for archive in archives:
        with zipfile.ZipFile(archive) as z:
            for entry in z.infolist():
                if entry.is_dir() or not entry.filename.lower().endswith(('.jpg','.jpeg','.png')):continue
                total+=1
                data=z.read(entry);sha=hashlib.sha256(data).hexdigest()
                if sha in seen:continue
                seen.add(sha)
                if sha not in labels:continue
                with Image.open(io.BytesIO(data)) as im:
                    im=ImageOps.exif_transpose(im)
                    w,h=im.size
                # Preserve camera bytes and do not add synthetic image transformations.
                p=target/(sha+'.jpg');p.write_bytes(data)
                samples.append({'file':p.name,'sha256':sha,'expected':labels[sha],'width':w,'height':h})
    missing=set(labels)-{s['sha256'] for s in samples}
    if missing:raise ValueError(f'{len(missing)} labelled photographs missing')
    report={'total_images':total,'unique_images':len(seen),'duplicate_images':total-len(seen),'samples':samples}
    (target/'samples.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({**{k:v for k,v in report.items() if k!='samples'},'labelled_samples':len(samples),'positives':sum(s['expected']=='target' for s in samples),'negatives':sum(s['expected']=='other' for s in samples)}))

def recognize(manifest,map_path,out):
    import cv2 as cv
    import numpy as np
    cv.setRNGSeed(42)
    refs=[]
    for item in json.loads(Path(map_path).read_text())['references']:
        xyz=np.asarray(item['xyz'],np.float32)
        desc=np.frombuffer(base64.b64decode(item['descriptors']),np.uint8).reshape(-1,128).astype(np.float32)
        matcher=cv.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=64));matcher.add([desc]);matcher.train()
        refs.append((xyz,matcher))
    sift=cv.SIFT_create(2200,3,.018)
    manifest=Path(manifest);samples=json.loads(manifest.read_text())['samples'];results=[]
    for sample in samples:
        with Image.open(manifest.parent/sample['file']) as im:
            im=ImageOps.exif_transpose(im).convert('L')
            im.thumbnail((960,960),Image.Resampling.BOX)
            grey=np.asarray(im)
        h,w=grey.shape
        key,desc=sift.detectAndCompute(grey,None)
        best=None
        if desc is not None and len(desc)>=30:
            points=np.asarray([k.pt for k in key],np.float32);pooled={};groups=[]
            for xyz,matcher in refs:
                pairs=matcher.knnMatch(desc,k=2)
                good=sorted((p[0] for p in pairs if len(p)==2 and p[0].distance<.76*p[1].distance),key=lambda m:m.distance)
                used=set();unique=[]
                for m in good:
                    if m.trainIdx in used:continue
                    used.add(m.trainIdx);unique.append(m)
                    if m.queryIdx not in pooled or pooled[m.queryIdx][1]>m.distance:pooled[m.queryIdx]=(xyz[m.trainIdx],m.distance)
                groups.append((np.asarray([xyz[m.trainIdx] for m in unique],np.float32),np.asarray([points[m.queryIdx] for m in unique],np.float32)))
            groups.append((np.asarray([v[0] for v in pooled.values()],np.float32),np.asarray([points[i] for i in pooled],np.float32)))
            for model,pixels in groups:
                if len(model)<32:continue
                # WhatsApp removes intrinsics. Explore plausible focal lengths, not a calibrated pose.
                for long_fov in (55,65,75,90,105):
                    focal=max(w,h)/(2*np.tan(np.deg2rad(long_fov/2)))
                    K=np.array([[focal,0,w/2],[0,focal,h/2],[0,0,1]],np.float64)
                    scale=min(w/640,1.5)
                    ok,r,t,inliers=cv.solvePnPRansac(model,pixels,K,None,iterationsCount=300,reprojectionError=4*scale,confidence=.995,flags=cv.SOLVEPNP_SQPNP)
                    if not ok or inliers is None:continue
                    ix=inliers.ravel()
                    if len(ix)<32 or len(ix)<.35*len(model):continue
                    if np.ptp(pixels[ix,0])<w*.12 or np.ptp(pixels[ix,1])<h*.10:continue
                    r,t=cv.solvePnPRefineLM(model[ix],pixels[ix],K,None,r,t)
                    p,_=cv.projectPoints(model[ix],r,t,K,None)
                    error=float(np.median(np.linalg.norm(p.reshape(-1,2)-pixels[ix],axis=1)))
                    if not np.isfinite(error) or error>2.5*scale:continue
                    R,_=cv.Rodrigues(r)
                    if np.any((R@model[ix].T+t)[2]<=0):continue
                    candidate={'inliers':len(ix),'median_error_pixels':error,'assumed_long_fov':long_fov}
                    if best is None or (candidate['inliers'],-error)>(best['inliers'],-best['median_error_pixels']):best=candidate
        results.append({'sha256':sample['sha256'],'expected':sample['expected'],'candidate_pose':best})
    report={'method':'uncalibrated still-photo SIFT/PnP screen; no gravity or live ARCore anchor validation','results':results,
            'target_matches':sum(x['expected']=='target' and x['candidate_pose'] is not None for x in results),
            'target_total':sum(x['expected']=='target' for x in results),
            'other_matches':sum(x['expected']=='other' and x['candidate_pose'] is not None for x in results),
            'other_total':sum(x['expected']=='other' for x in results)}
    Path(out).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='results'}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();subs=parser.add_subparsers(dest='command',required=True)
    p=subs.add_parser('prepare');p.add_argument('--archives',nargs='+',required=True);p.add_argument('--manifest',required=True);p.add_argument('--out',required=True)
    p=subs.add_parser('recognize');p.add_argument('--manifest',required=True);p.add_argument('--map',required=True);p.add_argument('--out',required=True)
    a=parser.parse_args()
    if a.command=='prepare':prepare(a.archives,a.manifest,a.out)
    else:recognize(a.manifest,a.map,a.out)
