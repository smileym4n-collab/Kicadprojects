import AppKit
// usage: plot <data.txt> <out.png> <title> <fundamental Hz> <subtitle>
// data.txt: line 1 "THD THD+N", line 2 harmonics H2.. in dB re DAC FS, then "freq dB-re-DAC-FS" per line
let args = CommandLine.arguments
let fund = Double(args[4])!
let lines = try! String(contentsOfFile: args[1], encoding: .utf8).split(separator: "\n")
let hdr = lines[0].split(separator: " ").map { Double($0)! }
let harm = lines[1].split(separator: " ").map { Double($0)! }
var pts: [(Double, Double)] = []
for l in lines.dropFirst(2) { let p = l.split(separator: " "); pts.append((Double(p[0])!, Double(p[1])!)) }
let W = 1400.0, H = 760.0, L = 90.0, R = 30.0, T = 110.0, B = 70.0
let fmin = 20.0, fmax = 24000.0, ymin = -150.0, ymax = 0.0
func X(_ f: Double) -> Double { L + (log10(f) - log10(fmin)) / (log10(fmax) - log10(fmin)) * (W - L - R) }
func Y(_ v: Double) -> Double { B + (v - ymin) / (ymax - ymin) * (H - T - B) }
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSColor.white.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
func text(_ s: String, _ x: Double, _ y: Double, size: Double = 14, bold: Bool = false, color: NSColor = .black, align: Int = 0) {
    let font = bold ? NSFont.boldSystemFont(ofSize: size) : NSFont.systemFont(ofSize: size)
    let a: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: color]
    let w = (s as NSString).size(withAttributes: a).width
    (s as NSString).draw(at: NSPoint(x: x - (align == 1 ? w / 2 : align == 2 ? w : 0), y: y), withAttributes: a)
}
// grid
NSColor(white: 0.88, alpha: 1).setStroke()
for dec in [10.0, 100.0, 1000.0, 10000.0] { for k in 1...9 { let f = dec * Double(k); if f < fmin || f > fmax { continue }
    let p = NSBezierPath(); p.move(to: NSPoint(x: X(f), y: Y(ymin))); p.line(to: NSPoint(x: X(f), y: Y(ymax))); p.lineWidth = k == 1 ? 1.2 : 0.6; p.stroke() } }
for v in stride(from: ymin, through: ymax, by: 10) { let p = NSBezierPath(); p.move(to: NSPoint(x: X(fmin), y: Y(v))); p.line(to: NSPoint(x: X(fmax), y: Y(v))); p.lineWidth = 0.6; p.stroke()
    text(String(format: "%.0f", v), L - 10, Y(v) - 8, size: 13, color: .darkGray, align: 2) }
for (f, s) in [(20.0, "20"), (50, "50"), (100, "100"), (200, "200"), (500, "500"), (1000, "1k"), (2000, "2k"), (5000, "5k"), (10000, "10k"), (20000, "20k")] { text(s, X(f), B - 24, size: 13, color: .darkGray, align: 1) }
text("Frequency (Hz)", (L + W - R) / 2, 14, size: 14, align: 1)
// y label (rotated)
let ctx = NSGraphicsContext.current!.cgContext
ctx.saveGState(); ctx.translateBy(x: 26, y: (B + H - T) / 2); ctx.rotate(by: .pi / 2)
text("dB re DAC full scale (2 Vrms)", 0, 0, size: 14, align: 1); ctx.restoreGState()
// trace: max per pixel column
var cols: [Int: Double] = [:]
for (f, v) in pts where f >= fmin && f <= fmax { let c = Int(X(f)); cols[c] = max(cols[c] ?? -999, v) }
let path = NSBezierPath(); var first = true
for c in cols.keys.sorted() { let v = max(cols[c]!, ymin); let pt = NSPoint(x: Double(c), y: Y(v)); if first { path.move(to: pt); first = false } else { path.line(to: pt) } }
NSColor(calibratedRed: 0.1, green: 0.35, blue: 0.75, alpha: 1).setStroke(); path.lineWidth = 1.1; path.stroke()
// harmonic labels
for (i, hv) in harm.prefix(4).enumerated() { let n = i + 2; let f = fund * Double(n)
    text(String(format: "H%d %.0f", n, hv), X(f), Y(hv) + 8 + Double(i % 2) * 16, size: 12, color: NSColor(calibratedRed: 0.75, green: 0.1, blue: 0.1, alpha: 1), align: 1) }
// frame
NSColor.gray.setStroke(); NSBezierPath(rect: NSRect(x: L, y: B, width: W - L - R, height: H - T - B)).stroke()
// titles
text(args[3], W / 2, H - 42, size: 22, bold: true, align: 1)
text(String(format: "THD %.1f dB   ·   THD+N %.1f dB   ·   ", hdr[0], hdr[1]) + args[5], W / 2, H - 72, size: 14, color: .darkGray, align: 1)
NSGraphicsContext.current = nil
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
