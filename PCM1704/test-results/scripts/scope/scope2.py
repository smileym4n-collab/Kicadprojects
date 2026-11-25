import sys, struct, time, usb.core, usb.util, usb.backend.libusb1
be = usb.backend.libusb1.get_backend(find_library=lambda x: '/opt/homebrew/opt/libusb/lib/libusb-1.0.dylib')
dev = usb.core.find(idVendor=0x5345, idProduct=0x1234, backend=be)
dev.set_configuration()
EPO, EPI = 0x01, 0x81

def drain():
    try:
        while True: dev.read(EPI, 512 * 64, 200)
    except usb.core.USBError: pass

def rd(first_timeout=2000, gap=300):
    out = b''; t = first_timeout
    while True:
        try: c = bytes(dev.read(EPI, 512 * 64, t))
        except usb.core.USBError: break
        out += c; t = gap
    return out

def q(cmd):
    drain(); dev.write(EPO, cmd.encode() + b'\n')
    if '?' not in cmd: time.sleep(0.2); return None
    r = rd()
    return r

def text(cmd):
    r = q(cmd)
    return r.decode(errors='replace').strip().removesuffix('->') if r is not None else None

def block(cmd):
    r = q(cmd)
    n = struct.unpack('<I', r[:4])[0]
    return r[4:4 + n], len(r) - 4, n

if __name__ == '__main__':
    for c in sys.argv[1:]: print(c, '->', text(c))
