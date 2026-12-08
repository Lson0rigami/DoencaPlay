# Gate 0.6 — Primeiro teste real

Não declarar 0.6 aprovado nem publicar versão estável antes destes testes. O alvo inicial é host Arch Linux/Wayland/AMD Radeon Vega e um amigo Windows 11.

1. Ambos instalam os motores oficiais e acessam uma rede privada com permissões restritas. Confirmar que não há UPnP/port forwarding público.
2. Rodar doencaplay.doctor e verificar dependências. Parear Moonlight com Sunshine no host.
3. Iniciar Desktop ou o emulador, inicialmente 720p/60 Hz, H.264, 8 Mbps. Confirmar vídeo, áudio, captura e estabilidade.
4. Configurar controles independentes no Ryujinx. Testar botões, D-pad, analógicos, gatilhos e dois jogadores sem duplicação.
5. Jogar por 15 minutos; registrar FPS, latência e perda de quadros pelo overlay do Moonlight; comparar com a execução local. Não assumir que 60 FPS será sustentado.
6. Desconectar/reconectar o amigo e conferir que não ficam botões pressionados. Testar encerramento da transmissão sem fechar o jogo.
7. Em teste posterior, adicionar mais convidados; verificar a capacidade da versão do Sunshine e o uso de rede/encoder. Anotar resultados e problemas.
8. Validar revogação de acesso e encerramento da sessão. Não registrar senhas, PINs ou convites em issues públicas.

Resultado: documentar passou/falhou por item, hardware e versões dos motores. Correções antes da 0.6. Objetivos de longo prazo: instalador autônomo, gerenciamento efetivo de salas e convidados, conexão sem Tailscale, medição automática e adaptação de qualidade.
