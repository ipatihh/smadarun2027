// Ubah setiap halaman PDF BIB menjadi PNG siap cetak (bawaan 600 dpi), memakai PDFKit bawaan macOS.
// Pakai:  swift scripts/bib/pdf-ke-png.swift <masukan.pdf> [dpi]
// Keluaran: <masukan>.png untuk PDF satu halaman, <masukan>-1.png, -2.png, … untuk banyak halaman.
// Menggambar langsung ke bitmap berukuran piksel pasti (bukan NSImage) supaya tidak ada garis hitam
// 1 piksel di tepi atas seperti cara lama, dan metadata DPI ikut tertulis.
import AppKit
import PDFKit

let args = CommandLine.arguments
guard args.count >= 2, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("Pakai: swift pdf-ke-png.swift <masukan.pdf> [dpi]\n".data(using: .utf8)!)
    exit(1)
}
let dpi = args.count >= 3 ? (Double(args[2]) ?? 600) : 600
let akar = (args[1] as NSString).deletingPathExtension

for i in 0..<doc.pageCount {
    let page = doc.page(at: i)!
    let box = page.bounds(for: .mediaBox)
    let skala = dpi / 72.0
    let w = Int((box.width * skala).rounded()), h = Int((box.height * skala).rounded())
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.interpolationQuality = .high
    ctx.scaleBy(x: CGFloat(w) / box.width, y: CGFloat(h) / box.height)
    page.draw(with: .mediaBox, to: ctx)
    let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
    rep.size = NSSize(width: box.width, height: box.height) // 1 pt = 1/72 inci → DPI tertulis benar
    let nama = doc.pageCount == 1 ? "\(akar).png" : "\(akar)-\(i + 1).png"
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: nama))
    print("\(w)×\(h) px (\(Int(dpi)) dpi) → \(nama)")
}
