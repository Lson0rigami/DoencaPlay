# Doencaplay 0.1.0 — Controls First

Protótipo experimental Linux-first para multiplayer local remoto. O host Linux cria um gamepad virtual por amigo; os clientes Windows/Linux leem os controles via SDL2 e enviam estados completos a até 60 Hz por TCP. Não transmite vídeo nem áudio nesta versão.

## 1. Host: Arch Linux

No terminal, dentro da pasta extraída do projeto:

```bash
sudo pacman -S --needed python python-evdev evtest acl
sudo modprobe uinput
sudo setfacl -m "u:$USER:rw" /dev/uinput
ls -l /dev/uinput
python -m doencaplay.host
```

O `setfacl` concede ao usuário atual acesso temporário à criação de dispositivos de entrada; pode precisar ser repetido após reiniciar. Não execute o aplicativo com sudo nem torne `/dev/uinput` gravável por todos. Para revogar a ACL quando terminar: `sudo setfacl -x "u:$USER" /dev/uinput`.

O modo padrão escuta apenas em localhost. Para jogar pela internet, configure uma rede privada Tailscale entre computadores confiáveis, com as permissões de acesso adequadas; não encaminhe portas no roteador. O protocolo do protótipo não tem TLS próprio: a criptografia de trânsito depende dessa rede privada.

```bash
tailscale ip -4
python -m doencaplay.host --bind IP_DO_TAILSCALE --players 3
```

Substitua `IP_DO_TAILSCALE` pelo IPv4 retornado. Se houver firewall, permita TCP 48123 exclusivamente pela interface Tailscale para os amigos autorizados. O host gera um código aleatório novo por execução; compartilhe-o apenas com os participantes. Ctrl+C encerra a sala. O host aceita 1–4 controles remotos (3 por padrão), além de qualquer controle físico local.

## 2. Cliente: Windows 11

Instale Python 3.12 (64 bits), extraia a mesma pasta e conecte um controle USB/Bluetooth. No PowerShell, dentro do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-client.txt
.\.venv\Scripts\python.exe -m doencaplay.client --list
.\.venv\Scripts\python.exe -m doencaplay.client IP_DO_HOST
```

Se `python` não estiver disponível, use o executável Python instalado ou `py -3.12` se o launcher existir. Substitua `IP_DO_HOST` pelo IPv4 do Tailscale do host. Informe o código quando solicitado. Se o controle listado tiver outro índice, acrescente `--controller 1` (ou o índice correto). Mantenha a pequena janela aberta durante o jogo; fechar a janela encerra a conexão. Não há reconexão automática. Controles que o SDL não reconhece não são suportados nesta versão.

Cliente Linux: em um ambiente virtual com Python compatível com pygame 2.6.1, instale `requirements-client.txt` e execute os mesmos módulos.

## 3. Validação real no host

1. Inicie o host e conecte um cliente.
2. Em outro terminal execute `sudo evtest`, selecione `Doencaplay Gamepad 1` e peça ao amigo para apertar botões e mover os analógicos.
3. Confirme os eventos EV_KEY e EV_ABS. Conecte um segundo amigo e confirme `Doencaplay Gamepad 2`.
4. Abra o Ryujinx após os controles aparecerem; configure os jogadores em Input. Use controles físicos locais e virtuais distintos. O Flatpak pode exigir acesso aos dispositivos; se o evtest detectar e o emulador não listar, investigue a sandbox e o mapeamento SDL antes de mudar permissões.
5. Desconecte um cliente enquanto um botão estiver pressionado. O host deve liberar e remover aquele controle.

Não foi testado fisicamente com Ryujinx, Windows, GPU, internet real ou `/dev/uinput`. O dispositivo virtual segue o layout genérico de gamepad Linux, não é uma emulação certificada de Xbox. O suporte a alguns jogos e controles precisa ser validado.

## 4. Testes automatizados

```bash
python -m unittest discover -s tests -v
```

Os testes usam sockets TCP reais em loopback e gamepads simulados. Validam autenticação, jogadores independentes, lotação e reutilização de slots, entrada inválida, limite de mensagem e desconexão por inatividade. Não exigem bibliotecas externas nem privilégios.

## Arquitetura

- `doencaplay/client.py`: captura SDL2, normalização de botões e eixos.
- `doencaplay/protocol.py`: protocolo JSON limitado, validação dos dados.
- `doencaplay/host.py`: sessões autenticadas, slots e limpeza de conexões.
- `doencaplay/gamepad.py`: integração com evdev/uinput.
- `tests/`: testes automatizados.

Decisões provisórias: Python para prototipagem; TCP com TCP_NODELAY para simplicidade (pode acumular atraso sob perda de pacotes); Tailscale para conectividade segura; porta 48123 para evitar conflitar com a interface web padrão do Sunshine. A etapa posterior avaliará UDP/QUIC, métricas de latência e integração com streaming. Não há serviço central nem conta Doencaplay. Nenhum código de Sunshine/Moonlight foi copiado nesta versão.

## Roadmap

- 0.1: controles remotos e validação no Ryujinx.
- 0.2: vídeo/áudio, avaliar Sunshine/Moonlight e transmissão simultânea para vários clientes.
- 0.3: interface, salas, permissões, reconexão e diagnóstico de latência.
- 0.4: instaladores e host Windows.
- Futuro: avaliar NAT traversal próprio, ICE/STUN/TURN e transporte de baixa latência.

Referências técnicas: [pygame SDL2 controller](https://www.pygame.org/docs/ref/sdl2_controller.html), [python-evdev](https://python-evdev.readthedocs.io/en/stable/tutorial.html), [Linux gamepad specification](https://kernel.org/doc/html/latest/input/gamepad.html).
