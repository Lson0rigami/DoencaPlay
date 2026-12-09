# Changelog

## 2.3.0a10 (hospedagem entre redes)
- Prioriza o IPv6 de saída do host e consulta a rota do sistema mesmo sem a ferramenta de interfaces. Reconhece IPv4 público atribuído diretamente ao computador.
- Diferencia WAN compartilhada, WAN privada e endereço desconhecido. O convidado vê quais portas TCP responderam em uma tentativa parcial.
- O host pode gerar um convite DP4 para uma rota pública já configurada em IPv4 ou IPv6 pelo painel avançado.

## 2.3.0a9 (validação do fluxo sem PIN manual)
- Corrige leitura do convite DP4 no botão Entrar e testa o caminho completo até o comando Moonlight.

## 2.3.0a8 (sem PIN manual)
- Convite DP4 com PIN interno aleatório, prazo de autorização de 10 minutos e consumo após aprovação.
- Moonlight recebe PIN automaticamente; host confirma o amigo sem digitar números.
- Testes de convite, comando e aprovação seletiva. Sem desativar autenticação ou mudar conectividade.

## 2.3.0a7 (laboratório de rede direta)
- Teste de PCP com DNAT efetivo, IPv6 roteado, TCP/UDP e limpeza em namespaces.
- Preserva rotas IPv6 na sessão, evita anunciar IPv6 quando o host foi aberto somente em IPv4.
- Atalho Linux estável current e confirmação de versão na instalação.
- CI e teste físico ainda necessários.

## 2.3.0a6 (rotas diretas IPv4/IPv6)
- Convite DP3 com múltiplas rotas públicas, seleção concorrente e retry limitado.
- Dual stack no modo Internet, sem alteração automática de firewall.
- Testes de validação, fallback, escolha e perfil.
- IPv6 físico e streaming ainda pendentes.

## 2.3.0a5 (PCP)
- Fallback PCP MAP após falha de descoberta UPnP, com nonce, PREFER_FAILURE e concessões temporárias.
- Testes do formato binário, respostas divergentes, rollback e limites do fallback.
- Não contorna CGNAT restritivo; não habilita NAT-PMP sem propriedade de concessões.

## 2.3.0a4 (refinamento do mapeamento)
- Teste real de HTTP/SOAP contra roteador simulado, validação de XML.
- Não empresta concessões temporárias de outros serviços; monitora regras estáticas preexistentes.
- Evita disputa entre liberação e criação de concessões, guarda IP da sessão.
- Roteador e partida física ainda pendentes.

## 2.3.0a3 (conexão direta automática)
- UPnP IGD temporário sob consentimento, comparação de IPv4 WAN e STUN, sem administração, sem alterar regras conflitantes.
- Renovação e limpeza das concessões próprias, tratamento de falhas e CGNAT.
- Testes de conflito, rollback, segurança de URL e correção do mock KDE no CI Windows.
- Não garante alcance externo nem atravessa CGNAT restritivo; relay continua experimental.

## 2.3.0a2 (dashboard do clube)
- Menu lateral com foto, navegação, cartões e painel de controles.
- Chat real integrado e layout adaptativo para janelas estreitas.
- Barra inferior com estado real do processo e tempo de hospedagem; sem métricas fictícias.
- Smoke test de layout compacto e amplo. Rede autônoma pública ainda pendente.

## 2.3.0a1 (multiplataforma)
- Hospedagem Windows experimental e cliente Linux com componentes oficiais fixados.
- Seleção de vídeo por sistema, perfil Windows DDX/software e checagem do binário real Windows no CI.
- Download dos dois motores em cada plataforma pelo executável compilado.
- Sem instalação automática de drivers, sem relay público.

## 2.2.0a3 (teste de redes isoladas)
- Cinco namespaces, host inacessível diretamente, três visitantes e troca TCP/UDP pelo relay privado.
- Teste CI exclusivo em runner descartável; sem provisionamento público, nem promessa de conexão universal.

## 2.2.0a2 (rede privada e visual)
- STCP/SUDP com chaves por sala e listeners locais, sem portas públicas de streaming no relay de laboratório.
- Teste com três visitantes simultâneos, chave incorreta, ausência de portas públicas e recuperação após reinício do host de transporte.
- Download fixado de frpc Windows e teste de execução.
- Refinamento visual roxo, botões, contraste e navegação ativa.
- Sem implantação pública ou streaming real pelo relay.

## 2.2.0a1 (laboratório de rede)
- Base experimental de relay TCP/UDP com FRP oficial fixado, TLS e lista restrita de portas de streaming.
- Teste real de transporte em loopback no CI, sem expor administração.
- Nenhuma infraestrutura pública implantada, nenhum fallback GUI ainda; NAT traversal e streaming real pendentes.

