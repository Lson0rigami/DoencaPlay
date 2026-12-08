# Gate de estabilidade 1.0

1.0.0rc1 é uma candidata de lançamento do **launcher** Doencaplay, não de um motor independente de streaming.

## Automação obrigatória
- Testes unitários Linux/Windows, Python 3.10 e 3.12.
- Integração TCP entre namespaces, controles sintéticos independentes e liberação ao desconectar.
- GUI Xvfb e autoteste dos executáveis portáteis Linux/Windows.
- Artefatos e hashes correspondentes ao commit candidato.

## Validação humana obrigatória
- Host Arch Linux/Wayland/Radeon Vega e convidado Windows 11 com controle físico.
- Pareamento, imagem e áudio reais, controle local/remoto independente no Ryujinx; 15 minutos sem travamentos.
- Testar reconexão, revogação, encerramento e retorno ao jogo.
- Registrar FPS e latência do Moonlight, encoder real, versões dos motores e falhas.
- Se a meta incluir três ou quatro convidados, testar simultaneamente antes de anunciar esse suporte.

## Critério de lançamento
Manter sufixo rc até automação e validação humana aprovadas. Corrigir bloqueadores e repetir testes. Nenhuma promoção automática apenas por testes simulados. O motor experimental 0.1 não está incluído nos executáveis portáteis e não deve ser usado junto com o streaming.

A 1.0 estável do launcher pode depender de motores e rede privada externos; uma versão autônoma exige projeto separado de integração ou substituição dos motores, distribuição/licenças e conectividade WAN própria.
