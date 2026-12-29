// Pairs frames and a still into a Live Photo the Lock Screen will play.
// livephoto <frames dir with 000.png...> <still.png> <key frame> <fps> <output path without extension>
import AVFoundation
import ImageIO
import UniformTypeIdentifiers
import VideoToolbox

enum LivePhotoError: Error { case writerFailed(Error?) }

func load(_ path: String) -> CGImage {
    let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil)!
    return CGImageSourceCreateImageAtIndex(s, 0, nil)!
}
let a = CommandLine.arguments
let dir = a[1], still = load(a[2]), key = Int(a[3])!, fps = Int32(a[4])!, out = a[5]
let names = try FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasSuffix(".png") }.sorted()
let first = load("\(dir)/\(names[0])"), w = first.width, h = first.height
let id = UUID().uuidString

let mov = URL(fileURLWithPath: out + ".mov"), heic = URL(fileURLWithPath: out + ".heic")
try? FileManager.default.removeItem(at: mov)
let writer = try AVAssetWriter(outputURL: mov, fileType: .mov)
let item = AVMutableMetadataItem()
item.identifier = .quickTimeMetadataContentIdentifier
item.dataType = kCMMetadataBaseDataType_UTF8 as String
item.value = id as NSString
writer.metadata = [item]
let video = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.hevc, AVVideoWidthKey: w, AVVideoHeightKey: h,
    AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                                AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                                AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 14_000_000,
                                      AVVideoProfileLevelKey: kVTProfileLevel_HEVC_Main_AutoLevel as String,
                                      AVVideoExpectedSourceFrameRateKey: fps, AVVideoMaxKeyFrameIntervalKey: fps,
                                      AVVideoAllowFrameReorderingKey: false]])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: video, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
let infoFormat = try LivePhotoMetadata.infoFormatDescription(), stillFormat = try LivePhotoMetadata.stillFormatDescription()
let info = AVAssetWriterInput(mediaType: .metadata, outputSettings: nil, sourceFormatHint: infoFormat)
let mark = AVAssetWriterInput(mediaType: .metadata, outputSettings: nil, sourceFormatHint: stillFormat)
for i in [video, info, mark] { i.expectsMediaDataInRealTime = false; precondition(writer.canAdd(i)); writer.add(i) }
for i in [info, mark] {     // both describe the video track, as in the camera's files
    let kind = AVAssetTrack.AssociationType.metadataReferent.rawValue
    if i.canAddTrackAssociation(withTrackOf: video, type: kind) { i.addTrackAssociation(withTrackOf: video, type: kind) }
}
guard writer.startWriting() else { fatalError("\(writer.error!)") }
writer.startSession(atSourceTime: .zero)
func time(_ n: Int) -> CMTime { CMTimeConvertScale(CMTime(value: CMTimeValue(n), timescale: fps), timescale: 600, method: .roundHalfAwayFromZero) }
let moment = try LivePhotoMetadata.stillSample(format: stillFormat, at: time(key))
precondition(mark.append(moment))
mark.markAsFinished()
for (n, name) in names.enumerated() {
    let image = load("\(dir)/\(name)")
    var b: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &b)
    let p = b!
    CVPixelBufferLockBaseAddress(p, [])
    let c = CGContext(data: CVPixelBufferGetBaseAddress(p), width: w, height: h, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(p),
                      space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    c.draw(image, in: CGRect(x: 0, y: 0, width: w, height: h))
    CVPixelBufferUnlockBaseAddress(p, [])
    while !video.isReadyForMoreMediaData { usleep(2000) }
    precondition(adaptor.append(p, withPresentationTime: time(n)), "\(String(describing: writer.error))")
    while !info.isReadyForMoreMediaData { usleep(2000) }
    let record = try LivePhotoMetadata.infoSample(format: infoFormat, at: time(n), duration: time(1))
    precondition(info.append(record))
}
video.markAsFinished(); info.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
guard writer.status == .completed else { fatalError("\(String(describing: writer.error))") }

let d = CGImageDestinationCreateWithURL(heic as CFURL, UTType.heic.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(d, still, [kCGImagePropertyMakerAppleDictionary: ["17": id], kCGImageDestinationLossyCompressionQuality: 0.88] as CFDictionary)
precondition(CGImageDestinationFinalize(d))
print("\(out) \(names.count) frames \(w)x\(h), still \(still.width)x\(still.height) at \(time(key).seconds)s")
