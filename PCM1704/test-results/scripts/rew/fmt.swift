import CoreAudio
import Foundation
var addr = AudioObjectPropertyAddress(mSelector: kAudioHardwarePropertyDevices, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
var size: UInt32 = 0
AudioObjectGetPropertyDataSize(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size)
var ids = [AudioDeviceID](repeating: 0, count: Int(size)/4)
AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size, &ids)
for id in ids {
  var na = AudioObjectPropertyAddress(mSelector: kAudioObjectPropertyName, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  var name: CFString = "" as CFString; var s = UInt32(MemoryLayout<CFString>.size)
  AudioObjectGetPropertyData(id, &na, 0, nil, &s, &name)
  let n = name as String
  guard n.hasPrefix("XMOS") || n.hasPrefix("USB Audio CODEC") else { continue }
  for scope in [kAudioObjectPropertyScopeOutput, kAudioObjectPropertyScopeInput] {
    var sa = AudioObjectPropertyAddress(mSelector: kAudioDevicePropertyStreams, mScope: scope, mElement: kAudioObjectPropertyElementMain)
    var ss: UInt32 = 0; AudioObjectGetPropertyDataSize(id, &sa, 0, nil, &ss)
    var streams = [AudioStreamID](repeating: 0, count: Int(ss)/4); AudioObjectGetPropertyData(id, &sa, 0, nil, &ss, &streams)
    for st in streams {
      var pa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyPhysicalFormat, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
      var f = AudioStreamBasicDescription(); var fs = UInt32(MemoryLayout<AudioStreamBasicDescription>.size)
      AudioObjectGetPropertyData(st, &pa, 0, nil, &fs, &f)
      print(n, scope == kAudioObjectPropertyScopeOutput ? "out" : "in", "rate", f.mSampleRate, "bits", f.mBitsPerChannel, "bytes/frame", f.mBytesPerFrame, "ch", f.mChannelsPerFrame, "flags", String(f.mFormatFlags, radix: 16))
      var aa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyAvailablePhysicalFormats, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
      var asz: UInt32 = 0; AudioObjectGetPropertyDataSize(st, &aa, 0, nil, &asz)
      var av = [AudioStreamRangedDescription](repeating: AudioStreamRangedDescription(), count: Int(asz)/MemoryLayout<AudioStreamRangedDescription>.size)
      AudioObjectGetPropertyData(st, &aa, 0, nil, &asz, &av)
      print("   available bits:", Set(av.map { $0.mFormat.mBitsPerChannel }).sorted(), "at 48k:", av.filter { $0.mFormat.mSampleRate == 48000 }.map { "\($0.mFormat.mBitsPerChannel)b/\($0.mFormat.mBytesPerFrame)B" })
    }
  }
}
