---
name: deduplicacao-leads
description: Esta skill deve ser usada para verificar se um candidato a lead já existe em prospector.db antes de o gravar — nunca criar leads nem empresas duplicadas. Aciona sempre que /prospectar encontrar um novo estabelecimento, antes do upsert em prospector.db (a skill dashboard-leads também corre esta verificação automaticamente como rede de segurança em POST /api/leads).
---

# Deduplicação de leads

Nunca repetir a mesma empresa ou lead. Antes de gravar qualquer negócio novo,
verificar sempre por `references/dedup.py` (determinístico, sem dependências) —
nunca "a olho" nem só pela memória do que já foi visto nesta sessão.

## Verificar um candidato (sempre via script, nunca "a olho")

```bash
python3 "[caminho da skill deduplicacao-leads]/references/dedup.py" '{
  "nome": "Clínica Exemplo", "morada": "Rua das Flores 12", "concelho": "Tomar",
  "google_place_id": "ChIJ...", "dominio": "https://clinicaexemplo.pt",
  "telefone": "912345678", "whatsapp": "351912345678", "email": "geral@clinicaexemplo.pt"
}' --db prospector.db
```

Todos os campos são opcionais — usa o que tiveres confirmado; nunca inventes um
valor só para ter mais sinal de comparação.

## As 8 regras (por ordem de força do sinal)

| # | Regra | Resultado se bater |
|---|---|---|
| 1 | Mesmo `google_place_id` | `DUPLICADO_EXATO` |
| 2 | Mesmo domínio normalizado | `DUPLICADO_EXATO` |
| 3 | Mesmo telefone normalizado | `DUPLICADO_EXATO` |
| 4 | Mesmo WhatsApp normalizado | `DUPLICADO_EXATO` |
| 5 | Mesmo e-mail normalizado | `DUPLICADO_EXATO` |
| 6 | Mesmo nome + morada normalizados | `DUPLICADO_EXATO` |
| 7 | Mesmo nome + concelho normalizados (sem morada a bater) | `DUPLICADO_PROVAVEL` |
| 8 | Similaridade de nome ≥ 0.92 no mesmo concelho/cidade | `DUPLICADO_PROVAVEL` |
| 8 | Similaridade de nome entre 0.85 e 0.92 no mesmo concelho/cidade | `NECESSITA_REVISAO` |
| — | Nenhuma regra bateu | `NOVO` |

As regras 1-6 são identificadores fortes — seguras para atualizar o lead
existente sem intervenção humana. As regras 7-8 são sinais fracos (nome e
localidade sozinhos não provam que é o mesmo negócio) e **nunca** são fundidas
automaticamente — vão sempre para a fila de revisão (`leads_revisao_duplicados`
em `prospector.db`).

**`PERFIL_SECUNDARIO` e `FILIAL_REAL` nunca são calculados por este script** —
são resoluções que só um humano atribui ao rever a fila, porque distinguir
"duplicado" de "filial legítima com morada/contacto/operação próprios" exige
julgamento que os sinais disponíveis não permitem automatizar com segurança.

## O que fazer com o resultado

- **`NOVO`** → grava o lead normalmente (upsert em `prospector.db`, skill `dashboard-leads`).
- **`DUPLICADO_EXATO`** → **não crias um lead novo**. Atualiza apenas os campos
  em falta do lead existente (`match_slug`), regista `last_seen_at` e acrescenta
  a fonte de deteção à lista `fontes_deteccao`, preservando o histórico do lead
  original. Informa o utilizador: "já existia — dados atualizados, não duplicado".
- **`DUPLICADO_PROVAVEL` / `NECESSITA_REVISAO`** → **não inseres nada automaticamente**.
  Fica para revisão humana. Informa o utilizador que este candidato foi posto
  em espera (a Fase 1 ainda não tem UI de revisão no dashboard — a fila fica
  só na base de dados, `leads_revisao_duplicados`).

## Nota sobre dados antigos

Leads criados antes desta skill não têm as colunas `*_normalizado` preenchidas.
`dedup.py` compensa isto comparando também contra os campos em bruto
(`siteAntigo`, `current_website_url`, `telefone`, `whatsapp`, `email`, `nome`,
`morada`) normalizados na hora — por isso continua a apanhar duplicados mesmo
contra leads antigos, sem precisar de um backfill prévio.

A regra 6 (nome+morada) só é útil se a morada tiver sido recolhida — ver a
secção "Recolha por lead" da skill `prospeccao-maps`.
