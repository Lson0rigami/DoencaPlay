# Interface — 0.3 Alpha

Execute `python -m doencaplay.app` em um ambiente gráfico com Tk (Arch: pacote tk; Python oficial Windows normalmente inclui Tk). Sunshine e Moonlight devem ser instalados separadamente. O aplicativo abre o motor apropriado, permite preencher IP privado e nome do jogo, e acompanha o processo que iniciou. A primeira conexão exige pareamento na interface Moonlight. O estado de processo não significa que a transmissão foi estabelecida. Fechar o launcher não encerra automaticamente a transmissão; finalize pelo motor. Não inicie duas instâncias Sunshine se já houver um serviço ativo.

A interface usa Tkinter para manter o protótipo pequeno; sem redistribuição de Qt ou motores. Layout, renderização e comportamento de janelas ainda precisam de validação física no Windows/Wayland.
