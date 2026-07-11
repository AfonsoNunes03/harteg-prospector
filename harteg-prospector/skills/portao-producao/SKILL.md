---
name: portao-producao
description: Esta skill deve ser usada SEMPRE antes de /criar-site ou /redesenhar produzirem qualquer HTML — verifica se existe autorização humana para produção. Aciona sempre que um comando de produção de site for invocado, mesmo que o score/estratégia recomendem produção.
---

# Portão de produção

**O opportunity_score e a outreach_strategy recomendam — nunca autorizam.** Nenhum comando
cria ou redesenha um site completo sem passar primeiro por este portão. É o mecanismo que
impede gastar tokens/tempo a produzir sites para leads sem interesse confirmado.

## Verificação (sempre antes de gerar HTML de produção)

```bash
python3 references/portao_producao.py --db /caminho/prospector.db --slug clinica-x
```

Ou, se já tens o registo do lead em mãos (ex.: dentro do próprio comando, já leste a
linha da base de dados): `python3 references/portao_producao.py '{"nome": "...", "demo_approved": true, ...}'`.

Devolve `{"autorizado": bool, "motivo": str, "recomendacao": str|null}`.

## Condições que autorizam (pelo menos uma tem de ser verdadeira)

- `demo_approved = true`
- `concept_approved = true`
- `interest_status = INTERESSADO_EM_DEMO` ou `INTERESSADO_EM_CONCEITO`
- `outreach_strategy = DEMO_FIRST` **e** `human_approved = true`
- `human_override = true` (override humano explícito, registado com motivo)

## Quando bloqueado

Mostrar exatamente:

```
PRODUÇÃO BLOQUEADA
```

seguido do motivo devolvido pelo script, e recomendar (o script já sugere qual):

```
/preparar-chamada [cliente]
```
ou
```
/criar-conceito [cliente]
```

Nunca produzir um site completo com base apenas no `opportunity_score` ou na
`outreach_strategy` recomendada — mesmo que sejam DEMO_FIRST com score alto. A aprovação
é sempre um registo explícito na base de dados (via `/aprovar-conceito`, `/aprovar-demo`,
ou uma atualização direta com `human_override` justificado), nunca inferida da conversa.
