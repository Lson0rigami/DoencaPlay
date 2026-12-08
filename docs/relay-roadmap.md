# Conexão autônoma — 2.2 alpha

A aplicação deve esconder a infraestrutura de rede dos jogadores. A sessão e o jogo continuam hospedados pelo jogador. A conexão direta (LAN/IPv4) será preferida quando funcionar; o fallback exigirá um endpoint alcançável externamente, porque dois computadores atrás de NAT restritivo não podem garantir conexão sem um terceiro ponto. STUN sozinho não basta.

## Fase 1: transporte de laboratório
Integração experimental do FRP v0.72.0, com download oficial fixado por SHA-256 e tamanho, TLS com CA verificada, token aleatório, regras fixas TCP 47984/47989/48010 e UDP 47998/47999/48000. Nunca encaminhar administração 47990. O teste CI executa frps e frpc oficiais, prova ida/volta TCP e UDP e verifica que a porta administrativa não responde. Sem mudanças na GUI, sem implantação pública, sem abertura de portas no roteador. A versão 2.1 RC2 permanece a versão de teste do jogo.

## Fase 2: endpoint de retransmissão
Definir infraestrutura pública autorizada, certificado e provisionamento por sala. A primeira arquitetura é de um único host por endpoint público (portas fixas); ainda não é serviço multiusuário. O token do operador nunca vai no convite. As portas de streaming públicas precisam de controle de acesso, limites de tráfego e monitoramento; o relay vê metadados e o trecho externo depende da proteção Sunshine/Moonlight. Não ativar em produção até revisar segurança e identidade. A autenticação administrativa continua exclusivamente local. Não implantar sem autorização para infraestrutura/custos.

## Fase 3: integração e teste
Gerenciar frpc como processo interno, encerrá-lo com a partida, descobrir rota externa, testar conexão no convidado, preparar convite único e tentar relay só se a rota direta falhar. Verificar compatibilidade real com Moonlight: RTSP, UDP, áudio, controles, endereço anunciado e três convidados simultâneos. O relay pode aumentar latência e consumo de banda; encaminhamento TCP/UDP não prova streaming. Investigar ICE/QUIC ou overlay com endereços individuais para P2P e NAT traversal em etapa posterior. Não afirmar suporte universal a CGNAT antes de testes em redes reais.

Referências: https://gofrp.org/en/docs/features/tcp-udp/ ; https://gofrp.org/en/docs/features/common/network/network-tls/ ; https://github.com/fatedier/frp/releases/tag/v0.72.0 ; https://docs.lizardbyte.dev/projects/sunshine/latest/md_DOCKER__README.html


## 2.2 alpha 2
STCP/SUDP substituem a exposição direta de portas no laboratório privado. O relay aceita conexões de saída dos dois lados; os visitantes escutam apenas em loopback. Chaves aleatórias por sala; TLS validado; sem porta administrativa. O teste executa três processos visitantes e seis trocas TCP/UDP concorrentes, rejeita chave incorreta e repete após reiniciar o processo host. Windows baixa e verifica frpc.exe e executa --version. O teste é em loopback, não em NAT real nem em Moonlight. O token de infraestrutura ainda é compartilhado entre clientes de laboratório: não distribuir esse token a usuários finais. Provisionamento individual, isolamento multiusuário, integração do ciclo de vida, limites de abuso e teste Sunshine/Moonlight são pré-requisitos para produção. Não há endpoint público ativo.


## 2.2 alpha 3
Novo laboratório com cinco namespaces de rede Linux: relay, host e três convidados. Cada cliente tem somente uma interface ponto a ponto para o relay e nenhuma rota para o host remoto; o roteamento IP do relay está desligado. O teste verifica que não existe rota direta e exige respostas TCP e UDP autenticadas pelo túnel para todos os convidados. Isso modela uma situação sem alcance direto, não reproduz operadoras, CGNAT real, desempenho de internet nem o protocolo de streaming inteiro. Nenhum serviço público é provisionado pelo CI.
