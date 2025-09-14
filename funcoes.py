import numpy as np


class TangentePerdas:
    """
    Calcula a tangente de perdas de um material dielétrico com base
    em seus parâmetros e na frequência da onda.
    """
    def __init__(self, sig, er_linha, er_duas_linhas):
        """
        Inicializa o objeto com os parâmetros do material.

        Args:
            sig (float): Condutividade do material (S/m).
            er_linha (float): Parte real da permissividade relativa (ε').
            er_duas_linhas (float): Parte imaginária da permissividade relativa (ε'').
        """
        self.sig = sig
        self.er_linha = er_linha
        self.er_duas_linhas = er_duas_linhas
        self.e0 = 8.854e-12  # Permissividade do vácuo (F/m)

    def calcular(self, freq_hz):
        """
        Calcula a tangente de perdas para uma dada frequência.

        A fórmula utilizada é: tan(δ) = (σ + ωε'') / (ωε')
        Onde ω = 2πf.

        Args:
            freq_hz (float or np.ndarray): Frequência em Hertz.

        Returns:
            float or np.ndarray: O valor da tangente de perdas.
        """
        w = 2 * np.pi * freq_hz  # Frequência angular
        
        # Permissividade complexa efetiva do material
        e_linha_eff = self.e0 * self.er_linha
        e_duas_linhas_eff = self.e0 * self.er_duas_linhas
        
        # Fórmula da tangente de perdas
        tan_delta = (self.sig + w * e_duas_linhas_eff) / (w * e_linha_eff)
        
        return tan_delta

# As classes abaixo estão prontas para serem desenvolvidas futuramente.
class ParametrosDistribuidos:
    """
    Calcula os parâmetros distribuídos R, L, G, C de um cabo coaxial.
    """
    def __init__(self, raio_a, raio_b, freq_hz, er, tan_perdas, sigma_condutor, mur_dieletrico=1):
        """
        Inicializa com os parâmetros físicos e elétricos do cabo.

        Args:
            raio_a (float): Raio do condutor interno (em metros).
            raio_b (float): Raio interno do condutor externo (em metros).
            freq_hz (float): Frequência de operação (em Hertz).
            er (float): Permissividade relativa do dielétrico.
            tan_perdas (float): Tangente de perdas do dielétrico.
            sigma_condutor (float): Condutividade do material condutor (e.g., cobre) em S/m.
            mur_dieletrico (float): Permeabilidade magnética relativa do dielétrico (geralmente 1).
        """
        self.a = raio_a
        self.b = raio_b
        self.f = freq_hz
        self.w = 2 * np.pi * freq_hz
        self.er = er
        self.tan_perdas = tan_perdas
        self.sigma_c = sigma_condutor
        
        # Constantes
        self.e0 = 8.854e-12  # F/m
        self.mu0 = 4 * np.pi * 1e-7 # H/m
        self.mu_d = mur_dieletrico * self.mu0

    def calcular(self):
        """
        Calcula os quatro parâmetros distribuídos: R, L, G, C.

        Returns:
            dict: Um dicionário com os valores de 'R', 'L', 'G', 'C'.
        """
        ln_b_a = np.log(self.b / self.a) # log natural de b/a

        # 1. Capacitância por unidade de comprimento (C)
        C = (2 * np.pi * self.er * self.e0) / ln_b_a
        
        # 2. Condutância por unidade de comprimento (G)
        # G pode ser derivada de C e da tangente de perdas
        G = self.w * C * self.tan_perdas

        # 3. Indutância por unidade de comprimento (L)
        L = (self.mu_d / (2 * np.pi)) * ln_b_a

        # 4. Resistência por unidade de comprimento (R)
        # Devido ao efeito pelicular em altas frequências
        # Rs = resistência superficial do condutor
        Rs = np.sqrt((np.pi * self.f * self.mu_d) / self.sigma_c)
        R = (Rs / (2 * np.pi)) * ((1 / self.a) + (1 / self.b))
        
        return {'R': R, 'L': L, 'G': G, 'C': C}

class PropagacaoImpedancia:
    """
    Calcula a constante de propagação (gamma) e a impedância característica (Z0)
    de uma linha de transmissão a partir de seus parâmetros distribuídos.
    """
    def __init__(self, R, L, G, C, freq_hz):
        """
        Inicializa com os parâmetros distribuídos e a frequência.

        Args:
            R (float): Resistência por metro (Ω/m).
            L (float): Indutância por metro (H/m).
            G (float): Condutância por metro (S/m).
            C (float): Capacitância por metro (F/m).
            freq_hz (float): Frequência de operação em Hertz.
        """
        self.R = R
        self.L = L
        self.G = G
        self.C = C
        self.w = 2 * np.pi * freq_hz

    def calcular_gamma(self):
        """
        Calcula a constante de propagação complexa (gamma = alpha + j*beta).

        Fórmula: γ = sqrt((R + jωL) * (G + jωC))

        Returns:
            complex: O valor da constante de propagação (γ).
        """
        # Termos complexos da equação
        Z_serie = self.R + 1j * self.w * self.L
        Y_paralelo = self.G + 1j * self.w * self.C
        
        gamma = np.sqrt(Z_serie * Y_paralelo)
        return gamma

    def calcular_z0(self):
        """
        Calcula a impedância característica complexa (Z0).

        Fórmula: Z₀ = sqrt((R + jωL) / (G + jωC))

        Returns:
            complex: O valor da impedância característica (Z₀).
        """
        Z_serie = self.R + 1j * self.w * self.L
        Y_paralelo = self.G + 1j * self.w * self.C

        Z0 = np.sqrt(Z_serie / Y_paralelo)
        return Z0

