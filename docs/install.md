# Instalar apenas o Doencaplay

Baixe o pacote correspondente ao sistema em uma execução aprovada do GitHub Actions, confira o SHA-256 e extraia todo o ZIP.

Windows: execute INSTALAR-WINDOWS.cmd para copiar o programa ao diretório do usuário e criar atalho no menu Iniciar. O script respeita a política PowerShell existente; se bloqueado, abra Doencaplay.exe diretamente na pasta extraída. Não altere a política para contornar proteções.

Linux: execute bash linux-install.sh na pasta extraída. O programa será instalado no diretório local do usuário e aparecerá no menu de aplicativos. Alternativa portátil: chmod +x Doencaplay && ./Doencaplay.

Não exige administrador nem Python separado. Motores são preparados pelo próprio aplicativo quando necessários, com consentimento. Bibliotecas e permissões do sistema ainda podem ser necessárias. A primeira partida precisa de PIN e uma rede alcançável.

Os instaladores preservam configurações e versões anteriores; não removem componentes ou arquivos de usuário. Não há assinatura de código nem desinstalador gráfico. Remova manualmente a versão instalada e o atalho se desejar; a pasta de dados contém configurações e credenciais e não deve ser removida inadvertidamente.

Nenhum servidor externo obrigatório. A conexão por CGNAT não é garantida.
