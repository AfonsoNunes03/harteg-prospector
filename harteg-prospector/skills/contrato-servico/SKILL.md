---
name: contrato-servico
description: Esta skill deve ser usada ao gerar contratos de prestação de serviço para clientes fechados — criação/redesign de site, publicação e manutenção. Aciona quando o utilizador disser "contrato", "gerar contrato", "formalizar", "cliente fechou negócio", "enviar contrato" ou correr /contrato.
---

# Contrato de prestação de serviço

Gerar a minuta do contrato do serviço fechado (redesign + publicação de página, com manutenção opcional), pronta para virar PDF e ir por e-mail.

## Fonte dos dados (por esta ordem)

1. **Base de dados (`prospector.db`)**: nome do cliente, cidade, valor fechado, URL publicado.
2. **Config (`prospector-config.json`)**: dados do PRESTADOR — nome, NIF, morada, cidade/distrito (campo `contratante`; se não existir, recolhe do utilizador uma vez e guarda).
3. **Utilizador** (pergunta ao cliente): NIF e morada do CONTRATANTE, forma de pagamento, prazo, manutenção mensal (sim/não + valor).

## Geração

- Template: `references/contrato-template.html` — ficheiro único com CSS A4 de impressão. Substituir todos os `{{PLACEHOLDERS}}`; confirmar que nenhum ficou por substituir (procura por `{{`).
- Guardar em `sites/[slug]/contrato-[slug].html`. PDF: abrir no browser → Ctrl+P → Guardar como PDF (informa isto ao utilizador).
- Cláusulas parametrizáveis: manutenção mensal (incluir só se contratada) e pagamento faseado (o texto muda conforme a forma de pagamento).

## DOCX protegido (o ficheiro que vai para o cliente)

Script pronto: `references/gerar-docx.py` (requer `python-docx`). Recebe `dados.json` (mesmas chaves do template HTML + `MANUTENCAO: true/false` e `VALOR_MANUTENCAO`) e gera o .docx com proteção `readOnly` + regiões editáveis (`permStart/permEnd`, grupo everyone) nos pontos do cliente: NIF e morada quando vierem como "(preencher)", data e assinatura — destacados a amarelo. Limitação honesta (avisa o utilizador uma vez): a proteção do Word é dissuasora, guia o preenchimento mas não impede quem a queira desativar; para validade forte, sugere assinatura eletrónica (Chave Móvel Digital / Autenticação.gov, ou plataformas como a Assinatura.pt).

## E-mail de envio (rascunho no Gmail)

Assunto: `Contrato de prestação de serviço — nova página [Nome do negócio]`. Corpo (adaptar à voz do utilizador): agradecer a confiança, resumir em 2 linhas o combinado (âmbito + valor + prazo), pedir que leia a minuta anexa e responda com um "de acordo" (ou assine digitalmente, se o utilizador usar alguma ferramenta), e terminar com a assinatura do config. Instruir o utilizador a ANEXAR o PDF exportado antes de enviar.

## Limites

- Manter SEMPRE o aviso do rodapé: minuta base, recomenda-se revisão por advogado.
- Não prometer validade jurídica nem substituir assinatura formal; se o utilizador pedir assinatura eletrónica, sugerir que carregue o PDF na ferramenta dele (Autenticação.gov, Assinatura.pt, etc.).
- Nunca inventar cláusula financeira: tudo vem da base de dados/utilizador.
