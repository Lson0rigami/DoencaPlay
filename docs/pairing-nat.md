# Pareamento e NAT — 1.4 alpha

Host: abra o servidor gerenciado e configure as credenciais administrativas pela interface local do motor na primeira vez. O convidado inicia o pareamento pelo Moonlight. No Doencaplay, clique Aprovar PIN, informe as credenciais locais, selecione a solicitação identificada pelo endereço e nome, digite o PIN fornecido pelo amigo e confirme. As credenciais não são gravadas pelo launcher. A API só é chamada em 127.0.0.1:47990, e o certificado TLS é comparado ao certificado local do perfil antes de enviar qualquer segredo. Não há aprovação automática nem API administrativa pública. Se o motor instalado não oferecer GET/POST /api/pin com pairing_id, use a interface local oficial. O PIN do lado cliente ainda aparece no Moonlight.

Diagnóstico NAT: após autorização, uma consulta UDP STUN ao serviço público stun.l.google.com:19302 informa o IPv4 e porta observados. O serviço vê o IP de origem. Comparar com o WAN do roteador é opcional. Sem esse dado, não diagnosticar CGNAT conclusivamente. A consulta não prova abertura de portas de streaming ou sucesso da conexão. Não existe relay ou servidor obrigatório do Doencaplay; nenhum encaminhamento automático é criado.

Referências: https://docs.lizardbyte.dev/projects/sunshine/v2026.914.233613/md_docs_2api.html ; https://github.com/SunshineStream/Sunshine/blob/v2026.914.233613/src/confighttp.cpp ; https://www.rfc-editor.org/rfc/rfc8489.html.

Os testes cobrem validação e respostas simuladas; handshake de PIN e STUN real no computador do usuário ainda precisam de teste.
