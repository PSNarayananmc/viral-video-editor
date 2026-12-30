// One mask per object Apple Vision finds in a frame (its foreground instances), for building static object masks on a locked shot.
//   tools/instances <in.jpg> <out-dir> [ev=2]   -> out-dir/inst-1.png, inst-2.png… (8-bit grey, full size)
import Foundation
import Vision
import CoreImage
let src = CIImage(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1]))!
let outDir = URL(fileURLWithPath: CommandLine.arguments[2])
let ev = CommandLine.arguments.count > 3 ? Double(CommandLine.arguments[3])! : 2.0
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let ctx = CIContext(), gray = CGColorSpace(name: CGColorSpace.linearGray)!
let cg = ctx.createCGImage(src.applyingFilter("CIExposureAdjust", parameters: ["inputEV": ev]), from: src.extent)!
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
let req = VNGenerateForegroundInstanceMaskRequest()
try handler.perform([req])
guard let obs = req.results?.first else { print("no instances"); exit(0) }
print("instances:", obs.allInstances.map { $0 })
for i in obs.allInstances {
  let pb = try obs.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: handler)
  try ctx.writePNGRepresentation(of: CIImage(cvPixelBuffer: pb).cropped(to: src.extent), to: outDir.appendingPathComponent("inst-\(i).png"), format: .L8, colorSpace: gray)
}
