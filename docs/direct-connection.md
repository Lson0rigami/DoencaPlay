# Doencaplay 2.3 — conexão direta sem relay obrigatório

## Teste entre duas casas

1. No host, abra **Hospedar → Em outra casa (internet) → Criar partida**. O status do Sunshine informa se o processo está rodando. O painel da partida informa se há um endereço para o convite.
2. Se o roteador informar uma WAN na faixa `100.64.0.0/10`, há indício de CGNAT. Uma WAN como `192.168.x.x` também pode vir de outro roteador em casa. Uma resposta vazia ou `0.0.0.0` deixa o diagnóstico inconclusivo. O IP observado pelo STUN, sozinho, não confirma acesso às portas.
3. No Linux, confira os endereços e o caminho de saída com os comandos abaixo. O campo `src` do segundo comando mostra o endereço que o sistema usaria. Com o servidor ligado, o terceiro comando mostra onde as duas portas TCP iniciais estão escutando.

   ```bash
   ip -br -6 addr show scope global
   ip -6 route get 2001:4860:4860::8888
   ss -ltn '( sport = :47989 or sport = :47984 )'
   ```

4. Se o painel gerar um convite por IPv6, envie o **DP4** em privado. No Windows, use **Jogar com amigo → Entrar**. Para testar o endereço fora do launcher, use o IPv6 global do host, sem colchetes, no PowerShell do convidado.

   ```powershell
   $destino = Read-Host 'IPv6 do host'
   Test-NetConnection -ComputerName $destino -Port 47989
   Test-NetConnection -ComputerName $destino -Port 47984
   ```

   Procure `TcpTestSucceeded` em cada resultado. Se algum for falso, confira a conectividade IPv6 do convidado e as regras de entrada do roteador e do host para aquela porta. A administração do Sunshine usa TCP 47990 e deve permanecer local. Se ambos forem verdadeiros, prossiga com **Autorizar amigo** e teste vídeo, áudio e controle em uma partida.

5. Se já existir uma rota pública configurada manualmente, mantenha o servidor aberto. Em **Configurações → Endereço e aplicativo da partida**, informe o endereço, marque **Internet direta (IPv4 ou IPv6 público)** e use **Gerar e copiar**. Para IPv6, o servidor deve ter sido iniciado por **Em outra casa**. O convidado testa a rota ao entrar.
6. Se nenhum dos PCs tiver entrada alcançável, a conexão direta desta versão depende de obter uma rota com a operadora, por exemplo IPv4 público ou IPv6 nos dois lados com entrada permitida no host. O relay privado do projeto está em laboratório e precisa de um endpoint externo para ser usado entre casas.

## Histórico da implementação na alpha 3

Para o grupo de até quatro pessoas, o modo Internet tenta UPnP mediante consentimento. Usa STUN para escolher a interface e o endereço externo, descobre IGD na rede local e compara seu WAN ao endereço observado. Se for privado, CGNAT ou divergente, não cria regras. Se for igual, consulta todas as portas de streaming e solicita concessões temporárias de 600 segundos para as livres. Preserva regras estáticas compatíveis, não altera regras conflitantes ou temporárias de outro serviço. Renova e remove somente regras com identificação própria; em crash, a expiração depende do roteador respeitar as concessões. A porta 47990 nunca é mapeada. Sunshine continua exigindo pareamento por PIN; a abertura de portas não restringe por si só as conexões aos amigos.

O convite continua sendo DP2, e o convidado verifica conectividade TCP antes de parear. A confirmação do roteador não prova acesso externo nem UDP. Se a rede não permitir, o usuário recebe a causa e pode usar a LAN ou configuração manual já existente. O projeto não exige VPN ou relay pago. PCP, NAT-PMP, IPv6 e negociação P2P ainda são candidatos a uma segunda etapa; STUN isolado não atravessa NAT. Relay privado permanece experimental.

Testes automatizados: mock de conflitos/rollback/CGNAT, validação de URL/XML e servidor SOAP real simulado em loopback. Não são um teste de roteador doméstico físico. UPnP precisa estar habilitado e o firewall deve permitir o streaming. O modo automático não tenta alterar políticas do firewall. Windows host também continua experimental.

## Alpha 5
Fallback PCP (RFC 6887) quando não é possível descobrir IGD. Gateway local selecionado pelo sistema, nonce de 96 bits, PREFER_FAILURE, endereço externo STUN e portas fixas. Não contorna conflito UPnP conhecido nem WAN privada detectada. Só remove concessões PCP confirmadas usando nonce; respostas perdidas podem deixar concessão até expiração. NAT-PMP não foi habilitado automaticamente: não oferece nonce de propriedade e pode reutilizar regras do mesmo host. IPv6 e hole punching permanecem etapas distintas; o protocolo Sunshine/Moonlight não pode usar uma descoberta STUN isolada como túnel UDP.

## Alpha 6
O modo Internet inicia Sunshine com address_family=both e tenta IPv4 (UPnP/PCP) e IPv6 global local. Convite DP3 contém até três endereços globais e o app; cliente testa em paralelo e escolhe a primeira rota TCP alcançável, repetindo uma vez se necessário. DP1 e DP2 permanecem aceitos. IPv6 não implica abertura de firewall; não é garantia de entrada. O fluxo avançado e o chat ainda usam formatos anteriores. Teste físico com IPv6, UDP e Moonlight pendente. Host já iniciado manualmente em IPv4 pode exigir reinício para dual-stack.

## Alpha 7
CI em três namespaces com gateway PCP simulado que aplica DNAT real via iptables; visitante sem rota IPv4 ao host verifica TCP e UDP pelo IPv4 externo, IPv6 roteado e remoção das regras. Endereços de teste ficam isolados. Não é teste de Sunshine/Moonlight completo, operadora ou roteador doméstico. Instalação Linux passa a usar atalho current e verifica versão. Host já aberto em IPv4 deve ser encerrado antes de criar partida Internet.
