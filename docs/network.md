# Conectividade 0.8

Meus IPs lista candidatos locais: Tailscale e interfaces IPv4 privadas detectadas. Se ambos estiverem na mesma LAN, não é necessário Tailscale. Pela internet, ainda é necessário que exista uma rede privada roteável (Tailscale ou VPN configurada pelo usuário); não implementamos NAT traversal próprio, servidor de descoberta nem relay.

Verificar host testa apenas as portas TCP padrão 47989 e 47984 do Sunshine no endereço escolhido, com timeout curto. Não verifica UDP, identidade, pareamento, áudio, latência de jogo ou disponibilidade de encoder. Não escaneia sub-redes, não abre portas e não muda o firewall.

A execução de motores externos restaura o ambiente de bibliotecas do sistema quando empacotado pelo PyInstaller. Referências: https://docs.lizardbyte.dev/projects/sunshine/latest/md_docs_2configuration.html e https://pyinstaller.org/en/latest/common-issues-and-pitfalls.html.
