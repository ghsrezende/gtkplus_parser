"""
Módulo responsável pelo parser dos pacotes de Transmissão Transparente (PID 0x9B e 0x9C).
"""

import struct
from src.utils.converters import format_hex_string, parse_lat_lon, parse_datetime, parse_voltage
from src.packets.location import parse_device_status

def parse_transparent_server(payload: bytes) -> dict:
    """
    Decodifica o pacote Transmissão Transparente enviado do Servidor (0x9B) [cite: 338-342].
    """
    if len(payload) < 4:
        return {"error": "Tamanho insuficiente para payload 0x9B"}

    server_flag = payload[0:4]
    transparent_data = payload[4:]

    return {
        "packet_type": "Transparent Transmission (Server to Device)",
        "server_flag": format_hex_string(server_flag),
        "transparent_data_hex": format_hex_string(transparent_data)
    }

def parse_transparent_device(payload: bytes) -> dict:
    """
    Decodifica o pacote Transmissão Transparente enviado do Dispositivo (0x9C) [cite: 349-353].
    Atenção: A Telemetria (6 bytes) está no final do pacote, após um payload de tamanho variável.
    """
    # Minimo = Position(29) + DataType(1) + Status(2) + BatVol(2) + ExtVol(2) = 36 bytes 
    if len(payload) < 36:
        return {"error": "Tamanho insuficiente para payload 0x9C"}

    # Bloco 1: Position (29 bytes iniciais) 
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
    
    data_type = payload[29]
    
    # Bloco 2: Telemetria no FINAL do pacote (6 bytes de trás pra frente) 
    trailing_start = len(payload) - 6
    status_bytes = payload[trailing_start : trailing_start + 2]
    battery_voltage = parse_voltage(payload[trailing_start + 2 : trailing_start + 4])
    external_voltage = parse_voltage(payload[trailing_start + 4 : len(payload)])
    
    # Bloco 3: O Transparent Data é o recheio do sanduíche 
    transparent_data = payload[30:trailing_start]

    return {
        "packet_type": "Transparent Transmission (Device to Server)",
        "gps_data": {
            "timestamp_utc": time_str,
            "fix_status": "FIX" if is_gps_fixed else "NO FIX",
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6)
        },
        "module_type_id": f"0x{data_type:02X}",
        "transparent_data_hex": format_hex_string(transparent_data),
        "telemetry": {
            "status": parse_device_status(status_bytes),
            "internal_battery_voltage": f"{battery_voltage}V",
            "external_power_voltage": f"{external_voltage}V"
        }
    }