## 2.1.0rc2 (refinamento do fluxo)
- Autoriza uma única solicitação diretamente pelo PIN; mantém seleção se houver várias.
- Limpa estado de pareamento ao alterar convite e estado de sala ao encerrar servidor.
- Explica falha de rede privada ou internet separadamente. UPnP permanece desativado.

## 2.1.0rc1 (fluxo simples)
- Tela principal compacta com Criar partida, Copiar convite, Autorizar amigo e Entrar; controles técnicos ocultos por padrão.
- Descoberta de endereço após servidor pronto e cópia automática do convite.
- Verificação TCP antes de parear, mensagem clara de rede inacessível.
- Comando Moonlight pair direto no endereço, sem adicionar host manualmente; stream com parâmetros leves e múltiplos controles.
- Credenciais administrativas somente na memória durante a sessão; autorização seletiva preservada.
- Chat continua opcional em avançado; NAT traversal/relay ainda não implementado.

## 2.0.0rc7 (compatibilidade de vídeo)
- Seletor de captura e encoder; KDE Wayland sugere KWin + CPU H.264 para evitar Vulkan/VA-API durante o diagnóstico.
- Substituição sem duplicatas das opções gerenciadas, preservação de permissões e mensagens de crash.
- Teste do motor real no CI utiliza o perfil explícito X11 + software; Vega/Wayland físico ainda pendente.

## 2.0.0rc6 (correção HTTPS)
- Carrega o repositório CA do Linux explicitamente; mantém verificação de certificados, hostname e SHA-256.
- CI testa download real de motores pelo executável PyInstaller em Linux e Windows.
- Corrige diferença entre ambiente de build e máquina do jogador; validação física pendente.

## 2.0.0rc5 (correção do primeiro teste)
- Download direto dos motores oficiais com SHA-256 e tamanho fixados, sem consulta REST no computador do jogador.
- Teste de instalação sem API e rejeição de arquivo alterado.
- Status fixo no topo, indicador de preparação, erro de download visível e área com rolagem.
- Mantém os motores e o protocolo da RC4.

## 2.0.0rc4 (Playtest #001)
- Foto do Clube da Doença embutida no splash, cabeçalho e ícone da janela.
- Mouse e teclado remotos opcionais, consentimento e seleção antes da hospedagem; gamepads habilitados.
- Integração TLS do chat com quatro participantes e testes de configuração de entrada.
- Guia de primeira partida para host mais três convidados.

## 2.0.0rc3 (candidata de primeiro teste)
- Identidade roxa e chat de texto opcional hospedado no próprio PC, janela integrada e convite separado.
- TLS com pinagem, token de sessão, histórico temporário limitado e encerramento junto ao host.
- Testes unitários e integração TLS com certificado do Sunshine real; sem alegar teste físico aprovado.
- Documentação de instalação e primeira partida atualizada.

## 2.0.0rc2 (candidata)
- Corrige libOpenGL ausente no runner, amplia bibliotecas gráficas e testa carregamento do motor real antes da API.
- Captura stderr de inicialização e identifica bibliotecas ausentes; diagnóstico de EGL/OpenGL no host.
- Origem local nas chamadas administrativas, sem desativar CSRF ou pinagem de certificado.
- Testes do instalador em CI e regressão de certificado divergente.
- Ainda depende de confirmação do CI e partida real.

## 2.0.0rc1 (candidata integrada)
- Consolidação de hospedagem local, preparação de motores, PIN, convites, NAT e instalação única.
- Verificação de integridade e conteúdo de pacotes no CI; requisitos EGL/OpenGL do runner.
- Guia atualizado de primeira partida e critérios obrigatórios de estabilidade.
- Sem promoção estável enquanto testes reais de host/streaming estiverem pendentes.

## 1.9.0a1 (alpha)
- Instalação local sem privilégios e atalhos Linux/Windows incluídos no ZIP.
- Mantém versões anteriores e dados de usuário; não altera políticas PowerShell.
- Alternativa portátil continua disponível. Scripts ainda exigem validação de instalação real.

## 1.8.0a1 (alpha)
- Interface por modo, ocultando ações de convidado quando se hospeda e vice-versa.
- Colar e conectar com confirmação; troca de modo limpa endereço e convite para evitar compartilhar destino errado.
- Indicador separado do processo do servidor, sem confundir com transmissão confirmada.
- Teste gráfico ampliado.

## 1.7.0a1 (alpha)
- Diagnóstico local de sessão gráfica, PipeWire, uinput e endereços de rede.
- Correção do runner para biblioteca PipeWire ausente no teste real do Sunshine.
- Conexão direta continua condicionada à rede; sem abertura automática de portas.

