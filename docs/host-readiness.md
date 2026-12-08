# Preparação e conexão direta

Verificar PC mostra problemas comuns de sessão gráfica, acesso a /dev/uinput, PipeWire e rede. Não modifica permissões nem instala pacotes administrativos. No Arch, libpipewire fornece a biblioteca de PipeWire; os drivers e permissões de captura dependem da sessão. A primeira conexão usa PIN e criptografia.

Para internet: execute Diagnóstico NAT, informe o WAN do roteador se souber, e escolha o IP observado. O amigo deve testar as portas TCP após receber o convite. Não há garantia de acesso só por descobrir IP público. Não fazemos UPnP automaticamente nem abrimos a porta administrativa. Em CGNAT, será necessário um caminho de rede adicional ou IP público alcançável. Não há VPS obrigatória.

O teste real do host na 1.6 falhou por libpipewire-0.3.so.0 ausente no runner; a 1.7 acrescenta a biblioteca e repete o teste.
