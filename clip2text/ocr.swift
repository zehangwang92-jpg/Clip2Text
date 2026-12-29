import Foundation
import Vision

var pages = [[String]]()
for argument in CommandLine.arguments.dropFirst() {
    let lines: [String] = try autoreleasepool {
        let image = URL(fileURLWithPath: argument)
        let reader = VNRecognizeTextRequest()
        reader.recognitionLanguages = ["zh-Hans", "en-US"]
        reader.recognitionLevel = .accurate
        reader.usesLanguageCorrection = false
        let handler = VNImageRequestHandler(url: image, options: [:])
        try handler.perform([reader])
        return (reader.results ?? []).compactMap { observation in
            observation.topCandidates(1).first?.string
        }
    }
    pages.append(lines)
}
FileHandle.standardOutput.write(try JSONEncoder().encode(pages))
