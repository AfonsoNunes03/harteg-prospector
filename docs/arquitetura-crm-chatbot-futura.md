# Plano técnico — CRM e chatbot de produção (fase futura, não implementada)

Este documento é **só planeamento**. Nada aqui foi construído, instalado ou ativado nesta
fase — o MVP Comercial 1 usa apenas o `prospector.db` local (SQLite) como CRM interno da
HARTEG (ver skill `dashboard-leads`). Chatbot de produção, CRM entregue ao cliente,
autenticação multi-tenant e backend hospedado **não fazem parte desta fase**.

## Dois CRMs — nunca misturar

Esta distinção é a decisão arquitetural mais importante de toda a fase futura:

- **A. CRM interno da HARTEG** (o que já existe, local, em `prospector.db`): leads
  prospectados, chamadas, conceitos, demos, propostas, vendas. Uso exclusivo da HARTEG,
  nunca exposto ao cliente final nem à internet.
- **B. CRM do cliente** (fase futura, por site publicado): visitantes, contactos,
  marcações, pedidos, conversões desse negócio específico. Uso do cliente da HARTEG,
  isolado de todos os outros clientes.

Nenhuma base de dados, tabela, token ou sessão de autenticação pode ser partilhada entre
A e B, nem entre dois clientes diferentes dentro de B.

## Entidades necessárias (fase futura)

- **`tenant`** (um por site/cliente publicado): identificador próprio, domínio(s) permitidos, plano/features ativas (`crm_enabled`, `chatbot_mode` — os mesmos campos já preparados em `prospector.db` nesta fase), hash de token de administração.
- **`lead`** (do cliente do tenant, não confundir com os leads prospectados da HARTEG): dados de contacto, UTMs de origem, página/referrer, estado no funil do próprio negócio, timestamp.
- **`chat_session`**: uma por conversa do chatbot; liga-se a um `tenant` e, quando existir, a um `lead`.
- **`chat_message`**: mensagens de uma `chat_session`, com o papel (visitante/assistente) e o fornecedor de IA que respondeu, se aplicável.
- **`usage_counter`**: contagem por `tenant` + endpoint + dia — base do controlo de custo e do rate limiting.
- **`audit_log`**: registo de ações administrativas sensíveis (mudança de estado de lead, alteração de configuração do tenant) com autor e timestamp — nunca dados de conteúdo de conversas completas, só metadados de auditoria.
- **`consent_log`**: registo de consentimento de cookies/dados por visitante, quando aplicável (ver RGPD).

## Isolamento por tenant

Toda consulta e escrita a `lead`, `chat_session`, `chat_message` e `usage_counter` filtra
sempre pelo `tenant_id`, incluindo operações de atualização (nunca só pelo id do registo —
sempre id do registo **e** id do tenant em conjunto, para impedir que a alteração de um
tenant afete dados de outro mesmo que o id do registo seja adivinhado). Múltiplos tenants
podem partilhar a mesma infraestrutura física; o isolamento é sempre lógico, garantido em
cada query, nunca "por convenção".

## Autenticação (fase futura)

Modelo de dois níveis:

- **Endpoints públicos** (chamados pelo browser do visitante do site do cliente, sem
  login): validação obrigatória de uma lista de origens permitidas por tenant — nunca um
  wildcard livre, no máximo um padrão restrito a subdomínios de um domínio base conhecido.
- **Endpoints administrativos** (usados pela HARTEG ou pelo cliente para gerir o próprio
  CRM): token por tenant, guardado como hash (nunca em texto simples), comparado em tempo
  constante para reduzir o risco de ataques de temporização.

## Leads e UTMs (do CRM do cliente — B)

Parâmetros de campanha (origem, meio, campanha, conteúdo, termo) capturados no cliente a
partir da URL de chegada, enviados junto com a captura do lead, e gravados em colunas
próprias — nunca concatenados num único campo de texto livre, para permitir filtrar e
agrupar por canal de aquisição depois.

## Consentimento

Antes de qualquer captura de lead ou início de sessão de chat num site de cliente,
registar consentimento explícito (cookies/dados), com timestamp e versão da política
aceite — nunca assumir consentimento implícito.

## Chat sessions / chat messages

Sessão de chat associada sempre a um `tenant_id` (nunca global). Histórico enviado pelo
visitante é saneado antes de chegar ao modelo de IA: só papéis de visitante/assistente são
aceites, qualquer tentativa de o histórico injetar um papel de sistema é descartada. O
prompt de sistema é sempre montado no servidor a partir do briefing gravado do tenant —
nunca aceite diretamente do cliente/browser.

## Usage counters e rate limiting

Contagem diária por `tenant_id` + endpoint, incrementada de forma atómica (para não
haver condição de corrida entre pedidos simultâneos), com limite diário configurável por
plano — pensado para proteger contra estouro de custo em fornecedores de IA com tiers
gratuitos/limitados, e para servir de base ao relatório de uso do próprio cliente.

## Audit logs

Registo mínimo de quem alterou o quê e quando, para ações administrativas (nunca o
conteúdo completo de conversas de visitantes) — suficiente para investigar um incidente
sem acumular dados pessoais desnecessários (ver RGPD, `docs/privacidade-rgpd.md`).

## Estado desta entrega

- ✅ Documentado o plano técnico (este ficheiro).
- ⛔ Nenhuma tabela, endpoint, tenant ou token foi criado.
- ⛔ Nenhum chatbot de produção foi implementado — `chatbot_mode` em `prospector.db` é só
  configuração planeada, sem backend por trás nesta fase.
- ⛔ Nenhum CRM foi entregue a nenhum cliente.
- ⛔ Nenhuma infraestrutura de hospedagem foi criada ou configurada.

A implementação real fica dependente de aprovação explícita numa fase posterior.
