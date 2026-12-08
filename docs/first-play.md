# Primeiro jogo — 1.0.0rc1 (candidata)

O launcher ainda não implementa streaming próprio. Sunshine e Moonlight são necessários. O host é Linux; o amigo pode usar Windows 11. Os builds portáteis Linux e Windows estão na aba Actions quando aprovados; veja docs/portable.md. Não se exige Python para o executável portátil Windows, se disponível nos artefatos CI; o Linux usa Python + Tk.

## Host Arch Linux
1. Instale Python e Tk: `sudo pacman -S --needed python tk`.
2. Instale Sunshine pelo canal oficial: https://github.com/LizardByte/Sunshine/releases (siga os passos específicos do Arch/Wayland).
3. Instale/configure Tailscale pelo canal oficial: https://tailscale.com/download. Autorize somente o amigo, restrinja o acesso às portas necessárias e não exponha Sunshine à internet pública.
4. Extraia o build Linux portátil e execute `chmod +x Doencaplay` e `./Doencaplay`, ou clone/extraia o código e execute `bash tools/start-linux.sh`.
5. Inicie Sunshine (se já estiver rodando como serviço, não inicie outra instância) e configure localmente. Use H.264 e encoder compatível com sua GPU; confirme que gamepads estão habilitados. Desative UPnP e controles remotos desnecessários. Não compartilhe uma sessão com informações privadas.
6. Use Meus IPs ou digite seu IPv4 privado (`tailscale ip -4`) e Desktop na interface, gere o convite e envie ao amigo. O convite não concede autorização.

## Amigo no Windows
1. Instale Moonlight Qt oficial: https://github.com/moonlight-stream/moonlight-qt/releases e Tailscale.
2. Se o artefato Windows portátil estiver disponível, baixe-o no GitHub Actions da versão, extraia todo o ZIP e abra Doencaplay.exe da pasta extraída. Alternativa: instalar Python 3.12 com Tk e rodar `python -m doencaplay` na pasta do código.
3. Cole o convite no Doencaplay e clique em Carregar convite. Abra Moonlight/parear e adicione o IP do host. Faça o pareamento PIN com o host.
4. No Moonlight, escolha 720p, 60 FPS, H.264 e aproximadamente 8 Mbps como ponto inicial; conecte o gamepad antes de entrar.
5. Abra Desktop pelo Doencaplay ou pelo Moonlight se o launcher não conseguir iniciar o stream. No Ryujinx, selecione o gamepad remoto para jogador 2. Não use o módulo de controles experimentais 0.1 ao mesmo tempo.
6. Joguem, verifiquem áudio/vídeo e comandos. Use o overlay de estatísticas do Moonlight para registrar resultados. Ao terminar, desconecte e revogue acesso quando necessário.

## Se falhar
- Launcher não encontra motor: abra o executável oficial diretamente; adicione-o ao PATH se necessário.
- Sem imagem: verifique captura, compositor, encoder e logs do Sunshine; a GPU precisa suportar o modo escolhido.
- Sem gamepad: confira se o Moonlight detecta o controle, se gamepads estão habilitados no Sunshine e se o emulador reconhece o dispositivo virtual; investigue a sandbox Flatpak se necessário.
- Sem conexão: verifique pareamento, firewall e permissões de rede; não abra portas públicas para contornar.

Teste real ainda pendente. O teste automatizado de rede usa dois namespaces Linux no mesmo runner, estados sintéticos e um receptor simulado; não é teste de vídeo, áudio ou Windows físico. Consulte docs/acceptance.md para critérios completos.
