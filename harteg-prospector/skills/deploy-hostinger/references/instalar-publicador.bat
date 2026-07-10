@echo off
title Harteg Prospector - instalar publicador automatico
echo.
echo  Este instalador cria uma tarefa do Windows que verifica a cada 1 minuto
echo  se ha sites na fila e publica sozinho na Hostinger. Sem janelas, sem cliques.
echo.
schtasks /Create /F /TN "ProspectorPublicador" /SC MINUTE /MO 1 /TR "wscript.exe \"%~dp0publicador-oculto.vbs\""
if %errorlevel%==0 (
  echo.
  echo  [OK] Publicador automatico instalado! Podes fechar esta janela.
  echo  Para desinstalar um dia: schtasks /Delete /TN ProspectorPublicador /F
) else (
  echo.
  echo  [ERRO] Nao consegui criar a tarefa. Fecha e executa este ficheiro
  echo  com botao direito ^> "Executar como administrador".
)
echo.
pause
