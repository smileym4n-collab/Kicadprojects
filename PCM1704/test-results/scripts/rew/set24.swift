import CoreAudio
import Foundation
// usage: set24 <rate> [bits] [device-name-match]
//   sets the matching output device's physical format to <bits> (default 24) at <rate>; prints the result.
//   The match is case-insensitive, whitespace-collapsed, "contains" (default "xmos").
let A = CommandLine.arguments
let want = Float64(A.count > 1 ? A[1] : "48000")!
let bits = UInt32(A.count > 2 ? A[2] : "24")!
func norm(_ s: String) -> String { s.lowercased().split(whereSeparator: { $0 == " " }).joined(separator: " ") }
let match = norm(A.count > 3 ? A[3] : "xmos")
var found = false
var addr = AudioObjectPropertyAddress(mSelector: kAudioHardwarePropertyDevices, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
var size: UInt32 = 0
AudioObjectGetPropertyDataSize(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size)
var ids = [AudioDeviceID](repeating: 0, count: Int(size)/4)
AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &addr, 0, nil, &size, &ids)
for id in ids {
  var na = AudioObjectPropertyAddress(mSelector: kAudioObjectPropertyName, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  var name: CFString = "" as CFString; var s = UInt32(MemoryLayout<CFString>.size)
  AudioObjectGetPropertyData(id, &na, 0, nil, &s, &name)
  guard norm(name as String).contains(match) else { continue }
  var sa = AudioObjectPropertyAddress(mSelector: kAudioDevicePropertyStreams, mScope: kAudioObjectPropertyScopeOutput, mElement: kAudioObjectPropertyElementMain)
  var ss: UInt32 = 0; AudioObjectGetPropertyDataSize(id, &sa, 0, nil, &ss)
  var streams = [AudioStreamID](repeating: 0, count: Int(ss)/4); AudioObjectGetPropertyData(id, &sa, 0, nil, &ss, &streams)
  guard let st = streams.first else { continue }
  found = true
  var aa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyAvailablePhysicalFormats, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  var asz: UInt32 = 0; AudioObjectGetPropertyDataSize(st, &aa, 0, nil, &asz)
  var av = [AudioStreamRangedDescription](repeating: AudioStreamRangedDescription(), count: Int(asz)/MemoryLayout<AudioStreamRangedDescription>.size)
  AudioObjectGetPropertyData(st, &aa, 0, nil, &asz, &av)
  // Choose the format with the most channels: devices such as the PCM2706 also offer a mono format at
  // the same rate and bit depth, and picking that one sends the left channel to both outputs.
  guard var f = av.filter({ $0.mFormat.mSampleRate == want && $0.mFormat.mBitsPerChannel == bits })
                  .max(by: { $0.mFormat.mChannelsPerFrame < $1.mFormat.mChannelsPerFrame })?.mFormat else { print("no \(bits)-bit format at", want); exit(1) }
  var pa = AudioObjectPropertyAddress(mSelector: kAudioStreamPropertyPhysicalFormat, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
  let r = AudioObjectSetPropertyData(st, &pa, 0, nil, UInt32(MemoryLayout<AudioStreamBasicDescription>.size), &f)
  usleep(700000)
  var g = AudioStreamBasicDescription(); var gs = UInt32(MemoryLayout<AudioStreamBasicDescription>.size)
  AudioObjectGetPropertyData(st, &pa, 0, nil, &gs, &g)
  print("status \(r) now rate \(g.mSampleRate) bits \(g.mBitsPerChannel) ch \(g.mChannelsPerFrame)")
}
if !found { print("no output device matching '\(match)'"); exit(1) }
