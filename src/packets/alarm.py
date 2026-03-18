"""
Módulo responsável pelo parser do pacote de Alarme (PID 0x16).
"""

import struct
from src.utils.converters import (
    parse_lat_lon, parse_datetime, parse_voltage, format_hex_string
)
from src.packets.location import parse_device_status

# Tabela de Tipos de Alarme conforme a documentação GTK LW+ 4G
ALARM_TYPES = {
    0x00: "Normal",
    0x01: "SOS",
    0x02: "Power Cut Alarm (Corte de Energia)",
    0x03: "Shock Alarm (Vibração)",
    0x04: "Fence In Alarm (Entrou na Cerca)",
    0x05: "Fence Out Alarm (Saiu da Cerca)",
    0x06: "Speed Alarm (Excesso de Velocidade)",
    0x07: "Digital Input 2",
    0x09: "Move Alarm (Movimento Indevido)",
    0x0A: "External Battery Connected",
    0x0B: "Sim Card removed Alarm",
    0x0C: "Low Battery Alarm",
    0x0D: "Digital Output 1",
    0x0F: "Disassemble Alarm (Desmontagem)",
    0x10: "ACC On Alarm (Ignição Ligada)",
    0x11: "ACC Off Alarm (Ignição Desligada)",
    0x12: "Change ignition source",
    0x13: "Rapid acceleration alarm (Aceleração Brusca)",
    0x14: "Rapid deceleration / Sharp turn alarm", # O manual sobrepõe 0x14
    0x16: "Insert Driver ID",
    0x17: "Remove Driver ID",
    0x18: "Unauthorized Driver ID",
    0x19: "Card reading fails (Removed)",
    0x1A: "Card reading failed (Data error)"
}

def parse_alarm(payload: bytes) -> dict:
    """
    Decodifica o pacote Alarm Data (0x16).
    
    Args:
        payload (bytes): Information Content extraído do pacote.
    """
    if len(payload) < 73: # Posição(29) + Alarme(1) + Telemetria(25) + Reservado(18) = 73
        return {"error": f"Tamanho insuficiente para Alarme. Recebido {len(payload)} bytes."}

    # Reutilizamos a lógica de extração da Posição (29 bytes)
    pos_data = payload[0:29]
    time_str = parse_datetime(pos_data[0:4])
    
    course_status_int = struct.unpack('>H', pos_data[15:17])[0]
    is_gps_fixed = bool((course_status_int >> 12) & 1)
    is_west = bool((course_status_int >> 11) & 1)
    is_north = bool((course_status_int >> 10) & 1)
    
    latitude = abs(parse_lat_lon(pos_data[4:8]))
    longitude = abs(parse_lat_lon(pos_data[8:12]))
    
    if not is_north:
        latitude = -latitude
    if is_west:
        longitude = -longitude
    speed = pos_data[14]

    # Extração do Tipo de Alarme (1 byte após a Posição)
    alarm_byte = payload[29]
    alarm_description = ALARM_TYPES.get(alarm_byte, f"Alarme Desconhecido (0x{alarm_byte:02X})")

    # Extração do resto da Telemetria
    device_status_bytes = payload[30:32]
    battery_level_percent = payload[32]
    battery_voltage = parse_voltage(payload[33:35])
    external_voltage = parse_voltage(payload[35:37])
    
    mileage_meters = struct.unpack('>I', payload[37:41])[0]
    hour_meter_seconds = struct.unpack('>I', payload[41:45])[0]
    driver_id_raw = payload[45:55]
    
    # Os últimos 18 bytes (payload[55:73]) são reservados para uso futuro segundo o manual

    return {
        "packet_type": "Alarm Data",
        "alarm_event": {
            "code": f"0x{alarm_byte:02X}",
            "description": alarm_description
        },
        "gps_data": {
            "timestamp_utc": time_str,
            "fix_status": "FIX" if is_gps_fixed else "NO FIX",
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "speed_kmh": speed,
        },
        "telemetry": {
            "status": parse_device_status(device_status_bytes),
            "battery_level_percent": battery_level_percent,
            "external_power_voltage": f"{external_voltage}V",
            "mileage_km": mileage_meters / 1000.0,
            "engine_hour_meter_hours": round(hour_meter_seconds / 3600.0, 2),
            "driver_id_hex": format_hex_string(driver_id_raw)
        }
    }