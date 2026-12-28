#import "TRVisualLocalizer.h"
#if __has_include(<opencv2/core.hpp>)
#import <opencv2/core.hpp>
#import <opencv2/imgproc.hpp>
#import <opencv2/features2d.hpp>
#import <opencv2/calib3d.hpp>
#include <algorithm>
#include <cmath>
#include <map>
#include <set>
#include <vector>

namespace {
struct Reference {
    std::vector<cv::Point3f> points;
    cv::Ptr<cv::FlannBasedMatcher> matcher;
};
struct Answer {
    cv::Mat R, t;
    int count = 0;
    double error = 0;
};
static Answer solve(const std::vector<cv::Point3f>& model,
                    const std::vector<cv::Point2f>& image,
                    const cv::Mat& K, int w, int h) {
    Answer out;
    if(model.size()<32 || model.size()!=image.size()) return out;
    const double scale=std::min(w/640.0,1.5);
    cv::Mat r,t,inliers;
    if(!cv::solvePnPRansac(model,image,K,cv::noArray(),r,t,false,300,4*scale,.995,inliers,cv::SOLVEPNP_SQPNP)) return out;
    const int n=(int)inliers.total();
    if(n<32 || n<model.size()*.35) return out;
    std::vector<cv::Point3f> a;std::vector<cv::Point2f> b;
    for(int i=0;i<n;i++){int index=inliers.at<int>(i);a.push_back(model[index]);b.push_back(image[index]);}
    cv::Rect2f box=cv::boundingRect(b);
    if(box.width<w*.12 || box.height<h*.10) return out;
    cv::solvePnPRefineLM(a,b,K,cv::noArray(),r,t);
    cv::Mat R;cv::Rodrigues(r,R);
    std::vector<cv::Point2f> projected;cv::projectPoints(a,r,t,K,cv::noArray(),projected);
    std::vector<double> errors;
    for(int i=0;i<n;i++){
        double depth=R.at<double>(2,0)*a[i].x+R.at<double>(2,1)*a[i].y+R.at<double>(2,2)*a[i].z+t.at<double>(2);
        if(!std::isfinite(depth)||depth<=0) return out;
        errors.push_back(cv::norm(projected[i]-b[i]));
    }
    std::sort(errors.begin(),errors.end());
    double e=errors[n/2];
    if(!std::isfinite(e)||e>2.5*scale) return out;
    for(int i=0;i<3;i++) if(!std::isfinite(t.at<double>(i))) return out;
    out.R=R;out.t=t;out.count=n;out.error=e;return out;
}
}
@implementation TRVisualLocalizer {
    std::vector<Reference> _refs;
    cv::Ptr<cv::SIFT> _sift;
}
- (instancetype)initWithMapData:(NSData *)data {
    if(!(self=[super init])) return nil;
    @try {
        try {
            NSDictionary *root=[NSJSONSerialization JSONObjectWithData:data options:0 error:nullptr];
            NSArray *references=root[@"references"];
            if(![references isKindOfClass:NSArray.class]||references.count<1||references.count>32) return nil;
            for(NSDictionary *entry in references){
                NSArray *xyz=entry[@"xyz"];
                NSString *b64=entry[@"descriptors"];
                if(![xyz isKindOfClass:NSArray.class]||xyz.count<30||xyz.count>5000||
                   ![b64 isKindOfClass:NSString.class]) return nil;
                NSData *d=[[NSData alloc] initWithBase64EncodedString:b64 options:0];
                if(d.length!=xyz.count*128) return nil;
                Reference ref;ref.points.reserve(xyz.count);
                for(NSArray *p in xyz){
                    if(![p isKindOfClass:NSArray.class]||p.count!=3) return nil;
                    const float x=[p[0] floatValue],y=[p[1] floatValue],z=[p[2] floatValue];
                    if(!std::isfinite(x)||!std::isfinite(y)||!std::isfinite(z)) return nil;
                    ref.points.emplace_back(x,y,z);
                }
                cv::Mat packed((int)xyz.count,128,CV_8U,const_cast<void*>(d.bytes)),floats;
                packed.convertTo(floats,CV_32F);
                ref.matcher=cv::FlannBasedMatcher::create();
                ref.matcher->add(std::vector<cv::Mat>{floats});ref.matcher->train();
                _refs.push_back(std::move(ref));
            }
            _sift=cv::SIFT::create(2200,3,.018);
            return self;
        } catch(const cv::Exception&) { return nil; } catch(...) { return nil; }
    } @catch(NSException *ex) { return nil; }
}
- (NSArray<NSNumber *> *)locatePixelBuffer:(CVPixelBufferRef)buffer
   fx:(double)fx fy:(double)fy cx:(double)cx cy:(double)cy {
    if(!buffer||CVPixelBufferGetPlaneCount(buffer)<1||fx<=0||fy<=0) return nil;
    try {
        if(CVPixelBufferLockBaseAddress(buffer,kCVPixelBufferLock_ReadOnly)!=kCVReturnSuccess) return nil;
        cv::Mat gray; int w=(int)CVPixelBufferGetWidthOfPlane(buffer,0),h=(int)CVPixelBufferGetHeightOfPlane(buffer,0);
        try {
            cv::Mat raw(h,w,CV_8UC1,CVPixelBufferGetBaseAddressOfPlane(buffer,0),CVPixelBufferGetBytesPerRowOfPlane(buffer,0));
            double scale=std::min(1.0,960.0/std::max(w,h));
            cv::resize(raw,gray,cv::Size(),scale,scale,cv::INTER_AREA);
        } catch(...) { CVPixelBufferUnlockBaseAddress(buffer,kCVPixelBufferLock_ReadOnly); return nil; }
        CVPixelBufferUnlockBaseAddress(buffer,kCVPixelBufferLock_ReadOnly);
        double sx=gray.cols/(double)w,sy=gray.rows/(double)h;
        cv::Mat K=(cv::Mat_<double>(3,3)<<fx*sx,0,cx*sx,0,fy*sy,cy*sy,0,0,1);
        std::vector<cv::KeyPoint> keys;cv::Mat descriptors;
        _sift->detectAndCompute(gray,cv::noArray(),keys,descriptors);
        if(descriptors.rows<32) return nil;
        Answer best;
        std::map<int,std::pair<cv::Point3f,float>> pooled;
        auto tryGroup=[&](const std::vector<cv::Point3f>& p,const std::vector<cv::Point2f>& q){
            Answer a=solve(p,q,K,gray.cols,gray.rows);
            if(a.count>best.count || (a.count==best.count && a.count>0 && a.error<best.error)) best=a;
        };
        for(const auto &ref:_refs){
            std::vector<std::vector<cv::DMatch>> pairs;ref.matcher->knnMatch(descriptors,pairs,2);
            std::vector<cv::DMatch> good;
            for(auto &pair:pairs) if(pair.size()==2 && pair[0].distance<.76f*pair[1].distance) good.push_back(pair[0]);
            std::sort(good.begin(),good.end(),[](auto a,auto b){return a.distance<b.distance;});
            std::set<int> used;std::vector<cv::Point3f> p;std::vector<cv::Point2f> q;
            for(auto m:good) if(used.insert(m.trainIdx).second){
                auto point=ref.points[m.trainIdx];p.push_back(point);q.push_back(keys[m.queryIdx].pt);
                auto it=pooled.find(m.queryIdx);
                if(it==pooled.end()||it->second.second>m.distance) pooled[m.queryIdx]={point,m.distance};
            }
            tryGroup(p,q);
        }
        if(pooled.size()>=32){
            std::vector<cv::Point3f> p;std::vector<cv::Point2f> q;
            for(auto &item:pooled){p.push_back(item.second.first);q.push_back(keys[item.first].pt);}
            tryGroup(p,q);
        }
        if(best.count<32) return nil;
        NSMutableArray<NSNumber*> *value=[NSMutableArray arrayWithCapacity:14];
        for(int row=0;row<3;row++) for(int col=0;col<3;col++) [value addObject:@(best.R.at<double>(row,col))];
        for(int i=0;i<3;i++) [value addObject:@(best.t.at<double>(i))];
        [value addObject:@(best.count)];[value addObject:@(best.error)];
        return value;
    } catch(const cv::Exception&) { return nil; } catch(...) { return nil; }
}
@end
#else
@implementation TRVisualLocalizer
- (instancetype)initWithMapData:(NSData *)data { return nil; }
- (NSArray<NSNumber *> *)locatePixelBuffer:(CVPixelBufferRef)buffer fx:(double)fx fy:(double)fy cx:(double)cx cy:(double)cy {return nil;}
@end
#endif
