import serial
import struct
import time
import threading
from pymavlink import mavutil

# ================= الإعدادات =================
COM_PORT = 'COM4' 
BAUD = 115200
UDP_URL = 'udpout:127.0.0.1:14550'
# =============================================

current_custom_mode = 0 
is_armed = False 

# قاموس أوضاع الطيران مخصص لـ Betaflight مترجم لـ ArduCopter
FLIGHT_MODE_MAP = {
    "ANGL": 0, "ANGLE": 0,    # بيترجم في الشاشة لـ STABILIZE
    "ACRO": 1, "AIR": 1,      # بيترجم لـ ACRO
    "HOR": 2, "HORIZON": 2,   # بيترجم لـ ALT_HOLD 
    "RESC": 6, "RESCUE": 6,   # بيترجم لـ RTL
    "FAIL": 6, "FAILSAFE": 6, # بيترجم لـ RTL
    "MANU": 0,                # لو قلب مانيوال
}

def calc_crc8(data, poly=0xD5):
    crc = 0x00
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80: 
                crc = (crc << 1) ^ poly
            else: 
                crc = crc << 1
            crc &= 0xFF
    return crc

print(f"[*] Starting Betaflight to Mission Planner Bridge...")
print(f"[*] Listening on {COM_PORT} at {BAUD} baud")

try:
    ser = serial.Serial(COM_PORT, BAUD, timeout=0.1)
    mav = mavutil.mavlink_connection(UDP_URL, source_system=1, source_component=1)
    print(f"[+] SUCCESS: Connected! Sending MAVLink to {UDP_URL}")

    def send_heartbeat():
        global current_custom_mode, is_armed
        while True:
            base_mode = 1 
            if is_armed:
                base_mode |= 128 
                sys_status = 4 
            else:
                sys_status = 3 

            mav.mav.heartbeat_send(
                mavutil.mavlink.MAV_TYPE_QUADROTOR, 
                mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                base_mode, 
                current_custom_mode, 
                sys_status
            )
            time.sleep(1)

    hb_thread = threading.Thread(target=send_heartbeat, daemon=True)
    hb_thread.start()

    while True:
        if ser.in_waiting > 0:
            if ser.read(1) == b'\xC8':
                length_bytes = ser.read(1)
                if not length_bytes: continue
                length = length_bytes[0]
                
                packet_data = ser.read(length)
                if len(packet_data) < length: continue 
                
                frame_type = packet_data[0]
                payload = packet_data[1:-1] 
                received_crc = packet_data[-1]
                
                if calc_crc8(bytes([frame_type]) + payload) != received_crc:
                    continue 
                
                time_boot_ms = int(time.time() * 1000) % 4294967295

                if frame_type == 0x02 and len(payload) >= 15:
                    data = struct.unpack('>iiHHHB', payload[:15])
                    lat, lon, alt = data[0] / 1e7, data[1] / 1e7, data[4] - 1000
                    mav.mav.global_position_int_send(
                        time_boot_ms, int(lat * 1e7), int(lon * 1e7), 
                        int(alt * 1000), int(alt * 1000), 0, 0, 0, 0 
                    )
                
                elif frame_type == 0x1E and len(payload) >= 6:
                    data = struct.unpack('>hhh', payload[:6])
                    pitch = (data[0] / 10000.0) * -1.0  
                    roll = data[1] / 10000.0
                    yaw = data[2] / 10000.0
                    mav.mav.attitude_send(time_boot_ms, roll, pitch, yaw, 0, 0, 0)
                
                elif frame_type == 0x08 and len(payload) >= 8:
                    v_bytes, c_bytes, rem_byte = payload[0:2], payload[2:4], payload[7]
                    voltage_01v = struct.unpack('>H', v_bytes)[0]
                    current_01a = struct.unpack('>H', c_bytes)[0]
                    sensor_mask = 0x7FFFFFFF 
                    
                    mav.mav.sys_status_send(
                        sensor_mask, sensor_mask, sensor_mask, 0,
                        voltage_01v * 100, current_01a * 10, rem_byte, 0, 0, 0, 0, 0, 0
                    )
                
                elif frame_type == 0x21:
                    try:
                        mode_str_raw = payload.split(b'\x00')[0].decode('ascii', errors='ignore').strip().upper()
                        
                        if mode_str_raw.endswith('*'):
                            is_armed = False
                            clean_mode_str = mode_str_raw[:-1] 
                        else:
                            is_armed = True
                            clean_mode_str = mode_str_raw
                            
                        print(f"🔍 Betaflight Mode: '{clean_mode_str}' | Armed: {is_armed}")
                            
                        if clean_mode_str in FLIGHT_MODE_MAP:
                            current_custom_mode = FLIGHT_MODE_MAP[clean_mode_str]
                    except:
                        pass

except serial.SerialException as e:
    print(f"\n❌ SERIAL ERROR: {e}")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    
input("\nPress Enter to exit...")