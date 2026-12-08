# Doencaplay 2.1 RC2 — fluxo simplificado

Host Linux: escolha Internet ou Mesma rede/VPN existente, clique Criar partida. O aplicativo prepara o motor, aguarda a API local e busca um endereço. Para internet, pede autorização STUN; isso não abre portas. O convite é copiado automaticamente. Envie em privado. Se houver mais de um endereço privado, selecione a rede compartilhada.

Convidado Windows: cole o convite e clique Entrar. O app testa as duas portas TCP antes de baixar/abrir Moonlight. Se não responderem, informa o problema de rede, sem repetir PIN. Se responderem, abre o pareamento diretamente no endereço do convite, via comando oficial Moonlight Qt pair. Envie o PIN ao host. Host: Autorizar amigo (PIN); credenciais administrativas ficam só na memória durante hospedagem, com seleção explícita da solicitação. Na primeira execução, crie acesso local nas configurações avançadas se necessário. Após o sucesso, feche a tela de pareamento, marque Já autorizei este computador e clique Entrar. O comando stream usa H.264, 720p30, 4 Mbps, múltiplos controles, áudio no host e não encerra o app compartilhado quando um cliente sai. Pareamento e streaming reais ainda precisam de teste; a saída do processo de pareamento não confirma sucesso.

Diagnóstico, modos de vídeo, mouse/teclado, chat e configuração administrativa ficam em Configurações avançadas / chat. Chat continua com convite opcional separado. Internet direta continua dependente de NAT e firewall. Não há relay, abertura automática de portas ou solução CGNAT universal. Teste com um convidado primeiro. Preserve o perfil KDE KWin + software que iniciou no Arch do piloto.

Referência: https://github.com/moonlight-stream/moonlight-qt/blob/v6.2.0/app/cli/commandlineparser.cpp

Se houver uma única solicitação, a confirmação do PIN autoriza diretamente; se houver várias, o host escolhe o amigo. Alterar convite invalida a opção Já autorizei, evitando assumir que um host diferente foi pareado. UPnP continua desativado: o código upstream pode remover regras conflitantes e não resolve CGNAT universalmente.
