# Fluxo simplificado — 1.5 alpha

Escolha Hospedar (Linux) ou Jogar com amigo (Windows/Linux). Ao hospedar pela primeira vez, abra o servidor, clique Criar acesso local, informe um usuário e senha forte. A API oficial só cria o administrador se não existir um; o launcher não redefine contas existentes sem autenticação, não guarda senhas e só fala com o servidor local cujo certificado corresponde ao perfil gerenciado. Se a API falhar, use Configurar/PIN na interface oficial. O perfil gera um aplicativo Desktop padrão apenas quando apps.json não existe.

Convidados lista os dispositivos pareados e permite remover um pareamento após confirmação. A lista não é presença online. Para garantir interrupção de uma transmissão ativa, pare o servidor. O convidado precisa parear novamente após remoção. A autenticação e o PIN permanecem obrigatórios. Testes unitários simulam a API; primeira configuração, revogação e streaming contra o motor real ainda precisam ser validados.

Referência: https://docs.lizardbyte.dev/projects/sunshine/v2026.914.233613/md_docs_2api.html
