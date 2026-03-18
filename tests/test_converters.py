"""
Suíte de testes automatizados para os conversores de dados do protocolo GTK LW+ 4G.
"""

import unittest
from src.utils.converters import parse_lat_lon, parse_voltage

class TestProtocolConverters(unittest.TestCase):

    def test_latitude_conversion(self):
        """
        Testa a conversão de Latitude usando o exemplo do manual.
        Raw bytes: FD 09 F9 B3 -> Result: -27.598834
        """
        raw_lat = bytes.fromhex("FD09F9B3")
        lat = parse_lat_lon(raw_lat)
        
        # Usamos assertAlmostEqual devido a possíveis dízimas na divisão por 1.800.000
        self.assertAlmostEqual(lat, -27.598834, places=6) # [cite: 184-188]

    def test_longitude_conversion(self):
        """
        Testa a conversão de Longitude usando o exemplo do manual.
        Raw bytes: FA C9 00 A2 -> Result: -48.605777
        """
        raw_lon = bytes.fromhex("FAC900A2")
        lon = parse_lat_lon(raw_lon)
        
        self.assertAlmostEqual(lon, -48.605777, places=6) # [cite: 198-203]

    def test_internal_battery_voltage_conversion(self):
        """
        Testa a conversão da tensão da bateria interna.
        Exemplo 1: 0x01 0x9A -> 4.10V
        Exemplo 2: 0x01 0x7C -> 3.80V
        """
        vol_4_1v = parse_voltage(bytes.fromhex("019A"))
        self.assertEqual(vol_4_1v, 4.10) # [cite: 211]
        
        vol_3_8v = parse_voltage(bytes.fromhex("017C"))
        self.assertEqual(vol_3_8v, 3.80) # [cite: 212]

    def test_external_power_voltage_conversion(self):
        """
        Testa a conversão da tensão da alimentação externa.
        Exemplo 1: 0x0B 0xB8 -> 30.00V
        Exemplo 2: 0x04 0xA1 -> 11.85V
        """
        ext_30v = parse_voltage(bytes.fromhex("0BB8"))
        self.assertEqual(ext_30v, 30.00) # [cite: 215]
        
        ext_11_85v = parse_voltage(bytes.fromhex("04A1"))
        self.assertEqual(ext_11_85v, 11.85) # [cite: 216]

if __name__ == '__main__':
    unittest.main()