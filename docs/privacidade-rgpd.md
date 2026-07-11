# Nota de privacidade e RGPD (Portugal)

Esta nota cobre o mínimo aplicável ao MVP Comercial 1. Não substitui aconselhamento
jurídico — recomenda-se revisão por advogado antes de uso comercial em escala.

## Minimização de dados

O plugin só recolhe o necessário para qualificar e contactar um lead: nome do negócio,
contacto (telefone/WhatsApp/e-mail), localização, dados públicos de reputação (nota,
avaliações), e o que for necessário para o site (serviços, morada, horários — só quando
confirmados). Nunca recolher dados pessoais de terceiros não relacionados com o próprio
negócio (ex.: dados de clientes do lead).

## Origem dos dados

Todo dado recolhido tem de ter fonte registada (`public_sources`) — perfil do Google Maps,
site próprio do negócio, redes sociais públicas. Nenhum dado é comprado, obtido por scraping
massivo de terceiros, ou recolhido de fontes privadas/protegidas.

## Consentimento

A prospeção usa apenas dados públicos de negócios (não de pessoas singulares na sua
esfera privada) — não é necessário consentimento prévio do lead para a fase de
prospeção/qualificação em si (interesse legítimo comercial B2B). Consentimento explícito
passa a ser obrigatório assim que o site do cliente recolher dados dos VISITANTES desse
site (formulários, chat) — isso é tratado na fase futura do CRM do cliente (ver
`docs/arquitetura-crm-chatbot-futura.md`), nunca nesta fase.

## Retenção configurável

`prospector-config.json` pode incluir um campo `retencao_dias` (ex.: `365`) — leads
`descartado` há mais tempo do que isso podem ser eliminados pelo utilizador (eliminação
manual pelo dashboard nesta fase; eliminação automática agendada fica para fase futura,
sujeita a aprovação). Nunca eliminar leads `fechado`/com contrato ativo sem confirmação
explícita — são registos comerciais/fiscais.

## Exportação e eliminação (futuro)

Nesta fase, exportação/eliminação são manuais: os dados vivem em `prospector.db`
(SQLite) e `sites/` na pasta ligada do utilizador — exportar é copiar o ficheiro,
eliminar é apagar a linha (dashboard) ou o ficheiro. Um fluxo formal de "exportar todos os
dados de um lead" e "direito ao esquecimento" fica preparado na arquitetura (uma linha =
um lead, sem dados espalhados por múltiplas tabelas sem chave comum) mas não está
automatizado nesta fase.

## Política de privacidade e cookies (site do cliente)

Todo site criado/redesenhado deve linkar uma política de privacidade e, se usar
qualquer cookie não estritamente necessário (analytics, chat), uma política de cookies —
ambas com dados reais do cliente (nunca genéricas ao ponto de mencionar tratamentos que
não existem). Nesta fase, sem analytics/CRM/chatbot ativos por padrão, o requisito mínimo
é uma política de privacidade simples cobrindo o formulário/WhatsApp de contacto.

## Logs mínimos

Logs locais (ex.: `publicador-log.txt`) contêm só o necessário para diagnóstico técnico
(ficheiro, destino, resultado) — nunca dados pessoais de leads/clientes nos logs.

## Separação de dados

Reforça o que já está na arquitetura (ver `docs/arquitetura-crm-chatbot-futura.md`): o
CRM interno da HARTEG (leads prospectados) e o CRM de cada cliente (visitantes do site
dele) nunca partilham base de dados, autenticação ou identificadores.

## Demos

Nunca usar dados reais de um lead numa demo mostrada a OUTRO lead ou publicamente sem
autorização explícita desse lead — `publication_consent` em `prospector.db` regista essa
autorização quando existir.

## Terminologia

Este documento usa terminologia RGPD (Portugal/UE) — nunca LGPD (Brasil) — consistente
com a adaptação já feita no resto do produto (ver nota de proveniência no `README.md`).