## 1.6.0a1 (alpha)
- Job de integração com Sunshine real para inicialização e API administrativa em tela virtual.
- Diagnóstico TCP de host público com confirmação e modo AppImage sem FUSE.
- Ajuste do layout dos controles de hospedagem.
- Sem validação de streaming físico ou NAT traversal universal.

## 1.5.0a1 (alpha)
- Modos Hospedar e Jogar com amigo, criação inicial de administrador local e lista/revogação seletiva de pareamentos.
- Perfil cria Desktop padrão sem sobrescrever apps existentes.
- Validação de API e senha, testes simulados; integração física ainda pendente.

## 1.4.0a1 (alpha)
- Aprovação seletiva de PIN no host com API local e certificado conferido.
- Diagnóstico STUN opcional e comparação com WAN do roteador, sem alterar rede.
- Testes unitários de validação e parsing. Pareamento real e streaming pendentes.

## 1.3.0a1 (alpha)
- Preparação automática consentida ao hospedar/conectar, com continuidade após download.
- Origem oficial exata dos arquivos fixados e teste de download real no CI.
- Perfil com estado, certificados e credenciais separados; entrada remota limitada a gamepads por padrão.
- Feedback de inicialização do servidor; configuração/PIN ainda na interface local do motor.

## 1.2.0a1 (alpha)
- Servidor de streaming hospedado pelo próprio PC, perfil separado com criptografia obrigatória e administração local.
- Convites DP2 para IPv4 público, confirmação explícita, DP1 e LP1 preservados.
- Encerramento do servidor ao fechar o launcher; sem abertura automática de portas.
- Conexão direta condicionada a alcançabilidade; CGNAT e WAN ainda não validados.

## 1.1.0a1 (alpha)
- Preparação integrada e consentida dos motores portáteis oficiais para Linux host e Windows cliente.
- Versões fixadas, checagem de SHA-256, extração segura e armazenamento local.
- Plano de conectividade independente, sem alegar WAN própria nesta versão.

## 1.0.0rc1 (candidata, não estável)
- Prevenção de instância duplicada na porta administrativa padrão.
- Encerramento explícito apenas do host iniciado pelo launcher; diagnóstico na interface.
- Tratamento de Moonlight aberto e diretórios de renderização inacessíveis.
- Gate de estabilidade e guia de primeira partida atualizado.
- Validação de streaming real continua obrigatória.

## 0.8.0a1 (alpha)
- Detecção de endereços locais, seleção de IP e verificação TCP do Sunshine.
- Diagnóstico em worker sem bloquear a interface.
- Isolamento de bibliotecas do PyInstaller ao executar motores externos.
- LAN sem Tailscale; internet ainda requer rede privada configurada.

## 0.7.0a1 (alpha)
- Builds portáteis Linux x86_64 e Windows com autoteste do binário empacotado.
- ZIP distribuível e manifesto SHA-256, guia de instalação e alternativa Python.
- Motores externos não incluídos; binários não assinados.

## 0.6.0a2 (instável)
- Renomeação do aplicativo, pacote, comandos, gamepads, testes, documentação e builds para Doencaplay.
- Convites DP1 com leitura retrocompatível de LP1.
- O protocolo de controles mantém a versão 1.

## 0.6.0a1 (instável)
- Guia de primeiro jogo e atalhos de instalação dos motores.
- Teste de rede em namespaces separados e teste Tk em Xvfb.
- Build portátil Windows via CI e launcher Linux sem privilégios.
- Aceitação física pendente; não é uma versão estável.

## 0.5.0 (alpha)
- Empacotamento Python via pyproject, entrada python -m linkplay e comandos instaláveis.
- Diagnóstico local sem privilégios e plano de aceitação física 0.6.
- Documentação atualizada com limites explícitos.
- Sem instalador autônomo ou otimização de encoder medida.

## 0.4.0 (alpha)
- Convites manuais com endereço privado e nome do aplicativo.
- Geração, cópia e carregamento na interface; confirmação manual antes de conectar.
- Testes de round-trip e rejeição de dados inválidos.
- Não inclui serviço de salas, autenticação própria do streaming ou NAT traversal.

## 0.3.0 (alpha)
- Interface desktop Tkinter para hospedar, configurar, parear e conectar.
- Monitoramento de processos e mensagens de erro; sem alegar status real de streaming.
- Validação gráfica pendente.

## 0.2.0 (alpha)
- Integração de streaming via executáveis Sunshine e Moonlight externos.
- Detecção de binários e Flatpak, comandos sem shell, restrição a endereços privados.
- Documentação de preparação e testes unitários do launcher.
- Validação física pendente.

## 0.1.0 (alpha)
- Protocolo experimental de controles remotos TCP e gamepads uinput.
