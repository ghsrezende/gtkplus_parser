"""
Módulo responsável pelo parser do pacote de Localização (PID 0x12).
"""

import struct
from src.utils.converters import (
    parse_lat_lon, parse_datetime, parse_voltage, format_hex_string
)

def parse_device_status(status_bytes: bytes) -> dict:
    """
    Decodifica os 2 bytes do 'Status Device'.
    A extração é feita via operações bit-a-bit (bitwise) para ler todas as flags do manual.
    """
    status_int = struct.unpack('>H', status_bytes)[0]
    
    # Tabela de Tipos de Alarme embutida no Status (Bits 12-10) 
    alarm_status_map = {
        0b000: "Normal",
        0b001: "Vibration alarm",
        0b010: "Cut-off alarm",
        0b011: "Low-power alarm",
        0b100: "SOS alarm"
    }
    
    # Extração de cada bit individual conforme a tabela do protocolo 
    fortified = bool((status_int >> 15) & 1)
    acc_on    = bool((status_int >> 14) & 1)
    charged   = bool((status_int >> 13) & 1)
    
    # Bits 12, 11 e 10 formam o código do alarme 
    alarm_code = (status_int >> 10) & 0b111
    
    gps_fixed = bool((status_int >> 9) & 1)
    dout_2    = bool((status_int >> 8) & 1)
    dout_1    = bool((status_int >> 7) & 1)
    din_2     = bool((status_int >> 6) & 1)
    din_1     = bool((status_int >> 5) & 1)
    # Bits 4 ao 0 são reservados [cite: 133]
    
    return {
        "raw_hex": format_hex_string(status_bytes),
        "fortified": "Yes" if fortified else "No",
        "ignition_acc": "ON" if acc_on else "OFF",
        "charging": "Yes" if charged else "No",
        "alarm_status": alarm_status_map.get(alarm_code, f"Unknown (0b{alarm_code:03b})"),
        "gps_fixed": "Yes" if gps_fixed else "No",
        "digital_output_2": "ON" if dout_2 else "OFF",
        "digital_output_1": "ON" if dout_1 else "OFF",
        "digital_input_2": "ON" if din_2 else "OFF",
        "digital_input_1": "ON" if din_1 else "OFF"
    }

def parse_location(payload: bytes) -> dict:
    """
    Decodifica o pacote Location Data (0x12).
    Espera-se um payload com 72 bytes de Information Content (Position + Telemetria).
    
    Args:
        payload (bytes): Information Content extraído do pacote.
    """
    # Verificação de segurança (29 bytes Position + 43 bytes de dados adicionais = 72)
    if len(payload) < 72:
        return {"error": f"Tamanho insuficiente. Esperado >= 72 bytes, recebido {len(payload)}"}

    # ==========================================
    # BLOCO 1: POSITION (29 bytes iniciais)
    # ==========================================
    pos_data = payload[0:29]
    
    time_str = parse_datetime(pos_data[0:4])
    
    # 1. Extração da flag de Course & Status (Bytes 15 e 16) [cite: 145, 166]
    course_status_int = struct.unpack('>H', pos_data[15:17])[0]
    
    # Bit 12: Estado do GPS (0: NO FIX, 1: FIX)
    is_gps_fixed = bool((course_status_int >> 12) & 1)

    # Bit 11: Longitude (0: Leste [+], 1: Oeste [-]) 
    is_west = bool((course_status_int >> 11) & 1)
    # Bit 10: Latitude (0: Sul [-], 1: Norte [+]) 
    is_north = bool((course_status_int >> 10) & 1)
    
    # 2. Lê as coordenadas forçando o valor absoluto inicial
    latitude = abs(parse_lat_lon(pos_data[4:8]))
    longitude = abs(parse_lat_lon(pos_data[8:12]))
    
    # 3. Aplica os sinais matemáticos de acordo com o hemisfério
    if not is_north:  # Hemisfério Sul
        latitude = -latitude
        
    if is_west:       # Hemisfério Oeste
        longitude = -longitude
    
    # Altitude: 2 bytes Signed INT
    altitude = struct.unpack('>h', pos_data[12:14])[0]
    
    # Velocidade: 1 byte Unsigned (Nota: O manual cita 'Unsigned 16 bits' mas aloca apenas 1 byte. Lemos como 1 byte)
    speed = pos_data[14]
    
    course_status = format_hex_string(pos_data[15:17])
    satellites = pos_data[17]
    
    # Dados GSM LBS
    mcc = struct.unpack('>H', pos_data[18:20])[0]
    mnc = struct.unpack('>H', pos_data[20:22])[0]
    lac = struct.unpack('>H', pos_data[22:24])[0]
    cell_id = struct.unpack('>I', pos_data[24:28])[0]
    gsm_signal = pos_data[28]

    # ==========================================
    # BLOCO 2: INFORMAÇÕES DO VEÍCULO (43 bytes)
    # ==========================================
    device_status_bytes = payload[29:31]
    battery_level_percent = payload[31]
    battery_voltage = parse_voltage(payload[32:34])
    external_voltage = parse_voltage(payload[34:36])
    
    # Quilometragem (4 bytes Unsigned INT, em metros)
    mileage_meters = struct.unpack('>I', payload[36:40])[0]
    
    # Horímetro (4 bytes Unsigned INT, em segundos)
    hour_meter_seconds = struct.unpack('>I', payload[40:44])[0]
    
    # Driver ID (10 bytes)
    driver_id_raw = payload[44:54]

    return {
        "packet_type": "Location Data",
        "gps_data": {
            "timestamp_utc": time_str,
            "fix_status": "FIX" if is_gps_fixed else "NO FIX",
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "altitude_meters": altitude,
            "speed_kmh": speed,
            "satellites_connected": satellites,
            "course_and_status_hex": course_status
        },
        "network_lbs": {
            "mcc": mcc,
            "mnc": mnc,
            "lac": lac,
            "cell_id": cell_id,
            "gsm_signal_strength": gsm_signal
        },
        "telemetry": {
            "status": parse_device_status(device_status_bytes),
            "battery_level_percent": battery_level_percent,
            "internal_battery_voltage": f"{battery_voltage}V",
            "external_power_voltage": f"{external_voltage}V",
            "mileage_km": mileage_meters / 1000.0,
            "engine_hour_meter_hours": round(hour_meter_seconds / 3600.0, 2),
            "driver_id_hex": format_hex_string(driver_id_raw)
        }
    }