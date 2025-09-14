from funcoes import TangentePerdas, ParametrosDistribuidos, PropagacaoImpedancia, TransmissaoPotencia, AnaliseLinha
import numpy as np


def menu_tangente_perdas():
    """
    Coleta dados do usuário e calcula a tangente de perdas.
    """
    try:
        print("--- Cálculo da Tangente de Perdas ---")
        sig = float(input("Digite a condutividade do material (σ) em S/m: "))
        er_linha = float(input("Digite a parte real da permissividade relativa (ε'): "))
        er_duas_linhas = float(input("Digite a parte imaginária da permissividade relativa (ε''): "))
        freq_hz = float(input("Digite a frequência de operação (f) em Hz: "))
        
        material = TangentePerdas(sig, er_linha, er_duas_linhas)
        tan_delta = material.calcular(freq_hz)
        
        print(f"\nResultado:")
        print(f"A tangente de perdas é: {tan_delta:.6f}")
        
        if tan_delta < 0.1:
            classificacao = "Bom dielétrico (baixas perdas)"
        elif tan_delta > 10:
            classificacao = "Bom condutor (altas perdas)"
        else:
            classificacao = "Quase-condutor (perdas intermediárias)"
        
        print(f"Classificação do material nesta frequência: {classificacao}\n")

    except ValueError:
        print("\nErro: Entrada inválida. Por favor, insira apenas números.\n")
    except ZeroDivisionError:
        print("\nErro: A frequência não pode ser zero para este cálculo.\n")

def menu_parametros_distribuidos():
    """
    Coleta dados e calcula os parâmetros distribuídos R, L, G, C de um cabo coaxial.
    """
    try:
        print("--- Cálculo dos Parâmetros Distribuídos para Cabo Coaxial ---")
        print("Forneça os dados conforme solicitado (use '.' para decimais).")
        
        raio_a = float(input("Raio do condutor interno (a) em mm: ")) / 1000 # Converte para metros
        raio_b = float(input("Raio interno do condutor externo (b) em mm: ")) / 1000 # Converte para metros
        freq_hz = float(input("Frequência de operação (f) em Hz: "))
        er = float(input("Permissividade relativa do dielétrico (εr): "))
        tan_perdas = float(input("Tangente de perdas do dielétrico (tan δ): "))
        sigma_c = float(input("Condutividade do condutor (σc) em S/m (ex: Cobre = 5.8e7): "))

        # Cria o objeto e calcula os parâmetros
        cabo = ParametrosDistribuidos(raio_a, raio_b, freq_hz, er, tan_perdas, sigma_c)
        params = cabo.calcular()
        
        print("\n--- Resultados ---")
        print(f"Resistência por metro (R):   {params['R']:.4f} Ω/m")
        print(f"Indutância por metro (L):    {params['L'] * 1e9:.4f} nH/m")
        print(f"Condutância por metro (G):   {params['G'] * 1e6:.4f} μS/m")
        print(f"Capacitância por metro (C):  {params['C'] * 1e12:.4f} pF/m\n")

    except ValueError:
        print("\nErro: Entrada inválida. Por favor, insira apenas números.\n")
    except ZeroDivisionError:
        print("\nErro: Frequência, raios e condutividade não podem ser zero.\n")
    except Exception as e:
        print(f"\nOcorreu um erro: {e}\n")

def menu_propagacao_impedancia():
    """
    Coleta dados e calcula a constante de propagação (gamma) e impedância (Z0).
    """
    try:
        print("--- Cálculo de Gamma e Z0 a partir dos Parâmetros Distribuídos ---")
        R = float(input("Resistência por metro (R) em Ω/m: "))
        L = float(input("Indutância por metro (L) em H/m (ex: 1e-6 para 1 µH/m): "))
        G = float(input("Condutância por metro (G) em S/m: "))
        C = float(input("Capacitância por metro (C) em F/m (ex: 20e-12 para 20 pF/m): "))
        freq_hz = float(input("Frequência de operação (f) em Hz: "))

        # Cria o objeto e realiza os cálculos
        linha = PropagacaoImpedancia(R, L, G, C, freq_hz)
        gamma = linha.calcular_gamma()
        Z0 = linha.calcular_z0()
        
        alpha = gamma.real  # Constante de atenuação em Np/m
        beta = gamma.imag   # Constante de fase em rad/m

        print("\n--- Resultados ---")
        print(f"Impedância Característica (Z₀): {Z0.real:.4f} + {Z0.imag:.4f}j Ω")
        print(f"Constante de Propagação (γ):   {gamma.real:.4f} + {gamma.imag:.4f}j")
        print(f"  -> Constante de Atenuação (α): {alpha:.4f} Np/m")
        print(f"  -> Constante de Fase (β):      {beta:.4f} rad/m\n")

    except ValueError:
        print("\nErro: Entrada inválida. Por favor, insira apenas números.\n")
    except Exception as e:
        print(f"\nOcorreu um erro: {e}\n")

