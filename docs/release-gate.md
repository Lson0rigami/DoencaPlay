# Gate de estabilidade 2.0

2.0.0rc4 é a candidata do Doencaplay integrado, não uma versão estável aprovada.

## Testes obrigatórios
- CI Linux/Windows, interface, dois namespaces de rede, builds portáteis, downloads oficiais e integridade dos pacotes.
- Sunshine oficial em tela virtual: inicialização, certificado, administração, rejeição de senha inválida e de redefinição não autenticada.
- Instalação limpa em Arch Linux e Windows 11; primeira preparação, PIN, controles, vídeo/áudio, reconexão, revogação e encerramento.
- Jogo real por pelo menos 15 minutos, com estatísticas e problemas registrados.
- Internet direta somente se host alcançável. CGNAT sem caminho de entrada continua fora do escopo suportado; não prometer solução automática universal.
- Validar Wayland, AMD VA-API, /dev/uinput, bibliotecas e permissões do sistema.

A 1.6 e a 1.7 falharam no job real-host-api por dependências ausentes no runner (PipeWire e EGL respectivamente). A RC1 acrescenta requisitos gráficos, mas não declara o teste aprovado antes da execução.
A RC1 falhou por libOpenGL.so.0 ausente; RC2 inclui libopengl0 e testa também a instalação real dos launchers em ambientes de CI. A versão estável exige todos os testes acima no escopo suportado. Não promover automaticamente por número de versão.

Nenhuma VPS obrigatória. Os motores upstream são baixados pelo aplicativo quando necessários; não são redistribuídos neste ZIP. A instalação única não significa eliminar bibliotecas e drivers do sistema operacional. Sem assinatura de código ou garantia de acesso WAN em CGNAT.

RC2: todos os dez jobs passaram (run 48156573032). RC3 acrescenta interface roxa e chat opcional; exige repetir CI, testar chat entre dois clientes TLS e realizar a partida física. Não declarar estável antes do teste.

RC3: CI aprovado (48161810267). RC4 inclui foto do grupo embutida, permissões independentes de entrada e teste TLS de quatro participantes. Validar três streams remotos simultâneos mais host local, controles individuais e qualidade física antes da estabilidade.
