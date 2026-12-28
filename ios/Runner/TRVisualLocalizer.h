#import <Foundation/Foundation.h>
#import <CoreVideo/CoreVideo.h>
NS_ASSUME_NONNULL_BEGIN
@interface TRVisualLocalizer : NSObject
- (nullable instancetype)initWithMapData:(NSData *)data;
/// Model-to-OpenCV camera transform (row-major 3x3, xyz), then inlier count and median px.
- (nullable NSArray<NSNumber *> *)locatePixelBuffer:(CVPixelBufferRef)buffer
   fx:(double)fx fy:(double)fy cx:(double)cx cy:(double)cy
   NS_SWIFT_NAME(locate(pixelBuffer:fx:fy:cx:cy:));
@end
NS_ASSUME_NONNULL_END
