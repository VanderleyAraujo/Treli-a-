class Variavel:
    """
    Representa uma variável em uma equação.
    nome (str): O nome da variável.
    valor (float): O valor da variável (opcional).
    """
    variaveis = []

    def __init__(self, nome: str, valor: float = None):
        self.nome = nome
        self.valor = valor
        Variavel.variaveis.append(self)

    def __repr__(self):
        return self.nome

    def eh_conhecida(self):
        return self.valor is not None

    @staticmethod
    def get_variavel_por_nome(nome: str):
        for variavel in Variavel.variaveis:
            if variavel.nome == nome:
                return variavel
        return None


class MembroEquacao:
    """
    Representa um membro de uma equação.
    coeficiente (float): O coeficiente do membro (padrão é 1.0).
    variavel (Variavel): A variável do membro (padrão é None).
    """

    def __init__(self, coeficiente: float = 1.0, variavel: Variavel = None):
        self.coeficiente = coeficiente
        self.variavel = variavel

    def __repr__(self):
        return f"({self.coeficiente} . {self.variavel})" if self.variavel else str(self.coeficiente)

    def valor_numerico(self):
        if self.variavel and self.variavel.eh_conhecida():
            return self.coeficiente * self.variavel.valor
        elif not self.variavel:
            return self.coeficiente
        return None


class Equacao:
    """
    Representa uma equação, com membros que somados resultam em 0.
    membros (list[MembroEquacao]): Os membros da equação.
    """

    def __init__(self, membros: list[MembroEquacao] = []):
        self.membros = membros

    def __repr__(self):
        return " + ".join(repr(m) for m in self.membros) + " = 0"

    def adicionar_membro(self, membro: MembroEquacao):
        self.membros.append(membro)

    def qtd_variaveis_desconhecidas(self):
        return sum(1 for m in self.membros if m.variavel and not m.variavel.eh_conhecida())


class No:
    """
    Representa um nó da treliça.
    nome (str): O nome do nó.
    x (float): A coordenada x do nó.
    y (float): A coordenada y do nó.
    carga_x (float): A carga aplicada na direção x.
    carga_y (float): A carga aplicada na direção y.
    tipo (str): O tipo de vínculo do nó (
        'N' (Não Vinculado),
        'P' (Pino, reação tem componente x e y, permite rotação),
        'X' (Rolete: reação é vertical, permite deslocamentos na direção horizontal),
        'Y' (Apoio lateral: reação é horizontal, permite deslocamentos na direção vertical)
    )
    """
    def __init__(self, nome: str, x: float, y: float):
        self.nome = nome
        self.x = x
        self.y = y

    def set_carga(self, carga_x: float, carga_y: float):
        self.carga_x = carga_x
        self.carga_y = carga_y

    def set_tipo(self, tipo: str):
        self.tipo = tipo


class Elemento:
    """
    Representa um elemento da treliça, que conecta dois nós.
    no_inicio (No): O nó de início do elemento.
    no_fim (No): O nó de fim do elemento.
    """
    def __init__(self, no_inicio: No, no_fim: No):
        self.no_inicio = no_inicio
        self.no_fim = no_fim
        self.dx = no_fim.x - no_inicio.x
        self.dy = no_fim.y - no_inicio.y
        self.comprimento = (self.dx**2 + self.dy**2)**0.5
        self.seno = (self.dy / self.comprimento) * (-1 if self.dy < 0 else 1)
        self.cosseno = self.dx / self.comprimento * (-1 if self.dx < 0 else 1)
        self.forca_interna = None


# Leitura e atribuição dos nós
with open('trelica.txt', 'r') as arquivo:
    linhas = arquivo.readlines()

linha_atual = 0
num_nos, num_barras = map(int, linhas[linha_atual].strip().split('; '))
linha_atual += 1

nos: list[No] = []
for _ in range(num_nos):
    nome, x, y = linhas[linha_atual].strip().split('; ')
    print(f"Nó {nome} em ({x}, {y})")
    nos.append(No(nome, float(x), float(y)))
    linha_atual += 1

# Leitura da matriz de adjacência e atribuição dos elementos
matriz_adjacencia = []
for _ in range(num_nos):
    linha = list(map(int, linhas[linha_atual].strip().split('; ')))
    matriz_adjacencia.append(linha)
    linha_atual += 1

elementos: list[Elemento] = []
for i in range(num_nos):
    for j in range(i+1, num_nos):
        if matriz_adjacencia[i][j] == 1:
            print(f"Elemento entre {nos[i].nome} e {nos[j].nome}")
            elementos.append(Elemento(nos[i], nos[j]))

# Leitura e atribuição das cargas
for no in nos:
    carga_x, carga_y = map(float, linhas[linha_atual].strip().split('; '))
    print(f"Carga no nó {no.nome}: ({carga_x}, {carga_y})")
    no.set_carga(carga_x, carga_y)
    linha_atual += 1

# Leitura e atribuição dos tipos de vínculo
for no in nos:
    tipo = linhas[linha_atual].strip()
    print(f"Tipo do nó {no.nome}: {tipo}")
    no.set_tipo(tipo)
    linha_atual += 1


# Montar as equações
equacoes: list[Equacao] = []
reacoes: list[Variavel] = []

