# -*- coding: utf-8 -*-
"""
Calculadora de Notas IBMEC
==========================

Regras usadas (confirmadas com o usuário):

- Nota base de uma matéria:
      base = AP1*0,40 + AP2*0,40 + AC*0,20
  (cada prova vale de 0 a 10)

- Teste de Progresso (TP): opcional, pontuação de 0 a 1.
  Entra como BÔNUS somado à nota base.
      nota_final = min(10, base + TP)

- Aprovação: nota_final >= 7.

- AS (substitutiva): substitui a MENOR nota entre AP1 e AP2 e entra com peso 40%.

- CR do Semestre: média das notas finais das matérias do semestre.
- CR Geral: média dos CRs de todos os semestres já cursados.

- IBMEC STARS: para se candidatar, o CR do semestre precisa ser >= 9 E o aluno
  não pode ter reprovado em nenhuma matéria (nenhuma nota final abaixo de 7).
  Quem fez AS em qualquer matéria NÃO pode se candidatar.
"""

# --------------------------------------------------------------------------- #
# Constantes
# --------------------------------------------------------------------------- #
PESOS = {"AP1": 0.40, "AP2": 0.40, "AC": 0.20}
PESO_AS = 0.40
NOTA_MAX = 10.0
NOTA_MIN_APROVACAO = 7.0
TP_MIN, TP_MAX = 0.0, 1.0
CR_STAR_MIN = 9.0
PROVAS = ["AP1", "AP2", "AC"]


# --------------------------------------------------------------------------- #
# Utilitários de entrada/saída
# --------------------------------------------------------------------------- #
def fmt(v):
    """Formata número no padrão brasileiro (vírgula decimal, 2 casas)."""
    return f"{v:.2f}".replace(".", ",")


def ler_float(prompt, minimo, maximo, opcional=False):
    """Lê um número (aceita vírgula). Retorna None se opcional e em branco."""
    while True:
        s = input(prompt).strip().replace(",", ".")
        if s == "" and opcional:
            return None
        try:
            v = float(s)
        except ValueError:
            print("  ! Digite um número válido.")
            continue
        if not (minimo <= v <= maximo):
            print(f"  ! O valor deve estar entre {fmt(minimo)} e {fmt(maximo)}.")
            continue
        return v


def ler_sim_nao(prompt):
    while True:
        s = input(prompt).strip().lower()
        if s in ("s", "sim", "y", "yes"):
            return True
        if s in ("n", "nao", "não", "no"):
            return False
        print("  ! Responda com 's' (sim) ou 'n' (não).")


def escolher(opcoes, prompt):
    """Deixa o usuário escolher uma opção de uma lista."""
    while True:
        s = input(prompt).strip().upper()
        if s in opcoes:
            return s
        print(f"  ! Escolha uma das opções: {', '.join(opcoes)}")


# --------------------------------------------------------------------------- #
# Cálculos de nota
# --------------------------------------------------------------------------- #
def nota_base(notas):
    """notas: dict com AP1, AP2, AC (valores numéricos)."""
    return sum(notas[p] * PESOS[p] for p in PROVAS)


def nota_final(notas, tp=0.0):
    return min(NOTA_MAX, nota_base(notas) + (tp or 0.0))


def min_nota_alvo(prova_alvo, notas_conhecidas, tp_bonus):
    """
    Nota mínima na 'prova_alvo' para atingir 7 na nota final,
    dadas as outras provas já conhecidas.
    """
    soma_conhecida = sum(
        notas_conhecidas[p] * PESOS[p] for p in PROVAS if p != prova_alvo
    )
    return (NOTA_MIN_APROVACAO - tp_bonus - soma_conhecida) / PESOS[prova_alvo]


def min_as(notas, tp_bonus):
    """
    Nota mínima na AS para passar.
    A AS substitui a MENOR entre AP1 e AP2 e entra com peso 40%.
    A maior entre AP1/AP2 e a AC permanecem.
    """
    maior_ap = max(notas["AP1"], notas["AP2"])
    fixo = maior_ap * 0.40 + notas["AC"] * PESOS["AC"]
    return (NOTA_MIN_APROVACAO - tp_bonus - fixo) / PESO_AS