class TransmissaoPotencia:
    """
    Calcula a perda de potência em uma linha de transmissão com perdas.
    """
    def __init__(self, alpha, comprimento):
        """
        Inicializa com a constante de atenuação e o comprimento da linha.

        Args:
            alpha (float): Constante de atenuação da linha (em Np/m).
            comprimento (float): Comprimento da linha (em metros).
        """
        self.alpha = alpha
        self.z = comprimento

    def calcular_razao_potencia(self):
        """
        Calcula a razão da potência no final da linha (P_out) pela 
        potência na entrada (P_in).

        Fórmula: P(z)/P(0) = exp(-2 * alpha * z)

        Returns:
            float: A razão P_out / P_in.
        """
        razao = np.exp(-2 * self.alpha * self.z)
        return razao

    def calcular_perda_db(self):
        """
        Calcula a perda de potência em decibéis (dB).

        Fórmula: Perda(dB) = -10 * log10(P_out / P_in)

        Returns:
            float: A perda de potência em dB.
        """
        razao = self.calcular_razao_potencia()
        perda_db = -10 * np.log10(razao)
        return perda_db

class AnaliseLinha:
    """
    Realiza a análise completa de uma linha de transmissão terminada,
    calculando coeficiente de reflexão, impedância de entrada e SWR.
    """
    def __init__(self, Z0, gamma, ZL, comprimento):
        """
        Inicializa com os parâmetros da linha e da carga.

        Args:
            Z0 (complex): Impedância característica da linha (Ω).
            gamma (complex): Constante de propagação da linha (α + jβ).
            ZL (complex): Impedância da carga (Ω).
            comprimento (float): Comprimento físico da linha (metros).
        """
        self.Z0 = Z0
        self.gamma = gamma
        self.ZL = ZL
        self.comprimento = comprimento

    def calcular_coef_reflexao_carga(self):
        """
        Calcula o coeficiente de reflexão na carga (ΓL).
        Fórmula: ΓL = (ZL - Z0) / (ZL + Z0)
        """
        return (self.ZL - self.Z0) / (self.ZL + self.Z0)

    def calcular_impedancia_entrada(self):
        """
        Calcula a impedância de entrada (Zin) vista da fonte.
        Fórmula: Zin = Z0 * [ (ZL + Z0*tanh(γL)) / (Z0 + ZL*tanh(γL)) ]
        """
        tanh_gamma_l = np.tanh(self.gamma * self.comprimento)
        numerador = self.ZL + self.Z0 * tanh_gamma_l
        denominador = self.Z0 + self.ZL * tanh_gamma_l
        return self.Z0 * (numerador / denominador)

    def calcular_swr(self):
        """
        Calcula a Razão de Onda Estacionária (SWR ou ROE).
        Fórmula: SWR = (1 + |ΓL|) / (1 - |ΓL|)
        """
        gamma_l = self.calcular_coef_reflexao_carga()
        mag_gamma_l = np.abs(gamma_l)
        
        # Evita divisão por zero se |ΓL| = 1 (curto, aberto, carga reativa pura)
        if np.isclose(mag_gamma_l, 1.0):
            return np.inf
            
        return (1 + mag_gamma_l) / (1 - mag_gamma_l)
    def localizar_primeiro_max_e_min(self):
        """
        Calcula a distância da carga até o primeiro máximo e mínimo de tensão.
        
        As fórmulas derivam da análise da fase do coeficiente de reflexão
        generalizado Γ(l) = |ΓL| * exp(j(θ - 2βl)).
        - Máximo de Tensão: ocorre quando a fase (θ - 2βl) é um múltiplo par de π (0, -2π, ...).
        - Mínimo de Tensão: ocorre quando a fase é um múltiplo ímpar de π (-π, -3π, ...).

        Retorna o menor valor de l >= 0 para cada caso.

        Returns:
            dict: Dicionário com 'l_max' e 'l_min' em metros.
        """
        beta = self.gamma.imag
        # Se beta for zero (ou muito pequeno), não há variação espacial (onda estacionária)
        if np.isclose(beta, 0):
            return {'l_max': np.inf, 'l_min': np.inf}

        gamma_l = self.calcular_coef_reflexao_carga()
        theta = np.angle(gamma_l)  # Ângulo de ΓL em radianos

        # --- Cálculo da posição do primeiro MÁXIMO de tensão ---
        # l_max ocorre quando θ - 2βl = 2kπ. Queremos o menor l >= 0.
        # l = (θ - 2kπ) / 2β. Para l ser positivo, k deve ser o maior inteiro <= θ/2π.
        k_max = np.floor(theta / (2 * np.pi))
        l_max = (theta - 2 * k_max * np.pi) / (2 * beta)

        # --- Cálculo da posição do primeiro MÍNIMO de tensão ---
        # l_min ocorre quando θ - 2βl = (2k+1)π. Queremos o menor l >= 0.
        # l = (θ - (2k+1)π) / 2β. Para l ser positivo, k deve ser o maior inteiro <= (θ-π)/2π.
        k_min = np.floor((theta - np.pi) / (2 * np.pi))
        l_min = (theta - (2 * k_min + 1) * np.pi) / (2 * beta)

        return {'l_max': l_max, 'l_min': l_min}
