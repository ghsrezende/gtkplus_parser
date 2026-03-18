"""
Módulo responsável pelo parser do pacote de Status/Heartbeat (PID 0x13).
"""

def parse_heartbeat(payload: bytes) -> dict:
    """
    Decodifica o pacote de Heartbeat.
    De acordo com o protocolo, este pacote é usado apenas para manter a conexão TCP ativa
    e não possui Information Content adicional além do Sequence Number (já lido no Header).
    
    Args:
        payload (bytes): Information content (esperado estar vazio).
    """
    return {
        "packet_type": "Status Information (Heartbeat)",
        "action": "Manter conexão TCP/IP ativa",
        "description": "O servidor deve responder com um pacote de ACK contendo o mesmo Sequence Number."
    }