def relatar_as(valor_as):
    if valor_as <= 0:
        print("  → Com a AS você passa até tirando 0 "
              "(ela substitui a menor entre AP1 e AP2).")
    elif valor_as <= NOTA_MAX:
        print(f"  → Faça a AS: precisa de no mínimo {fmt(valor_as)} nela "
              "(substitui a menor entre AP1 e AP2).")
    else:
        print("  → Infelizmente, nem com 10 na AS dá para passar. 😕")


# --------------------------------------------------------------------------- #
# Coleta de notas de uma matéria
# --------------------------------------------------------------------------- #
def coletar_notas(prefixo="", perguntar_tp=True):
    """
    Pergunta quais provas já foram feitas e suas notas.
    Retorna (notas, tp) onde notas é dict {prova: valor ou None} e tp é o
    Teste de Progresso (0-1) ou None. Se perguntar_tp=False, o TP nem é
    perguntado (o aluno só pode fazer TP em UMA matéria).
    """
    notas = {}
    for prova in PROVAS:
        if ler_sim_nao(f"{prefixo}Já fez a {prova}? (s/n): "):
            notas[prova] = ler_float(f"{prefixo}  Nota da {prova} (0-10): ", 0, 10)
        else:
            notas[prova] = None

    tp = None
    if perguntar_tp:
        if ler_sim_nao(f"{prefixo}Já fez o Teste de Progresso? (s/n): "):
            tp = ler_float(f"{prefixo}  Pontuação do TP (0-1): ", TP_MIN, TP_MAX)

    return notas, tp


# --------------------------------------------------------------------------- #
# Funcionalidade 1: nota mínima para passar
# --------------------------------------------------------------------------- #
def funcionalidade_passar():
    print("\n========== NOTA MÍNIMA PARA PASSAR ==========")
    notas, tp = coletar_notas()
    tp_bonus = tp or 0.0

    faltando = [p for p in PROVAS if notas[p] is None]

    # Se faltam várias provas, pede para escolher uma e planejar as outras.
    if len(faltando) > 1:
        print(f"\nVocê ainda não fez: {', '.join(faltando)}.")
        print("Vou calcular a nota mínima para UMA delas.")
        alvo = escolher(faltando, f"Qual prova quer descobrir? ({'/'.join(faltando)}): ")
        for p in faltando:
            if p != alvo:
                notas[p] = ler_float(f"  Nota PLANEJADA para {p} (0-10): ", 0, 10)
        faltando = [alvo]

    print("\n--- Resultado ---")

    # Caso 1: todas as provas já feitas → só mostra a nota final.
    if not faltando:
        nf = nota_final(notas, tp_bonus)
        print(f"Sua nota final é {fmt(nf)}.")
        if nf >= NOTA_MIN_APROVACAO:
            print("✅ Aprovado!")
        else:
            print("❌ Reprovado na média. Suas opções com a AS:")
            relatar_as(min_as(notas, tp_bonus))
        return

    # Caso 2: exatamente uma prova faltando → calcula a mínima nela.
    alvo = faltando[0]
    minimo = min_nota_alvo(alvo, notas, tp_bonus)

    if minimo <= 0:
        print(f"🎉 Você já está aprovado independente da {alvo} "
              f"(passa até tirando 0).")
    elif minimo <= NOTA_MAX:
        print(f"Para passar, você precisa de no mínimo {fmt(minimo)} na {alvo}.")
        if tp is None:
            print("  (Obs.: o Teste de Progresso ainda pode somar até +1,0 de bônus.)")
    else:
        print(f"⚠️  Mesmo tirando 10 na {alvo}, não dá para passar só com ela.")
        notas[alvo] = NOTA_MAX  # melhor cenário possível antes da AS
        relatar_as(min_as(notas, tp_bonus))


