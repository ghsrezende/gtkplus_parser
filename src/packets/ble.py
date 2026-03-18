"""
Módulo responsável pelo parser dos pacotes de comunicação BLE (PID 0x9D e 0x9E).
"""

import struct
from src.utils.converters import format_hex_string, parse_datetime

# Tabela de Tipos de Dispositivo BLE conforme manual [cite: 386]
BLE_DEVICE_TYPES = {
    0x00: "Temperature Sensor",
    0x01: "Humidity Sensor",
    0x02: "Pressure Sensor",
    0x03: "Door Sensor",
    0x04: "Beacon Identifier",
    0x05: "Relay Actuator",
    0x06: "Fuel Level Sensor",
    0x07: "OBD-II BLE Adapter",
    0x09: "TPMS",
    0x10: "Custom Vendor Device"
}

def parse_ble_downlink(payload: bytes) -> dict:
    """
    Decodifica o comando BLE (Server to Device) - PID 0x9D [cite: 363-367].
    """
    if len(payload) < 15: # Tamanho mínimo do cabeçalho BLE Downlink [cite: 367]
        return {"error": "Tamanho insuficiente para pacote BLE Downlink."}

    server_flag = format_hex_string(payload[0:4])
    ble_version = payload[4]
    device_type = payload[5]
    mac_address = format_hex_string(payload[6:12]).replace(" ", ":")
    cmd_id = payload[12]
    payload_len = struct.unpack('>H', payload[13:15])[0]
    
    cmd_payload = format_hex_string(payload[15 : 15 + payload_len])

    return {
        "packet_type": "BLE Data Downlink (Server to Device)",
        "server_flag": server_flag,
        "ble_protocol_version": f"0x{ble_version:02X}",
        "accessory_type": BLE_DEVICE_TYPES.get(device_type, f"Unknown (0x{device_type:02X})"),
        "target_mac_address": mac_address,
        "command_id": f"0x{cmd_id:02X}",
        "command_payload_hex": cmd_payload
    }

def parse_ble_uplink(payload: bytes) -> dict:
    """
    Decodifica o dado BLE (Device to Server) - PID 0x9E [cite: 377-381].
    """
    if len(payload) < 15: # Tamanho mínimo do cabeçalho BLE Uplink [cite: 381]
        return {"error": "Tamanho insuficiente para pacote BLE Uplink."}

    ble_version = payload[0]
    device_type = payload[1]
    mac_address = format_hex_string(payload[2:8]).replace(" ", ":")
    
    # RSSI é lido como Signed INT de 8 bits (byte) [cite: 381]
    rssi = struct.unpack('>b', payload[8:9])[0]
    timestamp = parse_datetime(payload[9:13])
    payload_len = struct.unpack('>H', payload[13:15])[0]
    
    ble_payload_raw = payload[15 : 15 + payload_len]

    return {
        "packet_type": "BLE Data Uplink (Device to Server)",
        "ble_protocol_version": f"0x{ble_version:02X}",
        "accessory_type": BLE_DEVICE_TYPES.get(device_type, f"Unknown (0x{device_type:02X})"),
        "mac_address": mac_address,
        "rssi_dbm": rssi,
        "timestamp_utc": timestamp,
        "sensor_payload_hex": format_hex_string(ble_payload_raw)
    }