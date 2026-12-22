// Renders a general's portrait from portraits.metal. Usage: render WHO OUT.png [size] [samples]
import Metal
import AppKit
let a=CommandLine.arguments, who=Int32(a[1])!, size=a.count>3 ? Int(a[3])!:662, spp=a.count>4 ? Int(a[4])!:16
let dev=MTLCreateSystemDefaultDevice()!
let here=URL(fileURLWithPath:a[0]).deletingLastPathComponent().path
let src=try! String(contentsOfFile:FileManager.default.fileExists(atPath:"portraits.metal") ? "portraits.metal":here+"/portraits.metal",encoding:.utf8)
let lib:MTLLibrary; do{lib=try dev.makeLibrary(source:"#define WHO \(who)\n"+src,options:nil)}catch{print(error);exit(1)}
let pipe=try! dev.makeComputePipelineState(function:lib.makeFunction(name:"render")!), q=dev.makeCommandQueue()!
let buf=dev.makeBuffer(length:size*size*16,options:.storageModeShared)!; memset(buf.contents(),0,size*size*16)
let tile=size/4+1
for s in 0..<spp{ for ty in 0..<4{ for tx in 0..<4{ var u=SIMD4<Int32>(Int32(size),Int32(s),Int32(tx*tile),Int32(ty*tile)); let cb=q.makeCommandBuffer()!, e=cb.makeComputeCommandEncoder()!
 e.setComputePipelineState(pipe); e.setBuffer(buf,offset:0,index:0); e.setBytes(&u,length:16,index:1)
 e.dispatchThreads(MTLSize(width:tile,height:tile,depth:1),threadsPerThreadgroup:MTLSize(width:8,height:8,depth:1)); e.endEncoding(); cb.commit(); cb.waitUntilCompleted(); if let x=cb.error{print(x);exit(1)} }}}
let f=buf.contents().bindMemory(to:Float.self,capacity:size*size*4)
let rep=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:size,pixelsHigh:size,bitsPerSample:8,samplesPerPixel:3,hasAlpha:false,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:size*3,bitsPerPixel:24)!
for i in 0..<size*size{ for c in 0..<3{ rep.bitmapData![i*3+c]=UInt8(max(0,min(255,f[i*4+c]/Float(spp)*255+0.5))) }}
try! rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[2]))
