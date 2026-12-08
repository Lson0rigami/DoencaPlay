# Servidor no próprio computador — 1.2 alpha

Não há VPS ou servidor de salas externo. O botão Abrir servidor inicia Sunshine no host Linux com um perfil separado no diretório de dados do Doencaplay, preservando outros perfis. Configuração local, criptografia obrigatória LAN/WAN, UPnP desativado. O Sunshine ainda exige configuração inicial, PIN e permissões Linux; esses passos não foram automatizados. O motor externo é o servidor real de streaming, não um servidor adicional.

- LAN: Abrir servidor, configurar, selecionar o IPv4 local, gerar convite DP1 e enviar ao amigo na mesma rede. Não requer Tailscale.
- Internet direta: o host precisa de IPv4 público roteável e encaminhamento de portas adequado; ver documentação oficial Sunshine/Moonlight para a versão usada. Nunca encaminhe 47990 TCP (admin), restrinja origens ao IP do amigo quando possível, use senha forte e pareamento autorizado. Marque Internet direta, informe seu IPv4 público e gere DP2. O amigo carrega e confirma antes de conectar. Convite não é credencial, não concede acesso, não contém relay.
- Não haverá alteração automática do roteador ou firewall. Desative regras criadas manualmente quando não precisar delas; desligar o servidor interrompe as sessões, mas não remove regras.
- CGNAT ou firewall do provedor pode impedir acesso externo. Um servidor no mesmo PC atrás do mesmo NAT não resolve isso; será necessário IPv4 público do provedor, IPv6 compatível futuramente ou um ponto de encontro/relay alcançável. Tailscale permanece alternativa opcional.
- Não utilizar o motor experimental TCP de controles junto com o streaming. Flatpak Sunshine não está suportado pelo perfil gerenciado nesta versão.

Referências: https://docs.lizardbyte.dev/projects/sunshine/v2026.914.233613/md_docs_2configuration.html e https://github.com/moonlight-stream/moonlight-docs/wiki/Setup-Guide.

Validação física da configuração, motor integrado e WAN ainda pendente.
