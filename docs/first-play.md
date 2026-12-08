# Primeira partida — Doencaplay 2.0 RC4

## Instalar
Baixe o pacote Linux e Windows da mesma execução aprovada em https://github.com/Lson0rigami/DoencaPlay/actions. Extraia o ZIP completo. No Linux, execute bash linux-install.sh ou chmod +x Doencaplay && ./Doencaplay. No Windows, execute INSTALAR-WINDOWS.cmd ou abra Doencaplay.exe. Não é preciso instalar Python, Sunshine ou Moonlight separadamente; o aplicativo oferece preparar os motores oficiais no primeiro uso.

## Host Linux
1. Escolha Hospedar e Verificar PC. Corrija requisitos do sistema identificados, especialmente sessão gráfica, PipeWire e acesso a uinput.
2. Abra servidor e aceite a preparação oficial se solicitada. Aguarde a porta local responder. Se for a primeira execução, crie acesso local; use Configurar/PIN como alternativa se a API não funcionar.
3. Na mesma rede, escolha Meus IPs e selecione o endereço local acessível. Na internet, use Diagnóstico NAT, confirme o WAN do roteador e configure acesso restrito manualmente se necessário. Não encaminhe a porta administrativa 47990.
4. Gere e copie convite; envie ao amigo em privado.

## Convidado Windows
1. Escolha Jogar com amigo. Cole o convite e confirme o endereço.
2. Na primeira conexão, use Parear pela primeira vez; adicione o IP do host no motor cliente, forneça o PIN ao host. A preparação do motor é oferecida automaticamente.
3. O host abre Aprovar PIN, informa as credenciais administrativas locais, seleciona a solicitação esperada e confirma. Se a API não funcionar, use Configurar/PIN.
4. Após o pareamento, conecte ao Desktop. Configure inicialmente H.264, 720p, 60 FPS e 8 Mbps na interface cliente se necessário. Conecte o controle físico. No Ryujinx, selecione o controle remoto para o jogador 2.
5. Joguem por 15 minutos, registrem imagem, áudio, comandos, latência e desconexões. Encerre o servidor ao terminar.

Se o host estiver atrás de CGNAT, o servidor local não garante entrada pela internet. LAN funciona sem VPN; internet exige caminho alcançável. Não desative criptografia nem exponha a administração para contornar erros. Esta é uma candidata: consulte docs/release-gate.md.

## Chat opcional
Após abrir o servidor e escolher o endereço, use Abrir chat / copiar convite. Envie o código DPCHAT1 ao amigo separadamente do convite de jogo. Ele usa Entrar no chat. Consulte [chat](chat.md) para requisitos da porta TCP 48020 e segurança.

## Playtest #001 — quatro pessoas
Host local + três convidados, todos na mesma versão. Pareie um de cada vez e inicie o mesmo Desktop. Configure o cliente inicialmente em H.264, 720p, 30 FPS e 4 Mbps por convidado (aproximadamente 12 Mbps de upload de vídeo para três, mais overhead). Aumente FPS ou bitrate apenas após estabilidade; GPU Vega pode limitar sessões simultâneas. No Ryujinx, configure P1 local e P2/P3/P4 individualmente, testando cada dispositivo físico. Teclado e mouse podem ser habilitados separadamente antes de abrir o servidor, com consentimento; compartilham a entrada do desktop, não viram três teclados independentes. Para alterar permissões, encerre e reabra o servidor. Não use o protótipo independente de gamepad em paralelo. O Sunshine fixado já não impõe o limite antigo de sessões channels; hardware/rede e mapeamento real continuam sujeitos a teste.
