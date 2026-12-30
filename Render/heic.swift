import Foundation
import ImageIO
import UniformTypeIdentifiers
// heic <quality opaque> <quality alpha> : reads "in<TAB>out" lines from stdin, converts them in parallel
let q=(Double(CommandLine.arguments[1])!,Double(CommandLine.arguments[2])!)
var jobs:[(String,String)]=[]; while let l=readLine(){ let p=l.components(separatedBy:"\t"); if p.count==2 {jobs.append((p[0],p[1]))} }
let bad=NSLock(); var failed=0
DispatchQueue.concurrentPerform(iterations:jobs.count){ i in autoreleasepool {
  let (a,b)=jobs[i]; var ok=false
  if let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:a) as CFURL,nil), let im=CGImageSourceCreateImageAtIndex(s,0,nil),
     let d=CGImageDestinationCreateWithURL(URL(fileURLWithPath:b) as CFURL,UTType.heic.identifier as CFString,1,nil) {
    let alpha = ![.none,.noneSkipLast,.noneSkipFirst].contains(im.alphaInfo)
    CGImageDestinationAddImage(d,im,[kCGImageDestinationLossyCompressionQuality:alpha ? q.1:q.0] as CFDictionary); ok=CGImageDestinationFinalize(d) }
  if !ok { bad.lock(); failed+=1; print("failed",a); bad.unlock() } } }
print("converted",jobs.count-failed,"failed",failed)
