"""FEETECH FT-SCS read-only diagnostics. No broadcast, EEPROM, torque or position writes."""
import argparse
import json
import time

def request(unit,address,count):
    if not 0<=unit<=253 or (address,count) not in ((0,7),(56,2),(56,15)):
        raise ValueError('Unsupported read')
    data=bytes([unit,4,2,address,count])
    return b'\xff\xff'+data+bytes([(~sum(data))&255])

def response(raw,unit,count):
    if len(raw)!=count+6 or raw[:4]!=bytes([255,255,unit,count+2]):
        raise ValueError('Wrong frame, echo, ID or length')
    if sum(raw[2:])&255!=255:raise ValueError('Invalid checksum')
    if raw[4]:raise ValueError('Servo status 0x%02x'%raw[4])
    return raw[5:-1]

def signed(x,bit):
    if x>=(2<<bit):raise ValueError('Reserved bits set')
    return -(x-(1<<bit)) if x&(1<<bit) else x

def decode(unit,header,feedback):
    a=response(header,unit,7)
    if a[2]!=0 or a[5]!=unit:raise ValueError('Register map or ID mismatch')
    f=response(feedback,unit,15)
    word=lambda j:int.from_bytes(f[j:j+2],'little')
    return dict(id=unit,firmware=list(a[:2]),version=list(a[3:5]),baud_code=a[6],
        position_counts=signed(word(0),15),speed_raw=signed(word(2),15),
        duty_pct=signed(word(4),10)/10,bus_V=f[6]/10,temperature_C=f[7],
        status=f[9],moving=f[10],current_mA=signed(word(13),15)*6.5,
        checked='DEVICE_STATUS' if f[9] else 'REVIEW',header_hex=header.hex(),feedback_hex=feedback.hex())

def read_exact(port,n):
    end=time.monotonic()+.15
    result=bytearray()
    while len(result)<n and time.monotonic()<end:
        result+=port.read(n-len(result))
    if len(result)!=n:raise TimeoutError('No complete reply')
    return bytes(result)

def capture(port,unit):
    def read(addr,n):
        tx=request(unit,addr,n)
        if port.write(tx)!=len(tx):raise OSError('Incomplete request')
        port.flush()
        rx=read_exact(port,n+6)
        response(rx,unit,n)
        return rx
    return decode(unit,read(0,7),read(56,15))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--id',type=int,default=1)
    parser.add_argument('--baud',type=int,default=1000000)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--port')
    group.add_argument('--replay',nargs=2,metavar=('HEADER_HEX','FEEDBACK_HEX'))
    args=parser.parse_args()
    frames=[request(args.id,a,n).hex(' ') for a,n in [(0,7),(56,15)]]
    if args.port:
        import serial
        with serial.Serial(args.port,args.baud,timeout=.02,write_timeout=.2) as port:
            data=capture(port,args.id)
    elif args.replay:data=decode(args.id,*[bytes.fromhex(s) for s in args.replay])
    else:data=dict(mode='OFFLINE',read_frames=frames)
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
