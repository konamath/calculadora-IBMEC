# Calculadora de Notas IBMEC

Programa de linha de comando, em Python, para o aluno do IBMEC calcular notas,
CR e elegibilidade ao IBMEC STARS. Não depende de bibliotecas externas — só do
Python 3.

## Como rodar

```bash
python3 calculadora_ibmec.py
```

Um menu é exibido:

```text
1 - Nota mínima para passar de semestre
2 - CR do Semestre
3 - IBMEC STARS
4 - CR Geral (média dos semestres)
0 - Sair
```

## Regras de cálculo

- **Nota base** de uma matéria: `base = AP1 * 0,40 + AP2 * 0,40 + AC * 0,20`
  (cada prova vale de 0 a 10).
- **Teste de Progresso (TP):** opcional, pontuação de 0 a 1. Entra como **bônus
  somado** à nota base, e a nota final é limitada a 10:
  `nota_final = min(10, base + TP)`. O TP só pode ser feito em **uma** matéria
  por semestre.
- **Aprovação:** `nota_final >= 7`.
- **AS (substitutiva):** substitui a **menor** nota entre AP1 e AP2 e entra com
  peso 40%.
- **CR do Semestre:** média das notas finais das matérias do semestre.
- **CR Geral:** média dos CRs de todos os semestres já cursados.

## 1 — Nota mínima para passar

Você informa quais provas já fez e suas notas, e o programa calcula a nota
**mínima** necessária na prova que falta para chegar a 7. Se nem tirando 10
nessa prova for possível passar, ele mostra a nota mínima na **AS**.

## 2 — CR do Semestre

Calcula a média das notas finais das matérias do semestre. Se alguma matéria
ainda estiver pendente, mostra o **CR parcial** (só as concluídas) e lista o que
falta. Permite **editar** qualquer nota e **recalcular** na hora, além de
**salvar** o resultado em um arquivo `.txt`.

## 3 — IBMEC STARS

Para se candidatar ao IBMEC STARS é preciso ter **CR do semestre ≥ 9** e **não
reprovar em nenhuma matéria** (nenhuma nota final abaixo de 7). Quem fez **AS**
em qualquer matéria **não** pode se candidatar.

O programa monta uma **tabela** com a nota final mínima e a nota que falta tirar
em cada prova pendente para o CR chegar a 9. Depois, você pode **editar** notas
e **recalcular** (ex.: lançar a nota real que tirou na AP2 e ver os mínimos das
outras matérias se ajustarem) ou **salvar** em um arquivo `.txt`.

> Observação: quando há **mais de uma** matéria pendente ao mesmo tempo, o alvo
> de CR = 9 é distribuído **igualmente** entre elas (existem infinitas
> combinações possíveis).

## 4 — CR Geral

Pergunta quantos semestres você já cursou, lê o CR de cada período e calcula a
**média** (o CR Geral).

## Detalhes de uso

- Notas podem ser digitadas com **vírgula** (ex.: `7,5`).
- Nos modos com edição, deixar um campo **em branco** marca a prova como "não
  feita".