# --------------------------------------------------------------------------- #
# Funcionalidade 2: IBMEC STARS (CR geral)
# --------------------------------------------------------------------------- #
def notas_necessarias_para_final(materia, final_alvo):
    """
    Para uma matéria pendente, retorna a nota mínima em cada prova que falta
    para alcançar 'final_alvo'. Se faltar mais de uma prova, retorna None
    (não é possível um valor único).
    """
    tp_bonus = materia["tp"] or 0.0
    soma_conhecida = sum(
        materia["notas"][p] * PESOS[p]
        for p in PROVAS if materia["notas"][p] is not None
    )
    faltando = materia["faltando"]
    if len(faltando) != 1:
        return None
    alvo = faltando[0]
    x = (final_alvo - tp_bonus - soma_conhecida) / PESOS[alvo]
    return (alvo, x)


def texto_tabela_stars(materias):
    """
    Calcula a tabela do CR do semestre (alvo: CR = 9) e devolve como texto.
    Recalcula tudo do zero, então pode ser chamada de novo após edições.
    """
    linhas = []

    # Separa matérias completas das pendentes (recalcula sempre).
    completas, pendentes = [], []
    for m in materias:
        m["faltando"] = [p for p in PROVAS if m["notas"][p] is None]
        if not m["faltando"]:
            m["final"] = nota_final(m["notas"], m["tp"] or 0.0)
            completas.append(m)
        else:
            m["final"] = None
            pendentes.append(m)

    reprovadas = [m for m in completas if m["final"] < NOTA_MIN_APROVACAO]

    n_tot = len(materias)
    soma_completas = sum(m["final"] for m in completas)
    k = len(pendentes)
    # Nota final mínima que cada matéria pendente precisa (distribuição igual).
    share = (CR_STAR_MIN * n_tot - soma_completas) / k if k else None

    linhas.append("--- Tabela para CR do semestre = 9 ---")
    if k > 1:
        linhas.append("(distribuição igual entre as matérias pendentes)")

    cab = f"{'Matéria':<20} {'Status':<10} {'Final nec.':>10}  O que falta tirar"
    linhas.append(cab)
    linhas.append("-" * len(cab))

    impossivel = False
    finais_projetados = []
    for m in materias:
        nome = m["nome"][:20]
        if not m["faltando"]:
            finais_projetados.append(m["final"])
            linhas.append(f"{nome:<20} {'completa':<10} {fmt(m['final']):>10}  concluída")
            continue

        # final mínimo: precisa de 'share' para o CR, mas nunca < 7 (não reprovar)
        if share > NOTA_MAX:
            impossivel = True
            finais_projetados.append(NOTA_MAX)
            linhas.append(f"{nome:<20} {'pendente':<10} {fmt(share):>10}  IMPOSSÍVEL (>10)")
            continue

        final_alvo = max(NOTA_MIN_APROVACAO, share)
        finais_projetados.append(final_alvo)
        res = notas_necessarias_para_final(m, final_alvo)
        if res is None:
            falta_txt = (f"final {fmt(final_alvo)} "
                         f"(distribua entre {', '.join(m['faltando'])})")
        else:
            prova, valor = res
            if valor <= 0:
                falta_txt = f"{prova}: já garantido (>=0)"
            elif valor <= NOTA_MAX:
                falta_txt = f"{prova}: {fmt(valor)}"
            else:
                impossivel = True
                falta_txt = f"{prova}: {fmt(valor)} (IMPOSSÍVEL, >10)"
        linhas.append(f"{nome:<20} {'pendente':<10} {fmt(final_alvo):>10}  {falta_txt}")

    cr_projetado = sum(finais_projetados) / n_tot
    linhas.append("-" * len(cab))
    linhas.append(f"CR projetado (tirando os mínimos acima): {fmt(cr_projetado)}")

    if reprovadas:
        nomes = ", ".join(f"{m['nome']} ({fmt(m['final'])})" for m in reprovadas)
        linhas.append(f"⛔ Você NÃO pode ser STAR: reprovou em {nomes} (abaixo de 7).")
    elif impossivel or cr_projetado < CR_STAR_MIN - 1e-9:
        linhas.append("⛔ Não é possível atingir CR 9 com essas notas — candidatura inviável.")
    else:
        linhas.append("⭐ Atingindo os mínimos da tabela, você pode se candidatar ao IBMEC STARS!")

    return "\n".join(linhas)


