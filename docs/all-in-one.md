# Doencaplay independente — plano de implementação

1.1 alpha: o botão Preparar motor baixa o AppImage do Sunshine para Linux x86_64 e o Moonlight portátil para Windows x64 diretamente dos projetos oficiais, após confirmação, com versões fixadas e SHA-256 fornecido pelo GitHub. Nenhum instalador de terceiros é executado automaticamente. Os componentes ficam no diretório de dados do usuário; o launcher prioriza o componente gerenciado. O download real e a execução precisam ser validados. Sunshine ainda pode exigir permissões do sistema (captura e uinput), FUSE/bibliotecas ou configuração inicial. Moonlight pode exigir runtime do sistema. Não redistribuímos os binários nesta fase.

Próximas etapas:
- Integrar o pareamento e configuração de sessão sem abrir interfaces externas; manter confirmação do host.
- Criar serviço de sinalização e conectividade NAT traversal autenticada e criptografada, com fallback relay para CGNAT. Avaliar WebRTC/ICE ou transporte de túnel maduro que suporte TCP e UDP do GameStream. Não abrir portas públicas automaticamente.
- Definir quem hospeda e paga pelo relay, limites e prevenção de abuso, revogação e expiração de convites. Sem infraestrutura implantada, não anunciar conexão WAN autônoma.
- Para distribuição offline com motores incorporados, revisar GPL, avisos e código-fonte correspondente e dependências de sistema. O nome Doencaplay não remove atribuição aos projetos upstream.
- Testar instaladores limpos, jogo em LAN e WAN, captura Wayland/AMD e controles reais.

A meta é um único aplicativo instalado por pessoa. O estágio atual reduz instalação manual de motores, mas ainda não elimina a rede privada externa.
