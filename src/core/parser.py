"""
Orquestrador central do parser. 
Responsável por validar a estrutura do pacote, calcular o CRC e rotear para o PID correto.
"""

import struct
from src.core.exceptions import (
    InvalidStartBitError, InvalidLengthError, CRCMismatchError, UnknownPIDError
)
from src.utils.crc import calculate_crc16
from src.utils.converters import format_hex_string

from src.packets.login import parse_login
from src.packets.location import parse_location
from src.packets.heartbeat import parse_heartbeat
from src.packets.alarm import parse_alarm
from src.packets.iccid import parse_iccid
from src.packets.transparent import parse_transparent_server, parse_transparent_device
from src.packets.ble import parse_ble_downlink, parse_ble_uplink

# Dicionário de roteamento (vamos preencher conforme criarmos os parsers de cada pacote)
# Exemplo futuro: { 0x01: parse_login, 0x12: parse_location }
PID_ROUTER = {
    0x01: parse_login,
    0x12: parse_location,
    0x13: parse_heartbeat,
    0x16: parse_alarm,
    0x94: parse_iccid,
    0x9B: parse_transparent_server,
    0x9C: parse_transparent_device,
    0x9D: parse_ble_downlink,
    0x9E: parse_ble_uplink
}   

def parse_packet(hex_data: str) -> dict:
    """
    Recebe a string hexadecimal bruta do CMD, valida e roteia para o parser específico.
    
    Args:
        hex_data (str): String hexadecimal fornecida pelo usuário.
        
    Returns:
        dict: Dicionário contendo todos os dados parseados e traduzidos.
    """
    # 1. Limpeza e conversão para bytes
    hex_string = hex_data.replace(" ", "").replace("\n", "").strip()
    try:
        raw_bytes = bytes.fromhex(hex_string)
    except ValueError:
        raise ValueError("A string fornecida não é um hexadecimal válido.")

    # Verifica tamanho mínimo (Start(2) + PID(1) + Size(2) + Seq(2) + Model(1) + CRC(2) + End(2) = 12 bytes mínimos)
    if len(raw_bytes) < 12:
        raise InvalidLengthError(f"Pacote muito curto. Tamanho mínimo é 12 bytes, recebido {len(raw_bytes)} bytes.")

    # 2. Validação do Start Bit (0x78 0x78) [cite: 258, 260]
    if raw_bytes[0:2] != b'\x78\x78':
        raise InvalidStartBitError(f"Start bit inválido: {format_hex_string(raw_bytes[0:2])}. Esperado: 78 78")

    # 3. Extração dos metadados iniciais
    pid = raw_bytes[2]
    packet_size = struct.unpack('>H', raw_bytes[3:5])[0]
    expected_total_length = 5 + packet_size
    
    if len(raw_bytes) != expected_total_length:
        raise InvalidLengthError(
            f"Inconsistência de tamanho. Informado no Size: {packet_size} "
            f"(Total esperado: {expected_total_length}), Tamanho real: {len(raw_bytes)}"
        )

    # 4. Validação do CRC
    crc_payload = raw_bytes[2:-4] 
    expected_crc = struct.unpack('>H', raw_bytes[-4:-2])[0]
    calculated_crc = calculate_crc16(crc_payload)

    if calculated_crc != expected_crc:
        raise CRCMismatchError(f"Falha de CRC. Calculado: {calculated_crc:04X}, Esperado: {expected_crc:04X}")

    # 5. Extração de Sequence, Device Model e Information Content
    sequence = struct.unpack('>H', raw_bytes[5:7])[0]
    
    # Se o tamanho do pacote (Size) for maior que 6 (Seq + CRC + EndBit), significa que há Payload e Device Model
    if packet_size > 6:
        device_model = f"0x{raw_bytes[7]:02X}"
        information_content = raw_bytes[8:-4]
    else:
        device_model = "N/A" # Pacotes como Heartbeat não possuem Device Model
        information_content = b''

    parsed_result = {
        "header": {
            "start_bit": format_hex_string(raw_bytes[0:2]),
            "pid": f"0x{pid:02X}",
            "size_field": packet_size,
            "sequence": sequence,
            "device_model": device_model,
            "crc": f"0x{expected_crc:04X}",
            "end_bit": format_hex_string(raw_bytes[-2:])
        },
        "payload": {}
    }

    # 7. Roteamento para o parser do PID específico
    if pid in PID_ROUTER:
        parsed_result["payload"] = PID_ROUTER[pid](information_content)
    else:
        parsed_result["payload"] = {
            "raw_information_content": format_hex_string(information_content),
            "status": "Aviso: Nenhum parser implementado para este PID ainda."
        }

    return parsed_result