def resumo_notas(m):
    """String curta com as notas atuais de uma matéria (para edição/arquivo)."""
    partes = [f"{p}={fmt(m['notas'][p]) if m['notas'][p] is not None else '?'}"
              for p in PROVAS]
    partes.append(f"TP={fmt(m['tp']) if m['tp'] is not None else '-'}")
    return "  ".join(partes)


def editar_uma_nota(materias):
    """Edita uma nota de uma matéria. Retorna True se algo mudou."""
    print("\n--- Editar notas ---")
    for i, m in enumerate(materias, 1):
        print(f"  {i} - {m['nome']}: {resumo_notas(m)}")
    s = input("Número da matéria (0 = cancelar): ").strip()
    if not (s.isdigit() and 1 <= int(s) <= len(materias)):
        if s != "0":
            print("  ! Matéria inválida.")
        return False
    m = materias[int(s) - 1]

    campo = escolher(PROVAS + ["TP"], f"Qual nota editar? ({'/'.join(PROVAS)}/TP): ")

    if campo == "TP":
        # Regra: só uma matéria pode ter Teste de Progresso.
        outra = next((o for o in materias if o is not m and o["tp"] is not None), None)
        print("Nova nota do TP (0-1) — em branco marca como NÃO feito.")
        novo = ler_float("  Novo valor: ", TP_MIN, TP_MAX, opcional=True)
        if novo is not None and outra is not None:
            print(f"  ! O TP já está em '{outra['nome']}'. Edite-o lá primeiro "
                  "e deixe em branco para liberá-lo.")
            return False
        m["tp"] = novo
    else:
        print(f"Nova nota de {campo} (0-10) — em branco marca como NÃO feita.")
        m["notas"][campo] = ler_float("  Novo valor: ", 0, 10, opcional=True)

    return True


def salvar_tabela(materias, render):
    """Salva as notas e o resultado (gerado por 'render') em um arquivo .txt."""
    nome_arq = input("Nome do arquivo (Enter = notas_ibmec.txt): ").strip() \
        or "notas_ibmec.txt"
    try:
        with open(nome_arq, "w", encoding="utf-8") as f:
            f.write("Calculadora de Notas IBMEC — notas e resultado\n")
            f.write("=" * 46 + "\n\n")
            for m in materias:
                f.write(f"{m['nome']}: {resumo_notas(m)}\n")
            f.write("\n" + render(materias) + "\n")
        print(f"  ✓ Salvo em '{nome_arq}'.")
    except OSError as e:
        print(f"  ! Não foi possível salvar: {e}")


def menu_edicao(materias, render):
    """
    Mantém as notas em memória para editar/recalcular ou salvar.
    'render' é a função que gera o texto do resultado (STARS ou CR do semestre).
    """
    while True:
        print("\nO que deseja fazer?")
        print("  E - Editar uma nota e recalcular")
        print("  S - Salvar em um arquivo .txt")
        print("  V - Voltar ao menu principal")
        op = input("Opção: ").strip().lower()
        if op in ("v", ""):
            return
        elif op == "e":
            if editar_uma_nota(materias):
                print("\n" + render(materias))
        elif op == "s":
            salvar_tabela(materias, render)
        else:
            print("  ! Opção inválida.")


def coletar_materias():
    """
    Coleta as matérias do semestre (nome + notas + TP).
    O Teste de Progresso só pode ser feito em UMA matéria.
    """
    n = int(ler_float("\nQuantas matérias você tem no semestre? ", 1, 50))
    materias = []
    tp_ja_usado = False
    for i in range(n):
        print(f"\n>>> Matéria {i + 1}:")
        nome = input("  Nome da matéria: ").strip() or f"Matéria {i + 1}"
        if tp_ja_usado:
            print("  (Teste de Progresso já usado em outra matéria — não será perguntado.)")
        notas, tp = coletar_notas(prefixo="  ", perguntar_tp=not tp_ja_usado)
        if tp is not None:
            tp_ja_usado = True
        materias.append({"nome": nome, "notas": notas, "tp": tp})
    return materias


