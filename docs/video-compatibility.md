# RC7 — compatibilidade de captura e encoder

No primeiro teste físico em Arch KDE Wayland com Vega 11, o motor encerrou com 139 ao tentar Vulkan. VA-API também não resolveu segundo o usuário; a causa exata ainda não foi estabelecida. KDE Wayland agora sugere KWin + CPU (H.264 ultrafast), evitando o teste automático de encoders GPU. Se não funcionar, tente Portal + CPU. KWin + VA-API é opção de desempenho, dependente de drivers. X11 + CPU requer uma sessão X11 real; XWayland não substitui essa sessão. Modo automático restaura a seleção automática removendo os parâmetros gerenciados de vídeo. Manter configuração atual preserva edição manual.

Não altera permissões de segurança, não executa como root e não reinicia o servidor automaticamente após crash. A codificação por CPU pode reduzir FPS do jogo; comece com um convidado e 720p30, depois avalie os demais. O CI usa Xvfb/X11, não reproduz GPU Vega ou KDE Wayland. Nenhuma garantia de correção física antes do teste.

Referência: https://docs.lizardbyte.dev/projects/sunshine/v2026.914.233613/md_docs_2configuration.html
