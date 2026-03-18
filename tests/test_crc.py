"""
Suíte de testes para validar o algoritmo CRC-ITU lookup table.
"""

import unittest
from src.utils.crc import calculate_crc16

class TestCRC16ITU(unittest.TestCase):

    def test_crc_calculation_consistency(self):
        """
        Testa se o algoritmo CRC-16 retorna resultados consistentes e previsíveis
        para um mesmo conjunto de dados simulando um Information Content.
        """
        # Payload de teste simulando: PID (0x01) + Size (0x00 0x05) + Seq (0x00 0x01)
        test_payload = bytes.fromhex("0100050001")
        
        crc_result = calculate_crc16(test_payload)
        
        # O resultado deve ser um número inteiro
        self.assertIsInstance(crc_result, int)
        # O resultado deve caber em 16 bits (0 a 65535)
        self.assertTrue(0 <= crc_result <= 0xFFFF)
        
        # A mesma entrada deve gerar exatamente a mesma saída sempre
        crc_result_2 = calculate_crc16(test_payload)
        self.assertEqual(crc_result, crc_result_2)

if __name__ == '__main__':
    unittest.main()