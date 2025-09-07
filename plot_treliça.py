import matplotlib.pyplot as plt
import numpy as np

class No:
    def __init__(self, nome, x, y):
        self.nome = nome
        self.x = x
        self.y = y
        self.reacao_x = 0.0
        self.reacao_y = 0.0

class Elemento:
    def __init__(self, no_inicio, no_fim, forca=None):
        self.no_inicio = no_inicio
        self.no_fim = no_fim
        self.forca = forca  # força interna associada

# ----------- Leitura do trelica.txt -------------
with open("trelica.txt", "r") as f:
    linhas = f.readlines()

linha_atual = 0
num_nos, num_barras = map(int, linhas[linha_atual].strip().split('; '))
linha_atual += 1

# Nós
nos = []
for _ in range(num_nos):
    nome, x, y = linhas[linha_atual].strip().split('; ')
    nos.append(No(nome, float(x), float(y)))
    linha_atual += 1

# Matriz de adjacência
matriz_adjacencia = []
for _ in range(num_nos):
    linha = list(map(int, linhas[linha_atual].strip().split('; ')))
    matriz_adjacencia.append(linha)
    linha_atual += 1

# Criar elementos
elementos = []
for i in range(num_nos):
    for j in range(i+1, num_nos):
        if matriz_adjacencia[i][j] == 1:
            elementos.append(Elemento(nos[i], nos[j]))

# ----------- Leitura do saida.txt (reações + forças internas) -------------
reações = []
forcas = []
with open("saida.txt", "r") as f:
    for linha in f:
        if ";" in linha:
            partes = linha.strip().split(";")
            if len(partes) == 2:  # reação rx; ry
                rx, ry = map(float, partes)
                reações.append((rx, ry))
            elif len(partes) == 3:  # força interna fx; fy; f
                fx, fy, f_total = map(float, partes)
                forcas.append(f_total)

# Atribuir as reações aos nós
for no, (rx, ry) in zip(nos, reações):
    no.reacao_x = rx
    no.reacao_y = ry

# Atribuir as forças aos elementos
for elem, f in zip(elementos, forcas):
    elem.forca = f

# ----------- Plotagem ----------------
plt.figure(figsize=(10, 8))

# Escala automática para setas de reação
max_reacao = max(
    np.sqrt(no.reacao_x**2 + no.reacao_y**2) for no in nos
) if nos else 1
escala = 0.4 / max_reacao if max_reacao > 0 else 0.1

# Desenhar barras
for elem in elementos:
    x = [elem.no_inicio.x, elem.no_fim.x]
    y = [elem.no_inicio.y, elem.no_fim.y]

    if elem.forca is not None:
        cor = "#1f77b4" if elem.forca > 0 else "#d62728"  # azul discreto / vermelho discreto
        label = f"{elem.forca:.1f}"
    else:
        cor = "black"
        label = "?"

    plt.plot(x, y, color=cor, linewidth=1.2, zorder=1)

    # Colocar valor da força no meio da barra
    xm, ym = (sum(x) / 2, sum(y) / 2)
    plt.text(xm, ym + 0.1, label, fontsize=7, ha="center", va="center")

# Desenhar nós + reações
for no in nos:
    plt.scatter(no.x, no.y, color="black", s=20, zorder=5)
    plt.text(no.x, no.y - 0.15, no.nome, fontsize=8, ha="center", color="black")

    # Reações
    if abs(no.reacao_x) > 1e-6 or abs(no.reacao_y) > 1e-6:
        dx = no.reacao_x * escala
        dy = no.reacao_y * escala
        plt.arrow(no.x, no.y, dx, dy,
                  head_width=0.12, head_length=0.18,
                  fc="black", ec="black", alpha=0.9, zorder=3, length_includes_head=True)
        plt.text(no.x + dx * 1.2,
                 no.y + dy * 1.2,
                 f"({no.reacao_x:.1f}, {no.reacao_y:.1f})",
                 fontsize=7, color="black")

plt.title("Treliça: Reações e Forças Internas", fontsize=11)
plt.axis("equal")
plt.axis("off")  # estilo desenho técnico: sem eixos
plt.show()
