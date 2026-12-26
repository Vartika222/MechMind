// Prints the text in a picture: swift screen-text.swift <file>
import Foundation
import Vision

let request = VNRecognizeTextRequest()
let picture = URL(fileURLWithPath: CommandLine.arguments[1])
try VNImageRequestHandler(url: picture).perform([request])
for line in request.results ?? [] {
  print(line.topCandidates(1).first?.string ?? "")
}
