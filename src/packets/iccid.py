"""
Módulo responsável pelo parser do pacote de Informação do ICCID (PID 0x94).
"""

from src.utils.converters import format_hex_string

def parse_iccid(payload: bytes) -> dict:
    """
    Decodifica o pacote ICCID Data (0x94).
    A estrutura esperada[cite: 334]:
    - FLAG (1 byte)
    - Device ID / IMEI (8 bytes)
    - IMSI (8 bytes)
    - ICCID (10 bytes)
    
    Args:
        payload (bytes): Information Content extraído do pacote.
    """
    if len(payload) < 27: # 1 + 8 + 8 + 10 = 27 bytes [cite: 334]
        return {"error": f"Tamanho insuficiente para pacote ICCID. Recebido {len(payload)} bytes."}

    flag = payload[0]
    
    # Extração e formatação do IMEI (remove zero à esquerda se necessário) [cite: 334]
    imei_str = payload[1:9].hex()
    if imei_str.startswith('0'):
        imei_str = imei_str[1:]
        
    # Extração do IMSI (8 bytes) [cite: 334]
    imsi_str = payload[9:17].hex()
    if imsi_str.startswith('0'):
        imsi_str = imsi_str[1:]
        
    # Extração do ICCID (10 bytes / 20 dígitos) [cite: 334]
    iccid_str = payload[17:27].hex()

    return {
        "packet_type": "ICCID Information",
        "flag_fixed": f"0x{flag:02X}",
        "device_id_imei": imei_str,
        "sim_card_imsi": imsi_str,
        "sim_card_iccid": iccid_str,
        "raw_payload": format_hex_string(payload)
    }