def menu_transmissao_potencia():
    """
    Coleta dados e calcula a perda de potência em uma linha.
    """
    try:
        print("--- Cálculo de Perda de Potência na Linha ---")
        alpha = float(input("Digite a constante de atenuação (α) em Np/m: "))
        comprimento = float(input("Digite o comprimento da linha em metros: "))

        # Cria o objeto e calcula
        linha = TransmissaoPotencia(alpha, comprimento)
        razao_potencia = linha.calcular_razao_potencia()
        perda_db = linha.calcular_perda_db()
        
        percentual_transmitido = razao_potencia * 100
        percentual_perdido = (1 - razao_potencia) * 100

        print("\n--- Resultados ---")
        print(f"Razão P_out / P_in: {razao_potencia:.4f}")
        print(f"Potência transmitida: {percentual_transmitido:.2f}% do total")
        print(f"Potência perdida: {percentual_perdido:.2f}% do total")
        print(f"Perda de potência na linha: {perda_db:.4f} dB\n")

    except ValueError:
        print("\nErro: Entrada inválida. Por favor, insira apenas números.\n")
    except Exception as e:
        print(f"\nOcorreu um erro: {e}\n")

def menu_analise_linha():
    """
    Coleta dados e realiza a análise completa da linha:
    ΓL, Zin, SWR, e localização dos máximos/mínimos de tensão.
    """
    try:
        print("--- Análise da Linha Terminada ---")
        
        # Função auxiliar para ler números complexos
        def ler_complexo(nome_variavel):
            real = float(input(f"  -> {nome_variavel} - Parte Real: "))
            imag = float(input(f"  -> {nome_variavel} - Parte Imaginária: "))
            return complex(real, imag)

        print("\n(1) Forneça os parâmetros da linha e da carga:")
        Z0 = ler_complexo("Impedância Característica (Z₀) em Ω")
        gamma = ler_complexo("Constante de Propagação (γ)")
        ZL = ler_complexo("Impedância da Carga (ZL) em Ω")
        comprimento = float(input("  -> Comprimento da linha (L) em metros: "))

        # Cria o objeto e realiza os cálculos
        linha = AnaliseLinha(Z0, gamma, ZL, comprimento)
        
        coef_reflexao = linha.calcular_coef_reflexao_carga()
        zin = linha.calcular_impedancia_entrada()
        swr = linha.calcular_swr()
        locais = linha.localizar_primeiro_max_e_min()
        l_max = locais['l_max']
        l_min = locais['l_min']

        print("\n--- Resultados da Análise ---")
        print(f"Coeficiente de Reflexão na Carga (ΓL): {coef_reflexao.real:.4f} + {coef_reflexao.imag:.4f}j")
        print(f"  -> Magnitude: {np.abs(coef_reflexao):.4f}")
        print(f"  -> Ângulo: {np.angle(coef_reflexao, deg=True):.4f} graus")
        print(f"\nImpedância de Entrada (Zin): {zin.real:.4f} + {zin.imag:.4f}j Ω")
        print(f"Razão de Onda Estacionária (SWR): {swr:.4f}")
        
        print(f"\nDistância da carga ao 1º Máximo de Tensão: {l_max:.4f} m")
        print(f"Distância da carga ao 1º Mínimo de Tensão: {l_min:.4f} m\n")

    except ValueError:
        print("\nErro: Entrada inválida. Por favor, insira apenas números.\n")
    except Exception as e:
        print(f"\nOcorreu um erro inesperado: {e}\n")


def main():
    """
    Função principal que executa a calculadora CLI.
    """
    print("\t\t=== Calculadora para a disciplina de Linhas de Transmissão e Ondas ===\n")
    
    while True:
        print("\tEscolha a operação:")
        print("\t(1)\tCalcular a tangente de perdas de um material")
        print("\t(2)\tCalcular os parâmetros distribuídos (R, L, G, C)")
        print("\t(3)\tConstante de propagação (γ) & Impedância característica (Z₀)")
        print("\t(4)\tTransmissão de Potência")
        print("\t(5)\tAnálise da Linha (Reflexão, Z_in, SWR)") # Última opção
        print("\t(0)\tEncerrar o programa\n")
        
        escolha = input("Digite o número da sua escolha: ")
        print("-" * 70)

        if escolha == '1':
            menu_tangente_perdas()
        elif escolha == '2':
            menu_parametros_distribuidos()
        elif escolha == '3':
            menu_propagacao_impedancia()
        elif escolha == '4':
            menu_transmissao_potencia()
        elif escolha == '5':
            menu_analise_linha() # Nova chamada
        elif escolha == '0':
            print("Encerrando o programa. Até logo!")
            break
        else:
            print("Opção inválida. Por favor, tente novamente.\n")
        
        print("-" * 70)




if __name__ == "__main__":
    main()

