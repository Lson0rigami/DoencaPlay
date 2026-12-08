# Streaming — alpha 0.2

Doencaplay integra executáveis externos instalados pelo usuário. Sunshine captura/codifica vídeo e áudio e recebe os controles; Moonlight decodifica e envia os controles. O módulo experimental doencaplay.host/client de 0.1 é separado: **não use os dois caminhos de controle simultaneamente**.

## Preparação manual (quando chegar o teste real)

- Instalar Sunshine no Linux e Moonlight Qt no Windows/Linux pelos canais oficiais.
- Preferir a rede privada Tailscale; restringir o acesso às portas de streaming a amigos autorizados, desabilitar UPnP e não encaminhar portas públicas. Consulte as instruções oficiais para as portas de sua versão.
- Iniciar Sunshine pelo launcher ou pelo serviço existente (não ambos). A interface administrativa deve permanecer local, com senha.
- Configurar Sunshine na interface local, escolher Desktop e desativar teclado/mouse remotos se desejar apenas gamepads; não compartilhar a tela com pessoas não confiáveis. Conferir opções de entrada, inclusive toque/gestos, e permissões do host.
- Selecionar encoder VA-API AMD, se suportado pelo hardware; escolher captura compatível com o compositor Wayland (KMS/wlr/portal conforme versão e ambiente). Não conceder privilégios sem entender a documentação oficial.
- No Moonlight, adicionar o IP privado do host e fazer pareamento PIN com o host. Configurar 720p/60 FPS, H.264, 8 Mbps e áudio estéreo como ponto inicial, não como garantia. Manter a opção de encerrar o aplicativo ao desconectar desativada para sessões compartilhadas.
- Iniciar pelo comando abaixo depois do pareamento; se a CLI falhar, abrir o Moonlight sem IP e usar a interface nativa.

```bash
python -m doencaplay.streaming host
python -m doencaplay.streaming configure
python -m doencaplay.streaming join 100.64.1.2 --app Desktop
```

Substitua o endereço pelo IP privado real. A configuração de qualidade e o pareamento são feitos no Moonlight/Sunshine, não pelo launcher. Não foi validado com GPU, Wayland, Windows ou internet reais. A capacidade de vários convidados simultâneos depende da versão e das configurações do Sunshine; será critério de aceitação, não recurso garantido.

Referências: https://docs.lizardbyte.dev/projects/sunshine/latest/ e https://github.com/moonlight-stream/moonlight-qt e https://github.com/moonlight-stream/moonlight-docs/wiki/Setup-Guide. Não redistribuímos ou modificamos esses motores nesta alpha.
