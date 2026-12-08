# Instalação única — 1.3 alpha

O usuário instala/extrai apenas o Doencaplay. Ao abrir servidor ou conectar pela primeira vez, o programa procura o motor compatível; se não existir, oferece download oficial automático e continua a ação original após validação SHA-256. O download é necessário uma vez e não exige instalação manual de outro aplicativo. O motor é iniciado como processo local, não como serviço.

Host: Abrir servidor → aceitar preparação se necessário → Configurar/PIN na primeira utilização → escolher IP e gerar convite.
Convidado Windows: carregar convite → Entrar (ou Abrir Moonlight/parear na primeira vez) → aceitar preparação se necessário → pareamento.

O Sunshine utiliza perfil separado com caminhos explícitos para certificados, credenciais, estado, aplicações e log. Gamepads continuam habilitados por padrão do motor; teclado, mouse e toque remotos ficam desabilitados neste perfil. Não desabilitamos criptografia ou autenticação.

A automação de CI agora baixa os componentes oficiais reais e verifica o conteúdo em uma pasta temporária. Ela não executa o streaming, não instala drivers nem valida desempenho.

Ainda há permissões do Linux, configuração inicial/PIN e acesso de rede. LAN não exige VPN; internet direta exige host alcançável. Nenhuma VPS é usada. Se o host estiver atrás de CGNAT e não houver caminho de entrada, não é possível garantir conexão direta apenas com o servidor local. Não abrimos portas automaticamente.

Referências: https://github.com/SunshineStream/Sunshine/releases/tag/v2026.914.233613 e https://github.com/moonlight-stream/moonlight-qt/releases/tag/v6.2.0 e https://docs.lizardbyte.dev/projects/sunshine/v2026.914.233613/md_docs_2configuration.html.
