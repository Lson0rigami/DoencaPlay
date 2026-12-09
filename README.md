# Doencaplay — 2.3.0a10

Se o servidor estiver em execução e o convite falhar pela internet, siga o [diagnóstico do host Linux e do convidado Windows](docs/direct-connection.md#teste-entre-duas-casas).

Jogue com amigos: host Linux, convidado Windows. O próprio computador hospeda o streaming e o chat. Sunshine e Moonlight são motores oficiais preparados pelo aplicativo quando necessários, não uma instalação manual obrigatória. A conexão direta exige rede alcançável; não há VPS obrigatória nem solução universal de CGNAT.

## Primeiro teste físico

Baixe os artefatos Linux e Windows da mesma execução aprovada em [Actions](https://github.com/Lson0rigami/DoencaPlay/actions). Extraia todo o ZIP. Abra o executável ou use o instalador incluído. Siga [Primeira partida](docs/first-play.md), [Instalação](docs/install.md) e [Chat](docs/chat.md). A identidade visual é roxa. O chat de texto é opcional, TLS com convite separado e histórico temporário. Não abra a administração do Sunshine à internet.

## Estado

A RC2 passou nos dez jobs de CI. A RC3 passou no CI; a RC4 precisa de nova validação; ainda não certificamos streaming físico, AMD/Wayland, áudio e controles reais. [Critérios de estabilidade](docs/release-gate.md).

## Desenvolvimento

Python 3.10+ com Tk: python -m pip install . ; python -m doencaplay ; python -m unittest discover -s tests -v. Os builds portáteis incluem o launcher e scripts; os motores upstream são baixados sob consentimento. Não execute o protótipo de controles independente em paralelo ao streaming.

## Guias

- [Rede e NAT](docs/host-readiness.md)
- [Hospedagem](docs/self-hosting.md)
- [Pareamento](docs/pairing-nat.md)
- [Convidados](docs/guest-management.md)
- [Changelog](CHANGELOG.md)

A licença do código próprio ainda será definida pelo autor. Os motores têm licenças próprias e seus binários não são redistribuídos neste ZIP.

## Clube da Doença
Foto do grupo incorporada à abertura e ao cabeçalho. Mouse e teclado remotos são opções independentes do host, desativadas por padrão. Playtest alvo: host e três amigos; não há garantia de capacidade física antes do teste.

RC5 corrige a falha 403 da API do GitHub vista no primeiro teste físico: download direto dos motores com SHA-256 e tamanho fixados. Status da preparação visível no topo e área de ações com rolagem. O CI ainda precisa validar a atualização.

RC6 carrega explicitamente certificados CA do sistema Linux, preservando verificação HTTPS e SHA-256. O CI também testa o download completo a partir do executável empacotado (não apenas do Python do runner).

RC7: seleção explícita de captura/encoder e modo de compatibilidade KDE Wayland; veja [compatibilidade de vídeo](docs/video-compatibility.md). A correção do crash físico ainda precisa ser testada.

## Fluxo simples
[Guia de conexão 2.1](docs/simple-play.md): criar partida, copiar convite, entrar, PIN na primeira vez. Configurações avançadas separadas. Internet direta ainda exige caminho alcançável.

## Rede autônoma (em desenvolvimento)
[Plano e laboratório de relay](docs/relay-roadmap.md). O transporte FRP experimental não está habilitado na interface, nem há endpoint público implantado. Para o teste físico, use a versão 2.1 RC2.

2.2 alpha 2: laboratório de relay privado STCP/SUDP, três visitantes concorrentes e reinício de transporte; preparação do frpc Windows. Visual roxo com contraste e hierarquia de ações refinados. Ainda sem relay público ou integração de fallback na interface.

2.2 alpha 3 adiciona CI com cinco redes isoladas e três convidados sem rota direta, para validar o transporte alternativo.

2.3 alpha 1: host e cliente Linux/Windows x64, download fixado de ambos os motores em ambas plataformas. Host Windows experimental, drivers e captura física pendentes. Relay continua em laboratório.

Interface roxa com menu lateral, chat integrado, painel de controles e status real da sessão: [guia visual](docs/interface.md).

2.3 alpha 3: tentativa automática de mapeamento UPnP temporário com confirmação, comparação WAN/STUN, proteção das regras existentes e limpeza ao encerrar. CGNAT sem rota de entrada continua exigindo alternativa. Nenhum relay obrigatório.

[Conexão direta automática](docs/direct-connection.md): verificação UPnP temporária, sem relay obrigatório; teste SOAP local e proteção de regras existentes.

2.3 alpha 5: fallback PCP após indisponibilidade da descoberta UPnP, sem instalar VPN ou depender de relay. Portas fixas, nonce e concessões temporárias. Compatibilidade real do gateway ainda precisa ser testada.

2.3 alpha 6: convites DP3 com até três rotas IPv4/IPv6 globais, seleção concorrente e uma tentativa adicional. IPv6 depende de conectividade e firewall dos dois lados. Host Internet habilita dual stack mediante consentimento. Chat IPv6/convite unificado ainda pendente.

2.3 alpha 7: laboratório isolado de PCP com DNAT real, IPv6, TCP/UDP e limpeza; instalador Linux com caminho current e versão confirmada pelo próprio executável.

2.3 Alpha 8: [modo temporário sem PIN manual](docs/no-manual-pin.md). Convite DP4, aprovação por clique, sem troca de números. Pareamento interno e confirmação do host preservados.
