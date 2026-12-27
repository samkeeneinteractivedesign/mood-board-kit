// Facts about images, so nobody has to guess them.
// Usage, from mood-board/:
//   swiftc -O tools/pixels.swift -o /tmp/pixels
//   /tmp/pixels crop IN OUT x0 y0 x1 y1 [zoom]   zoom is nearest-neighbour
//   /tmp/pixels measure FILE... [--out DIR]      one JSON object per line, or one file each, DIR/NAME.json
//     accents: hex is the vivid core of the mark, percent counts its softer pixels too, at is [left, top, right, bottom] boxes, fullest first
//   /tmp/pixels compare REF FILE...              rough closeness, 1 is identical. Not a taste score.
import AppKit
import CryptoKit
let version = "pixels 2"  // raise it when measure can give different numbers
// Everything that changes what `measure` says. All of it is saved with the results. Distances are in Lab, px are the image's own.
struct Settings {
  let colour_bits = 5, area_merge_distance = 14.0, area_most = 6
  let accent_min_chroma = 38.0, accent_min_solid_px = 4  // of the 9 around and including it, how many must match
  let core_reach_px = 2, core_min_strength = 0.9         // a core pixel is nearly as vivid as the best within reach
  let accent_vivid_share = 0.05                          // the part of the core that gives the hex
  let accent_min_distance = 18.0, accent_min_hue_degrees = 15.0, accent_min_lightness = 35.0  // nearer than the first, or than both others, is the same accent
  let accent_min_share = 0.00008, accent_most = 12
  let box_tile_px = 12, box_min_share = 0.02, box_most = 6
  let ink_min_distance = 18.0, edge_min_lightness = 10.0
  let row_smooth_px = 8, row_min_px = 2, row_max_px = 24, row_min_strength = 0.35
}
let S = Settings()
struct Img { var w = 0, h = 0; var d = [UInt8]() }
func cg(_ p: String) -> CGImage {
  guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil), let i = CGImageSourceCreateImageAtIndex(s, 0, nil) else { fatalError("cannot read \(p)") }
  return i
}
func load(_ p: String) -> Img {
  let i = cg(p); var o = Img(w: i.width, h: i.height, d: [UInt8](repeating: 0, count: i.width * i.height * 4))
  let c = CGContext(data: &o.d, width: o.w, height: o.h, bitsPerComponent: 8, bytesPerRow: o.w * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
  c.draw(i, in: CGRect(x: 0, y: 0, width: o.w, height: o.h)); return o
}
func lab(_ r: Double, _ g: Double, _ b: Double) -> SIMD3<Double> {
  func f(_ c: Double) -> Double { c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4) }
  func t(_ x: Double) -> Double { x > 0.008856 ? cbrt(x) : 7.787 * x + 16 / 116 }
  let R = f(r / 255), G = f(g / 255), B = f(b / 255)
  let x = t((0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047), y = t(0.2126 * R + 0.7152 * G + 0.0722 * B), z = t((0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883)
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)]
}
func dist(_ a: SIMD3<Double>, _ b: SIMD3<Double>) -> Double { let d = a - b; return (d * d).sum().squareRoot() }
func r2(_ x: Double) -> Double { (x * 100).rounded() / 100 }
func num(_ x: Any) -> NSDecimalNumber { NSDecimalNumber(string: "\(x)") }  // 0.03, not 0.029999999999999999
func chroma(_ c: SIMD3<Double>) -> Double { (c.y * c.y + c.z * c.z).squareRoot() }
func hueGap(_ a: SIMD3<Double>, _ b: SIMD3<Double>) -> Double { let h = abs(atan2(a.z, a.y) - atan2(b.z, b.y)) * 180 / .pi; return min(h, 360 - h) }
func alike(_ a: SIMD3<Double>, _ b: SIMD3<Double>) -> Bool { dist(a, b) < S.accent_min_distance || hueGap(a, b) < S.accent_min_hue_degrees && abs(a.x - b.x) < S.accent_min_lightness }
// Small vivid colours that are not already area colours, and where they are. Mixing with a neutral, as a soft edge does, lowers
// V (strongest channel minus weakest), so the pixels where V peaks are a mark's true colour.
func accents(_ m: Img, _ L: [SIMD3<Double>], _ area: [SIMD3<Double>]) -> [(hex: String, n: Int, at: [[Int]])] {
  let N = m.w * m.h, V = (0..<N).map { i in m.d[i * 4..<i * 4 + 3].max()! - m.d[i * 4..<i * 4 + 3].min()! }
  func near(_ i: Int, _ r: Int, _ f: (Int) -> Void) {
    for y in max(0, i / m.w - r)...min(m.h - 1, i / m.w + r) { for x in max(0, i % m.w - r)...min(m.w - 1, i % m.w + r) { f(y * m.w + x) } } }
  let strong = (0..<N).filter { i in guard chroma(L[i]) > S.accent_min_chroma, area.allSatisfy({ dist($0, L[i]) > S.accent_min_distance }) else { return false }
    var k = 0; near(i, 1) { if dist(L[$0], L[i]) < S.accent_min_distance { k += 1 } }; return k >= S.accent_min_solid_px }
  let core = strong.filter { i in var top = UInt8(0); near(i, S.core_reach_px) { top = max(top, V[$0]) }; return Double(V[i]) >= S.core_min_strength * Double(top) }
  var bins = [Int: [Int]](); let bits = 8 - S.colour_bits
  for i in core { bins[Int(m.d[i * 4] >> bits) << 16 | Int(m.d[i * 4 + 1] >> bits) << 8 | Int(m.d[i * 4 + 2] >> bits), default: []].append(i) }
  var cl: [(c: SIMD3<Double>, p: [Int])] = []
  for (_, p) in bins.sorted(by: { ($0.value.count, $0.key) > ($1.value.count, $1.key) }) {
    let c = p.reduce(.zero) { $0 + L[$1] } / Double(p.count)
    if let j = cl.indices.filter({ alike(cl[$0].c, c) }).min(by: { dist(cl[$0].c, c) < dist(cl[$1].c, c) }) { cl[j].p += p } else { cl.append((c, p)) }
  }
  // A cluster takes the colour of its most vivid pixels. Clusters whose vivid colours are alike are one accent.
  var acc: [(c: SIMD3<Double>, hex: String, n: Int, p: [Int])] = []
  for x in cl.sorted(by: { ($0.p.count, $0.c.x) > ($1.p.count, $1.c.x) }) {
    let v = x.p.sorted { (V[$0], $0) > (V[$1], $1) }.prefix(max(1, Int(Double(x.p.count) * S.accent_vivid_share)))
    let q = (0..<3).map { k in v.reduce(0) { $0 + Int(m.d[$1 * 4 + k]) } / v.count }, c = lab(Double(q[0]), Double(q[1]), Double(q[2]))
    if area.contains(where: { alike($0, c) && chroma($0) > max(S.accent_min_chroma, chroma(c)) }) { continue }
    if let j = acc.firstIndex(where: { alike($0.c, c) }) { acc[j].n += x.p.count } else { acc.append((c, String(format: "#%02X%02X%02X", q[0], q[1], q[2]), x.p.count, [])) }
  }
  acc = Array(acc.filter { Double($0.n) > S.accent_min_share * Double(N) }.prefix(S.accent_most))
  for i in strong { if let j = acc.indices.filter({ alike(acc[$0].c, L[i]) }).min(by: { hueGap(acc[$0].c, L[i]) < hueGap(acc[$1].c, L[i]) }), area.allSatisfy({ dist($0, L[i]) > dist(acc[j].c, L[i]) }) { acc[j].p.append(i) } }
  return acc.filter { Double($0.p.count) > S.accent_min_share * Double(N) }.map { x in
    // Boxes: small tiles holding this colour, joined when they touch, fullest first.
    var tiles = [Int: [Int]](), marks: [(n: Int, b: [Int])] = []; let W = m.w / S.box_tile_px + 1
    for i in x.p { tiles[i / m.w / S.box_tile_px * W + i % m.w / S.box_tile_px, default: []].append(i) }
    for t in tiles.keys.sorted() where tiles[t] != nil { var todo = [t], n = 0, b = [m.w, m.h, 0, 0]
      while let u = todo.popLast() { guard let p = tiles.removeValue(forKey: u) else { continue }; n += p.count
        for i in p { b = [min(b[0], i % m.w), min(b[1], i / m.w), max(b[2], i % m.w + 1), max(b[3], i / m.w + 1)] }
        for dy in -1...1 { for dx in -1...1 where (0..<W).contains(u % W + dx) { todo.append(u + dy * W + dx) } } }
      marks.append((n, b)) }
    marks.sort { ($0.n, $1.b[1], $1.b[0]) > ($1.n, $0.b[1], $0.b[0]) }
    return (x.hex, x.p.count, marks.filter { Double($0.n) >= S.box_min_share * Double(x.p.count) }.prefix(S.box_most).map { $0.b })
  }.sorted { ($0.n, $0.hex) > ($1.n, $1.hex) }
}
let a = Array(CommandLine.arguments.dropFirst())
if a.first == "crop" {
  let n = a[3...].map { Int($0)! }, z = n.count > 4 ? n[4] : 1
  let im = cg(a[1]).cropping(to: CGRect(x: n[0], y: n[1], width: n[2] - n[0], height: n[3] - n[1]))!
  let c = CGContext(data: nil, width: im.width * z, height: im.height * z, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
  c.interpolationQuality = .none; c.draw(im, in: CGRect(x: 0, y: 0, width: im.width * z, height: im.height * z))
  let jpg = a[2].hasSuffix("jpg"), dst = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[2]) as CFURL, (jpg ? "public.jpeg" : "public.png") as CFString, 1, nil)!
  CGImageDestinationAddImage(dst, c.makeImage()!, [kCGImageDestinationLossyCompressionQuality: 0.95] as CFDictionary); CGImageDestinationFinalize(dst)
} else if a.first == "measure" {
  let o = a.firstIndex(of: "--out"), files = a[1..<(o ?? a.count)] + a.dropFirst((o ?? a.count) + 2)
  func name(_ p: String) -> String { ((p as NSString).lastPathComponent as NSString).deletingPathExtension }
  if let o, o + 1 >= a.count || Set(files.map(name)).count < files.count { fatalError("--out needs a folder, and files with different names") }
  for p in files {
    let m = load(p), bits = 8 - S.colour_bits; var bins = [Int: (Int, Int, Int, Int)](); let N = m.w * m.h
    for i in 0..<N { let r = Int(m.d[i * 4]), g = Int(m.d[i * 4 + 1]), b = Int(m.d[i * 4 + 2]); let k = (r >> bits) << 16 | (g >> bits) << 8 | b >> bits
      let o = bins[k] ?? (0, 0, 0, 0); bins[k] = (o.0 + 1, o.1 + r, o.2 + g, o.3 + b) }
    var cl: [(c: SIMD3<Double>, hex: String, n: Int)] = []
    for v in bins.values.sorted(by: { ($0.0, $0.1, $0.2, $0.3) > ($1.0, $1.1, $1.2, $1.3) }) {
      let q = SIMD3(Double(v.1), Double(v.2), Double(v.3)) / Double(v.0), l = lab(q.x, q.y, q.z)
      if let j = cl.indices.min(by: { dist(cl[$0].c, l) < dist(cl[$1].c, l) }), dist(cl[j].c, l) < S.area_merge_distance { cl[j].n += v.0 }
      else { cl.append((l, String(format: "#%02X%02X%02X", Int(q.x), Int(q.y), Int(q.z)), v.0)) }
    }
    cl.sort { $0.n > $1.n }
    func pc(_ n: Int) -> NSDecimalNumber { let x = 100 * Double(n) / Double(N); return num(x < 0.1 ? (x * 1000).rounded() / 1000 : r2(x)) }
    let area = cl.prefix(S.area_most).map { ["hex": $0.hex, "percent": pc($0.n)] as [String: Any] }
    let L = (0..<N).map { i in lab(Double(m.d[i * 4]), Double(m.d[i * 4 + 1]), Double(m.d[i * 4 + 2])) }
    let acc = accents(m, L, cl.prefix(S.area_most).map { $0.c }), ground = cl[0].c; var ink = 0, edge = 0, runs = [Int]()
    for y in 0..<m.h { var run = 0
      for x in 0..<m.w { let i = y * m.w + x, on = dist(L[i], ground) > S.ink_min_distance
        if on { ink += 1; run += 1 } else if run > 0 { runs.append(run); run = 0 }
        if x + 1 < m.w, y + 1 < m.h, max(abs(L[i].x - L[i + 1].x), abs(L[i].x - L[i + m.w].x)) > S.edge_min_lightness { edge += 1 } } }
    let rows = (0..<m.h).map { y in (0..<m.w).reduce(0.0) { $0 + L[y * m.w + $1].x } / Double(m.w) }
    let hp = rows.indices.map { i -> Double in let s = rows[max(0, i - S.row_smooth_px)...min(m.h - 1, i + S.row_smooth_px)]; return rows[i] - s.reduce(0, +) / Double(s.count) }
    let e = hp.reduce(0) { $0 + $1 * $1 }
    let ac = (S.row_min_px...S.row_max_px).map { k in (k, (0..<max(1, m.h - k)).reduce(0.0) { $0 + hp[$1] * hp[$1 + k] } / max(e, 1e-9)) }
    var row: [String: Any]? = nil
    for k in 1..<ac.count - 1 where ac[k].1 > ac[k - 1].1 && ac[k].1 >= ac[k + 1].1 && ac[k].1 > S.row_min_strength { row = ["period_px": ac[k].0, "strength": num(r2(ac[k].1))]; break }
    runs.sort()
    let out: [String: Any] = ["file": (p as NSString).lastPathComponent, "size": [m.w, m.h], "area": area, "accents": acc.map { ["hex": $0.hex, "percent": pc($0.n), "at": $0.at] as [String: Any] },
      "ink_percent": num(r2(100 * Double(ink) / Double(N))), "edge_percent": num(r2(100 * Double(edge) / Double(N))), "median_ink_run_px": runs.isEmpty ? 0 : runs[runs.count / 2], "row_period": row ?? NSNull(),
      "tool": version, "sha256": SHA256.hash(data: try! Data(contentsOf: URL(fileURLWithPath: p))).map { String(format: "%02x", $0) }.joined(),
      "settings": Dictionary(uniqueKeysWithValues: Mirror(reflecting: S).children.map { ($0.label!, num($0.value)) })]
    let json = try! JSONSerialization.data(withJSONObject: out, options: o == nil ? [.sortedKeys] : [.sortedKeys, .prettyPrinted])
    guard let o else { print(String(data: json, encoding: .utf8)!); continue }
    let to = URL(fileURLWithPath: a[o + 1]).appendingPathComponent(name(p) + ".json"), same = (try? Data(contentsOf: to)) == json
    if !same { try! FileManager.default.createDirectory(at: to.deletingLastPathComponent(), withIntermediateDirectories: true); try! json.write(to: to, options: .atomic) }
    print(same ? "same" : "wrote", to.relativePath)
  }
} else if a.first == "compare" {
  // colour: shared share of the reference's own colours. layout: where the ink sits, on a 24 x 24 grid.
  // detail: how close the amount of fine edges is.
  struct F { var pal: [Double]; var grid: [Double]; var edge: Double }
  let R = load(a[1]); var bins = [Int: (Int, SIMD3<Double>)]()
  func at(_ m: Img, _ i: Int) -> SIMD3<Double> { lab(Double(m.d[i * 4]), Double(m.d[i * 4 + 1]), Double(m.d[i * 4 + 2])) }
  for i in stride(from: 0, to: R.w * R.h, by: 3) { let r = Int(R.d[i * 4]) >> 4, g = Int(R.d[i * 4 + 1]) >> 4, b = Int(R.d[i * 4 + 2]) >> 4; let o = bins[r << 8 | g << 4 | b] ?? (0, .zero); bins[r << 8 | g << 4 | b] = (o.0 + 1, o.1 + at(R, i)) }
  var keys: [SIMD3<Double>] = []
  for v in bins.values.sorted(by: { $0.0 > $1.0 }) where keys.count < 16 { let c = v.1 / Double(v.0); if keys.allSatisfy({ dist($0, c) > 14 }) { keys.append(c) } }
  func f(_ m: Img) -> F {
    var pal = [Double](repeating: 0, count: keys.count + 1), grid = [Double](repeating: 0, count: 576), edge = 0.0, n = 0.0
    for y in 0..<m.h - 1 { for x in 0..<m.w - 1 {
      let i = y * m.w + x, c = at(m, i); n += 1
      let j = keys.indices.min { dist(keys[$0], c) < dist(keys[$1], c) }!; pal[dist(keys[j], c) < 18 ? j : keys.count] += 1
      grid[y * 24 / m.h * 24 + x * 24 / m.w] += min(dist(c, keys[0]), 60)
      if max(abs(c.x - at(m, i + 1).x), abs(c.x - at(m, i + m.w).x)) > 10 { edge += 1 }
    } }
    return F(pal: pal.map { $0 / n }, grid: grid, edge: edge / n)
  }
  let r = f(R)
  for p in a.dropFirst(2) {
    let q = f(load(p)), col = zip(r.pal, q.pal).dropLast().map { min($0, $1) }.reduce(0, +)
    let ma = r.grid.reduce(0, +) / 576, mb = q.grid.reduce(0, +) / 576
    let cov = zip(r.grid, q.grid).map { ($0 - ma) * ($1 - mb) }.reduce(0, +), va = r.grid.map { ($0 - ma) * ($0 - ma) }.reduce(0, +), vb = q.grid.map { ($0 - mb) * ($0 - mb) }.reduce(0, +)
    let edge = min(r.edge, q.edge) / max(r.edge, q.edge, 1e-9)
    print((p as NSString).pathComponents.suffix(2).joined(separator: "/"), "colour", r2(col), "layout", r2(cov / max((va * vb).squareRoot(), 1e-9)), "detail", r2(edge))
  }
} else { print("see the top of tools/pixels.swift") }
