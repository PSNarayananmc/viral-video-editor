// Subject masks for dark shots: each frame is brightened (EV) before Apple Vision's subject lift; if no subject is found,
// person segmentation (accurate) is used; if that fails too, the mask is black.
//   tools/fgmask2 <in-dir of jpg> <out-dir> [ev=2] [person]   (person = skip the subject lift)  -> one 8-bit grey PNG per frame
import Foundation
import Vision
import CoreImage
let inDir = URL(fileURLWithPath: CommandLine.arguments[1]), outDir = URL(fileURLWithPath: CommandLine.arguments[2])
let ev = CommandLine.arguments.count > 3 ? Double(CommandLine.arguments[3])! : 2.0
let personOnly = CommandLine.arguments.count > 4 && CommandLine.arguments[4] == "person"
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter { $0.hasSuffix(".jpg") }.sorted()
let ctx = CIContext(), gray = CGColorSpace(name: CGColorSpace.linearGray)!
var lift = 0, person = 0, none = 0
for f in files {
  guard let src = CIImage(contentsOf: inDir.appendingPathComponent(f)) else { continue }
  let bright = src.applyingFilter("CIExposureAdjust", parameters: ["inputEV": ev])
  guard let cg = ctx.createCGImage(bright, from: src.extent) else { continue }
  let handler = VNImageRequestHandler(cgImage: cg, options: [:])
  let out = outDir.appendingPathComponent(f.replacingOccurrences(of: ".jpg", with: ".png"))
  var mask: CIImage? = nil
  let req = VNGenerateForegroundInstanceMaskRequest()
  if !personOnly { try? handler.perform([req]) }
  if !personOnly, let obs = req.results?.first, let pb = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler) {
    mask = CIImage(cvPixelBuffer: pb); lift += 1
  } else {
    let pr = VNGeneratePersonSegmentationRequest(); pr.qualityLevel = .accurate; pr.outputPixelFormat = kCVPixelFormatType_OneComponent8
    try? handler.perform([pr])
    if let pb = pr.results?.first?.pixelBuffer {
      let m = CIImage(cvPixelBuffer: pb)
      mask = m.transformed(by: CGAffineTransform(scaleX: src.extent.width / m.extent.width, y: src.extent.height / m.extent.height)); person += 1
    }
  }
  let img = mask ?? CIImage(color: .black).cropped(to: src.extent)
  if mask == nil { none += 1 }
  try ctx.writePNGRepresentation(of: img.cropped(to: src.extent), to: out, format: .L8, colorSpace: gray)
}
print("masks: lift \(lift), person \(person), none \(none)")