for no in nos:
    # Equação em X
    equacao_no_x = Equacao([])
    for elemento in elementos:
        if elemento.no_inicio == no or elemento.no_fim == no:
            forca_interna = Variavel.get_variavel_por_nome(f'F_{elemento.no_inicio.nome}_{elemento.no_fim.nome}')
            if not forca_interna:
                forca_interna = Variavel(f'F_{elemento.no_inicio.nome}_{elemento.no_fim.nome}')
                elemento.forca_interna = forca_interna
            if elemento.cosseno == 0:
                continue
            equacao_no_x.adicionar_membro(
                MembroEquacao(
                    (
                        (-1 if elemento.no_fim.x < elemento.no_inicio.x else 1)
                        * (-1 if elemento.no_fim == no else 1)
                        * elemento.cosseno
                    ),
                    forca_interna
                )
            )
    if no.carga_x != 0:
        carga_x = Variavel(f'Q_{no.nome}_x', no.carga_x)
        equacao_no_x.adicionar_membro(MembroEquacao(-1.0, carga_x))
    if no.tipo == 'P' or no.tipo == 'Y':
        reacao_x = Variavel(f'R_{no.nome}_x')
        reacoes.append(reacao_x)
        equacao_no_x.adicionar_membro(MembroEquacao(1.0, reacao_x))
    else:
        reacoes.append(Variavel(f'R_{no.nome}_x', 0.0))
    equacoes.append(equacao_no_x)

    # Equação em Y
    equacao_no_y = Equacao([])
    for elemento in elementos:
        if elemento.no_inicio == no or elemento.no_fim == no:
            forca_interna = Variavel.get_variavel_por_nome(f'F_{elemento.no_inicio.nome}_{elemento.no_fim.nome}')
            if not forca_interna:
                forca_interna = Variavel(f'F_{elemento.no_inicio.nome}_{elemento.no_fim.nome}')
                elemento.forca_interna = forca_interna
            if elemento.seno == 0:
                continue
            equacao_no_y.adicionar_membro(
                MembroEquacao(
                    (
                        (-1 if elemento.no_fim.y < elemento.no_inicio.y else 1)
                        * (-1 if elemento.no_fim == no else 1)
                        * elemento.seno
                    ),
                    forca_interna
                )
            )
    if no.carga_y != 0:
        carga_y = Variavel(f'Q_{no.nome}_y', no.carga_y)
        equacao_no_y.adicionar_membro(MembroEquacao(-1.0, carga_y))
    if no.tipo == 'P' or no.tipo == 'X':
        reacao_y = Variavel(f'R_{no.nome}_y')
        reacoes.append(reacao_y)
        equacao_no_y.adicionar_membro(MembroEquacao(1.0, reacao_y))
    else:
        reacoes.append(Variavel(f'R_{no.nome}_y', 0.0))
    equacoes.append(equacao_no_y)

print("\nEquações Montadas:")
for eq in equacoes:
    print(eq)


# Resolver sistema com Cramer
def calcular_determinante(matriz):
    if len(matriz) != len(matriz[0]):
        raise ValueError("A matriz deve ser quadrada")
    if len(matriz) == 1:
        return matriz[0][0]
    else:
        det = 0
        for c in range(len(matriz)):
            submatriz = [row[:c] + row[c+1:] for row in matriz[1:]]
            det += ((-1) ** c) * matriz[0][c] * calcular_determinante(submatriz)
        return det

num_equacoes = len(equacoes)
variaveis_desconhecidas = [
    v for v in Variavel.variaveis if not v.eh_conhecida()
]
num_variaveis = len(variaveis_desconhecidas)

A = [[0 for _ in range(num_variaveis)] for _ in range(num_equacoes)]
b = [0 for _ in range(num_equacoes)]

for i, eq in enumerate(equacoes):
    for membro in eq.membros:
        if membro.variavel and not membro.variavel.eh_conhecida():
            j = next(
                idx for idx, v in enumerate(variaveis_desconhecidas)
                if v == membro.variavel
            )
            A[i][j] = membro.coeficiente
        elif not membro.variavel:
            b[i] -= membro.coeficiente
        elif membro.variavel.eh_conhecida():
            b[i] -= membro.valor_numerico()

try:
    solucao = []
    det_A = calcular_determinante(A)
    if det_A == 0:
        raise ValueError("Determinante é zero")
    for k in range(num_variaveis):
        Ak = [row[:] for row in A]
        for i in range(num_equacoes):
            Ak[i][k] = b[i]
        det_Ak = calcular_determinante(Ak)
        solucao.append(det_Ak / det_A)
except ValueError:
    raise Exception("O sistema não possui solução única")

for i, var in enumerate(variaveis_desconhecidas):
    if not var.eh_conhecida():
        var.valor = solucao[i]
        print(f"Valor encontrado para {var.nome}: {var.valor}")


# Exibição dos resultados em arquivo
with open("saida.txt", "w", encoding="utf-8") as f:
    f.write("Resultados:\n\n")

    for reacao_x, reacao_y in zip(reacoes[::2], reacoes[1::2]):
        if reacao_x.valor or reacao_y.valor:
            f.write(f'{reacao_x.valor:.1f}; {reacao_y.valor:.1f}\n')

    for elemento in elementos:
        if elemento.forca_interna:
            forca_x = elemento.forca_interna.valor * elemento.cosseno
            forca_y = elemento.forca_interna.valor * elemento.seno
            f.write(f'{forca_x:.1f}; {forca_y:.1f}; {elemento.forca_interna.valor:.1f}\n')

print("\nResultados salvos em 'saida.txt'")
