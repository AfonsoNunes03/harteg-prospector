---
description: Configura o plugin — assinatura, preferências e ligação à Hostinger (corre uma vez)
---

Configura o ambiente do Harteg Prospector. Segue esta ordem:

## 1. Pasta de trabalho

Verifica se há uma pasta do utilizador ligada. Se não houver, pede para ligar uma pasta (ex.: "Clientes") usando a ferramenta de pedido de pasta — tudo (config, leads e sites criados) será guardado nela para persistir entre sessões.

## 2. Verificar config existente

Procura `prospector-config.json` na pasta ligada. Se existir, mostra um resumo (sem exibir a palavra-passe) e pergunta o que o utilizador quer atualizar. Se não existir, recolhe os dados abaixo.

## 3. Dados do utilizador (perguntar via AskUserQuestion / formulário)

Recolhe:

- **Assinatura da proposta**: nome completo, como se quer apresentar (ex.: "Designer de páginas de alta conversão") e WhatsApp/telefone de contacto.
- **Nichos padrão de prospeção**: sugere nutricionistas, psicólogos, advogados e psicólogos clínicos como ponto de partida, mas deixa o utilizador editar livremente.
- **Cidade/região padrão**.
- **Leads qualificados por procura**: padrão 10.
- **Modo de envio da proposta**: padrão "criar rascunho no Gmail para revisão" (recomendado). Alternativa: enviar diretamente.

## 4. Ligação à Hostinger

Pergunta se o utilizador já contratou a hospedagem Hostinger.

- **Se ainda não contratou**: explica brevemente que precisa de um plano que aceite vários sites, que ao contratar pode ganhar domínio grátis (conforme o plano), e que depois de ativar deve voltar e correr `/setup` de novo. Guarda a config parcial e termina.
- **Se já contratou**: NÃO recolhas nenhum dado da Hostinger pelo chat (nem utilizador, nem servidor — e JAMAIS a palavra-passe). Tudo vai num só lugar, o separador Definições do dashboard:
  1. Instrui: abre o dashboard (`iniciar-dashboard.bat` na pasta ligada) → separador **Definições** → secção **Ligação Hostinger**.
  2. Aí preenche os 4 campos + palavra-passe: utilizador FTP, domínio, servidor (disponíveis em hPanel → Hosting → Avançado → Contas FTP) e a palavra-passe. Clica em "Guardar ligação" → tudo vai do browser diretamente para o `prospector-config.json` no computador, sem passar pelo chat.
  3. Pede para avisar quando guardar ("guardei") — aí LÊS a config (verificando que os campos estão preenchidos, sem nunca exibir a palavra-passe) e corres o teste de ligação.

  Nunca exibas, imprimas ou registes a palavra-passe em nenhuma saída. Se preferir, editar o `prospector-config.json` à mão também vale.

## 5. Guardar e testar

Guarda tudo em `prospector-config.json` na pasta ligada, neste formato:

```json
{
  "assinatura": { "nome": "", "apresentacao": "", "whatsapp": "" },
  "prospecao": { "nichos": ["nutricionistas", "psicologos", "advogados", "psicologos-clinicos"], "cidade": "", "leadsPorBusca": 10 },
  "envio": { "modo": "rascunho" },
  "hostinger": { "usuario": "", "dominio": "", "servidor": "", "senha": "", "pastaBase": "clientes" },
  "rondas": { "limiteDemos": 5, "limiteConceitos": 10, "periodicidadeDiasReferencia": 2 },
  "rgpd": { "retencaoDias": 365 }
}
```

Se os dados da Hostinger foram indicados, testa a ligação seguindo a skill `deploy-hostinger`: publica uma página `teste.html` simples e informa o URL público ao utilizador. Se o teste falhar, diagnostica (credenciais, servidor, método de upload) antes de concluir.

## 6. Dashboard inicial

Segue a secção "Setup" da skill `dashboard-leads`: copia `dashboard-server.py` e `iniciar-dashboard.bat` para a raiz da pasta ligada, cria a base de dados `prospector.db` (esquema da skill) e gera o `dashboard.html` do template. Explica ao utilizador: duplo clique em `iniciar-dashboard.bat` abre o painel completo em http://localhost:8765 com edição/eliminação a guardar na base de dados (requer Python no Windows; sem ele, o dashboard.html abre em modo leitura).

## 7B. Entregar o manual e os scripts

Copia da pasta do plugin para a pasta ligada (substituindo versões antigas): `manual.html` (manual do utilizador) e os 4 ficheiros do publicador (skill `deploy-hostinger`, pasta references): `publicar-agora.ps1`, `publicar-agora.bat`, `publicador-oculto.vbs`, `instalar-publicador.bat`. Pede UM duplo clique no `instalar-publicador.bat` (regista o publicador automático no Windows — única vez; o teste de ligação do item 5 pode usar este fluxo). Apresenta o `manual.html` ao utilizador com a frase: "Este é o teu manual — guarda-o que responde a 90% das dúvidas."

## 7. Terminar

Confirma o que foi guardado e explica o ciclo (guiando SEMPRE o próximo passo no final de cada comando): `/prospectar` → `/redesenhar` → `/publicar` → `/proposta`, com `/editor` opcional para ajustes manuais e o `dashboard.html` como painel de controlo de tudo.
