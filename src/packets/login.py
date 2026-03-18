"""
Módulo responsável por fazer o parser do pacote de Login (PID 0x01).
"""

from src.utils.converters import format_hex_string

def parse_login(information_content: bytes) -> dict:
    """
    Decodifica o Information Content do pacote de Login.
    
    A estrutura esperada no Information Content (após Start Bit, Size, Sequence e Device Model) é:
    - Device ID (IMEI): 8 bytes
    - Firmware Version: 2 bytes
    - Protocol Version: 2 bytes
    
    Args:
        information_content (bytes): Os bytes referentes à carga útil do pacote.
        
    Returns:
        dict: Dicionário contendo os dados traduzidos do pacote de login.
    """
    # Verifica se há o tamanho mínimo esperado para extrair IMEI (8), FW (2) e Protocolo (2)
    # Nota: Alguns hardwares enviam o Device Model (1 byte) dentro do Payload em vez do Header.
    # Vamos assumir a extração dos 8 primeiros bytes como o IMEI.
    if len(information_content) < 8:
        return {"error": "Tamanho do Information Content insuficiente para Login."}

    # 1. Extração do IMEI (8 bytes)
    raw_imei = information_content[0:8]
    # Converte os bytes para string hexadecimal e remove o primeiro '0' se for um IMEI de 15 dígitos
    imei_str = raw_imei.hex()
    if imei_str.startswith('0'):
        imei_str = imei_str[1:]

    # 2. Extração de Firmware e Protocolo (se existirem no pacote)
    fw_version = "Desconhecido"
    protocol_version = "Desconhecido"
    
    # Se o pacote tiver 12 bytes ou mais no payload (8 IMEI + 2 FW + 2 PROT)
    if len(information_content) >= 12:
        fw_raw = information_content[8:10]
        protocol_raw = information_content[10:12]
        
        # Exemplo: 0x0205 vira V2.05
        fw_version = f"V{fw_raw[0]}.{fw_raw[1]:02d}"
        # Exemplo: 0x0211 vira V2.1.1
        protocol_version = f"V{protocol_raw[0]}.{protocol_raw[1] // 10}.{protocol_raw[1] % 10}"

    return {
        "packet_type": "Login Information",
        "device_id_imei": imei_str,
        "firmware_version": fw_version,
        "protocol_version": protocol_version,
        "raw_payload": format_hex_string(information_content)
    }