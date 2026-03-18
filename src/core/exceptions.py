"""
Módulo contendo as exceções customizadas para o parser do protocolo GTK LW+ 4G.
"""

class ParserError(Exception):
    """Classe base para todas as exceções de parsing."""
    pass

class InvalidStartBitError(ParserError):
    """Lançada quando os bytes iniciais do pacote não correspondem a 0x78 0x78."""
    pass

class InvalidLengthError(ParserError):
    """Lançada quando o tamanho real do pacote não bate com o campo Size."""
    pass

class CRCMismatchError(ParserError):
    """Lançada quando o cálculo do CRC falha na validação."""
    pass

class UnknownPIDError(ParserError):
    """Lançada quando o pacote possui um PID não suportado ou desconhecido."""
    pass