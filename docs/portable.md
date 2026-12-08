# Builds portáteis — 0.7 alpha

Baixe o artefato correspondente ao seu sistema de uma execução aprovada na aba Actions. Dentro dele há um ZIP e um arquivo SHA-256. Compare o hash do ZIP com o manifesto, usando Get-FileHash no PowerShell ou sha256sum no Linux. Isso detecta corrupção, mas não é assinatura digital.

Extraia toda a pasta Doencaplay antes de executar. No Windows, abra Doencaplay.exe; no Linux x86_64, execute chmod +x Doencaplay e depois ./Doencaplay. O build Linux é gerado no Ubuntu 22.04 e depende de bibliotecas de sistema compatíveis; Arch/Wayland ainda precisa de teste físico. Se falhar, use o launcher Python do repositório.

Os motores oficiais Sunshine/Moonlight e a rede privada continuam separados. Não há instalador com privilégio administrativo nem assinatura de código. O build testa a abertura de uma janela Tk e o ciclo de convite, não o streaming.