def texto_cr_semestre(materias):
    """Calcula o CR do semestre (média das notas finais) e devolve como texto."""
    linhas = []
    completas, pendentes = [], []
    for m in materias:
        m["faltando"] = [p for p in PROVAS if m["notas"][p] is None]
        if not m["faltando"]:
            m["final"] = nota_final(m["notas"], m["tp"] or 0.0)
            completas.append(m)
        else:
            m["final"] = None
            pendentes.append(m)

    cab = f"{'Matéria':<22} {'Nota final':>12}"
    linhas.append("--- CR do Semestre ---")
    linhas.append(cab)
    linhas.append("-" * len(cab))
    for m in materias:
        valor = fmt(m["final"]) if m["final"] is not None else "pendente"
        linhas.append(f"{m['nome'][:22]:<22} {valor:>12}")
    linhas.append("-" * len(cab))

    if not completas:
        linhas.append("Nenhuma matéria concluída — ainda não dá para calcular o CR.")
        return "\n".join(linhas)

    cr = sum(m["final"] for m in completas) / len(completas)
    if pendentes:
        nomes_pend = ", ".join(m["nome"] for m in pendentes)
        qtd = len(completas)
        rotulo = "1 concluída" if qtd == 1 else f"{qtd} concluídas"
        linhas.append(f"CR parcial (só {rotulo}): {fmt(cr)}")
        linhas.append(f"(ainda faltam, não contam: {nomes_pend})")
    else:
        linhas.append(f"CR do Semestre: {fmt(cr)}")

    reprovadas = [m for m in completas if m["final"] < NOTA_MIN_APROVACAO]
    if reprovadas:
        nomes = ", ".join(f"{m['nome']} ({fmt(m['final'])})" for m in reprovadas)
        linhas.append(f"⚠️  Reprovado em: {nomes} (abaixo de 7).")
    return "\n".join(linhas)


def funcionalidade_cr_semestre():
    print("\n========== CR DO SEMESTRE ==========")
    print("Média das notas finais das matérias do semestre.")
    materias = coletar_materias()
    print("\n" + texto_cr_semestre(materias))
    menu_edicao(materias, texto_cr_semestre)


def funcionalidade_cr_geral():
    print("\n========== CR GERAL (MÉDIA DOS SEMESTRES) ==========")
    print("Média dos CRs de todos os semestres já cursados.")
    n = int(ler_float("\nQuantos semestres você já estudou? ", 1, 30))
    crs = []
    for i in range(n):
        crs.append(ler_float(f"  CR do {i + 1}º semestre (0-10): ", 0, 10))
    cr_geral = sum(crs) / n
    print(f"\nCR Geral (média de {n} semestre(s)): {fmt(cr_geral)}")


def funcionalidade_stars():
    print("\n========== IBMEC STARS ==========")
    print("Para ser IBMEC STAR: CR do semestre >= 9 e nenhuma matéria abaixo de 7.")

    # Regra: quem fez AS não pode se candidatar (perguntado uma única vez).
    if ler_sim_nao("\nVocê fez AS em alguma matéria? (s/n): "):
        print("⛔ Quem fez AS NÃO pode se candidatar ao IBMEC STARS.")
        return

    materias = coletar_materias()
    # Mostra a tabela e mantém os dados para edição/recálculo/salvamento.
    print("\n" + texto_tabela_stars(materias))
    menu_edicao(materias, texto_tabela_stars)


# --------------------------------------------------------------------------- #
# Menu principal
# --------------------------------------------------------------------------- #
def main():
    print("=" * 46)
    print("       CALCULADORA DE NOTAS IBMEC")
    print("=" * 46)
    while True:
        print("\nEscolha uma opção:")
        print("  1 - Nota mínima para passar de semestre")
        print("  2 - CR do Semestre")
        print("  3 - IBMEC STARS")
        print("  4 - CR Geral (média dos semestres)")
        print("  0 - Sair")
        op = input("Opção: ").strip()
        if op == "1":
            funcionalidade_passar()
        elif op == "2":
            funcionalidade_cr_semestre()
        elif op == "3":
            funcionalidade_stars()
        elif op == "4":
            funcionalidade_cr_geral()
        elif op == "0":
            print("Até mais! 👋")
            break
        else:
            print("  ! Opção inválida.")


if __name__ == "__main__":
    main()
