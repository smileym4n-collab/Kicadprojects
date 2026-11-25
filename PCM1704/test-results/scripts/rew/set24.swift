import CoreAudio
import Foundation
// usage: set24 <rate>   -> sets XMOS output physical format to 24-bit at <rate>; prints result
let want = Float64(CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "48000")!
var addr = AudioObjectPropertyAddress(mSelector: kAudioHardwarePropertyDevices, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
var size: UInt32 = 0
AudioObjectGetPropertyDataSize(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size)
var ids = [AudioDeviceID](repeating: 0, count: Int(size)/4)
AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size, &ids)
for id in ids {
  var na = AudioObjectPropertyAddress(mSelector: kAudioObjectPropertyName, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  var name: CFString = "" as CFString; var s = UInt32(MemoryLayout<CFString>.size)
  AudioObjectGetPropertyData(id, &na, 0, nil, &s, &name)
  guard (name as String).hasPrefix("XMOS") else { continue }
  var sa = AudioObjectPropertyAddress(mSelector: kAudioDevicePropertyStreams, mScope: kAudioObjectPropertyScopeOutput, mElement: kAudioObjectPropertyElementMain)
  var ss: UInt32 = 0; AudioObjectGetPropertyDataSize(id, &sa, 0, nil, &ss)
  var streams = [AudioStreamID](repeating: 0, count: Int(ss)/4); AudioObjectGetPropertyData(id, &sa, 0, nil, &ss, &streams)
  let st = streams[0]
  var aa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyAvailablePhysicalFormats, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  var asz: UInt32 = 0; AudioObjectGetPropertyDataSize(st, &aa, 0, nil, &asz)
  var av = [AudioStreamRangedDescription](repeating: AudioStreamRangedDescription(), count: Int(asz)/MemoryLayout<AudioStreamRangedDescription>.size)
  AudioObjectGetPropertyData(st, &aa, 0, nil, &asz, &av)
  guard var f = av.first(where: { $0.mFormat.mSampleRate == want && $0.mFormat.mBitsPerChannel == 24 })?.mFormat else { print("no 24-bit format at", want); exit(1) }
  var pa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyPhysicalFormat, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  let r = AudioObjectSetPropertyData(st, &pa, 0, nil, UInt32(MemoryLayout<AudioStreamBasicDescription>.size), &f)
  usleep(700000)
  var g = AudioStreamBasicDescription(); var gs = UInt32(MemoryLayout<AudioStreamBasicDescription>.size)
  AudioObjectGetPropertyData(st, &pa, 0, nil, &gs, &g)
  print("status \(r) now rate \(g.mSampleRate) bits \(g.mBitsPerChannel)")
}
