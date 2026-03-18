"""
Ponto de entrada do sistema.
Fornece uma interface de linha de comando (CMD) para o usuário colar os pacotes
hexadecimais recebidos do rastreador e visualizar o resultado do parser.
"""

import sys
import json
import traceback

# Ajuste no path para garantir que as importações absolutas (src.x.y) funcionem corretamente
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.parser import parse_packet
from src.core.exceptions import ParserError

def main():
    print("=====================================================")
    print(" GTK LW+ 4G PROTOCOL PARSER - INICIADO")
    print(" Desenvolvido com padrões PEP8 para sistemas de alta performance.")
    print("=====================================================")
    print("Instruções:")
    print("- Cole o pacote em formato Hexadecimal (ex: 78 78 01 ... 0D 0A)")
    print("- Digite 'sair' ou 'exit' para encerrar o programa.\n")

    while True:
        try:
            # Recebe o input do usuário via CMD
            user_input = input("\n[Entrada] Insira o pacote HEX: ").strip()

            if user_input.lower() in ('sair', 'exit', 'quit'):
                print("Encerrando o parser. Até logo!")
                break

            if not user_input:
                continue

            # Processa o pacote
            result = parse_packet(user_input)

            # Exibe o resultado de forma elegante e formatada
            print("\n[Saída] Pacote Decodificado com Sucesso:")
            print(json.dumps(result, indent=4, ensure_ascii=False))

        except ParserError as e:
            # Erros de protocolo (CRC incorreto, tamanho inválido, etc)
            print(f"\n[ERRO DE PROTOCOLO] O pacote foi rejeitado: {e}")
        except ValueError as e:
            # Erros de formatação do texto inserido
            print(f"\n[ERRO DE DADOS] Hexadecimal inválido: {e}")
        except Exception as e:
            # Captura falhas inesperadas no código
            print(f"\n[ERRO CRÍTICO INESPERADO] {e}")
            traceback.print_exc()

if __name__ == "__main__":
    # Mantém o loop contínuo rodando quando executado via CMD
    main()