# Doencaplay — 2.0.0rc2 (candidata de lançamento)

Launcher Linux-first para jogar pela rede com amigos. Experimental, sem conta central. Integra Sunshine e Moonlight instalados separadamente; não inclui um motor próprio de streaming.

**Estado:** 2.0 RC2, candidata integrada a primeiro teste físico, não versão estável. Áudio/vídeo, GPU AMD, Wayland, controles físicos, Windows e múltiplos convidados ainda precisam de validação real.

## Primeiro teste da 2.0 RC2

Siga [o guia de primeiro jogo](docs/first-play.md). Os artefatos do CI, quando gerados, estão na aba [Actions](https://github.com/Lson0rigami/DoencaPlay/actions). Sunshine e Moonlight são dependências separadas. Tailscale ou outra rede privada é necessária pela internet; na LAN não é obrigatório.

## Migração de nome

O pacote agora é `doencaplay`, com os comandos `doencaplay`, `doencaplay-stream` e `doencaplay-doctor`. Se instalou a versão anterior, remova o pacote antigo com `python -m pip uninstall linkplay` antes de instalar esta versão. Convites LP1 antigos ainda podem ser carregados.

## Instalação

O primeiro teste será feito quando host e amigo estiverem disponíveis. Python 3.10+ com Tk e os motores externos são necessários; para Arch, instale Tk com o gerenciador de pacotes. Use Python 3.12 se quiser experimentar também o módulo pygame 0.1.

Dentro do repositório, em um ambiente virtual:

```bash
python -m pip install .
python -m doencaplay.doctor
python -m doencaplay
```

O comando `doencaplay` também abre a interface quando o ambiente virtual está ativo. O CI gera candidatos portáteis para Windows e Linux x86_64, com teste de execução e checksum. Consulte [o guia de builds](docs/portable.md). No Windows, instale o Moonlight Qt oficial; no Linux, o Sunshine oficial. Use somente rede privada, sem abrir portas ao público.

## Preparação integrada

Ao abrir servidor ou conectar, o Doencaplay oferece preparar automaticamente o componente portátil oficial se estiver ausente. [Guia de instalação única](docs/easy-setup.md). Ainda há pareamento, permissões de sistema e rede privada para internet. [Plano all-in-one](docs/all-in-one.md).

## Hospedagem no próprio PC

O botão **Abrir servidor** inicia o motor com perfil próprio e permite conexões LAN ou internet direta quando o host é alcançável. Nenhuma VPS obrigatória, nenhuma abertura automática de portas. [Guia de hospedagem](docs/self-hosting.md).

## Instalação no menu de aplicativos

Os ZIPs portáteis incluem scripts de instalação no perfil do usuário. [Guia de instalação](docs/install.md). A execução direta continua disponível.

## Guias

- [Preparação do host e conexão direta](docs/host-readiness.md)

- [Validação do motor oficial e diagnóstico direto](docs/engine-validation.md)

- [Fluxo de hospedagem e gerenciamento de convidados](docs/guest-management.md)

- [Pareamento integrado e diagnóstico NAT](docs/pairing-nat.md)

- [Critérios obrigatórios para a versão estável](docs/release-gate.md)

- [Conectividade e diagnóstico de rede](docs/network.md)

- [Streaming e pareamento](docs/streaming.md)
- [Interface desktop](docs/interface.md)
- [Convites e segurança](docs/invites.md)
- [Controles experimentais independentes](docs/controls.md) (não executar junto do streaming)
- [Plano do primeiro teste real](docs/acceptance.md)
- [Changelog](CHANGELOG.md)

## Testes automatizados

```bash
python -m compileall -q doencaplay tests
python -m unittest discover -s tests -v
```

Não exigem dispositivo físico. Verifique os resultados antes de considerar uma versão validada. O diagnóstico é somente leitura, não modifica permissões, serviços nem configurações dos motores.

## Validação de rede e interface

O CI inclui um teste com dois namespaces de rede Linux e dois gamepads sintéticos, além de um teste Tk em Xvfb. Esses testes não certificam streaming real.

## Licença

A licença do código próprio ainda será definida pelo autor. O repositório é público, o que não equivale a uma licença de software livre. Sunshine e Moonlight permanecem projetos separados, com licenças próprias; seus binários não são distribuídos aqui.
