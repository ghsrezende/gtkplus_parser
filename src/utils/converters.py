"""
Módulo utilitário para conversão de tipos de dados do protocolo.
Todos os dados numéricos respeitam a ordenação Big Endian.
"""

import struct
from datetime import datetime, timezone


def parse_lat_lon(data: bytes) -> float:
    """
    Converte 4 bytes em coordenadas geográficas (Latitude ou Longitude).
    A especificação define como INT32 Big Endian, dividido por 1.800.000.
    
    Args:
        data (bytes): 4 bytes extraídos do pacote.
        
    Returns:
        float: Coordenada em graus decimais (deg. dddddd).
    """
    # '>i' lê como um signed integer de 4 bytes em Big Endian
    value_int32 = struct.unpack('>i', data)[0]
    return value_int32 / 1800000.0


def parse_datetime(data: bytes) -> str:
    """
    Converte 4 bytes (Unix Timestamp) em uma string de data e hora UTC.
    
    Args:
        data (bytes): 4 bytes representando os segundos desde 1970/01/01.
        
    Returns:
        str: Data e hora formatada em UTC.
    """
    # '>I' lê como um unsigned integer de 4 bytes em Big Endian
    timestamp = struct.unpack('>I', data)[0]
    dt_utc = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    return dt_utc.strftime('%Y-%m-%d %H:%M:%S UTC')


def parse_voltage(data: bytes) -> float:
    """
    Converte 2 bytes referentes a Tensão (Bateria ou Externa).
    Valores representados com precisão de 0.01V.
    
    Args:
        data (bytes): 2 bytes extraídos do pacote.
        
    Returns:
        float: Valor da tensão em Volts (V).
    """
    # '>H' lê como um unsigned short de 2 bytes em Big Endian
    voltage_raw = struct.unpack('>H', data)[0]
    return voltage_raw / 100.0


def format_hex_string(data: bytes) -> str:
    """
    Formata bytes em uma string legível separada por espaços.
    Exemplo: b'\x78\x78' -> '78 78'
    """
    return ' '.join(f'{b:02X}' for b in data)