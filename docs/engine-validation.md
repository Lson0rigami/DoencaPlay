# Validação do motor — 1.6 alpha

O job real-host-api baixa o AppImage fixado, inicializa o Sunshine oficial numa tela virtual Xvfb com codificação software e usa um perfil temporário. Verifica a resposta da API HTTPS, certificado fixado, criação de administrador, lista de clientes e solicitações vazias, rejeição de senha incorreta e de uma segunda criação inicial de conta. Não imprime senhas. Não testa aprovação de PIN com Moonlight real, vídeo, áudio, GPU AMD/Wayland ou internet. Se o job falhar, investigue o resultado; não marque a versão estável.

O host pode executar o AppImage em modo extract-and-run quando FUSE não estiver acessível. O convidado pode testar as duas portas TCP padrão de um host público com confirmação e autorização, sem escanear sub-redes. Uma resposta TCP não garante identidade, UDP, pareamento ou funcionamento do streaming.

O computador do jogador continua sendo o servidor, sem VPS ou serviço central. Não há solução universal de CGNAT nesta etapa.
