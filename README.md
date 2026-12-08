# Carvalho's Detail — site autogerenciável

O projeto mantém o HTML, CSS, navegação e animações originais. As mídias embutidas foram extraídas para `assets/` sem recompressão. O painel é HTML/CSS/JavaScript integrado à API do Supabase: não há Next.js, npm, servidor próprio ou Secret Key. A autenticação utiliza o Supabase Auth; a publicação é protegida no banco por uma lista explícita de administradores, RLS e uma função RPC.

## Instalação (uma vez)

1. Crie um projeto **separado** do projeto R360 em https://supabase.com/dashboard. No painel, vá a Authentication > Users > Add user > Create new user. Informe o e-mail do cliente, uma senha forte e marque a confirmação automática de e-mail, se disponível. Guarde a senha de forma segura e peça que o cliente a altere. Em Authentication > Sign In / Providers, desabilite a opção de novos cadastros públicos (a autorização do CMS já é restrita aos IDs cadastrados, independentemente dessa opção).
2. Abra `supabase/INSTALAR.sql`. No final, substitua `TROQUE-PELO-EMAIL-DO-CLIENTE` pelo e-mail do usuário recém-criado (entre aspas). Copie todo o SQL, abra SQL Editor > New query no Supabase e clique em Run. O script cria três tabelas, funções, políticas de acesso, bucket de mídias e o conteúdo inicial do site. Se o e-mail não existir, a transação é revertida. A instalação pode ser repetida sem apagar as publicações existentes. Use somente um projeto dedicado a este cliente.
3. Em Connect ou Settings > API Keys, copie Project URL e **Publishable key**. Abra `config.js` e preencha somente `url` e `key`. Exemplo:
   ```js
   window.CARVALHOS_CONFIG = {
     url: 'https://SEU-PROJETO.supabase.co',
     key: 'sb_publishable_SUA_CHAVE'
   };
   ```
   Não use `sb_secret_`, service_role, senha do banco ou token de acesso pessoal. A chave pública não é segredo: a segurança depende das permissões SQL e do JWT da conta autenticada.
4. Publique no mesmo projeto Vercel que já hospeda o site. Faça backup/commit do código atual antes de substituir os arquivos. Mantenha o `index.html`, `config.js`, `site.js`, `content.json`, `assets/`, `admin/`, `robots.txt`, `vercel.json` e `.vercelignore` na raiz do projeto. Se usa GitHub, copie os arquivos para o repositório original, commit e push para uma branch de preview. Se usa CLI, execute `npx vercel` na raiz e vincule ao projeto EXISTENTE; teste o URL de preview antes de publicar com `npx vercel --prod`. Escolha Framework Preset **Other**, sem build/install command, e diretório de saída raiz (ou deixe o padrão de site estático). Não crie um novo projeto Vercel para substituir o domínio atual. Não publique arquivos de instalação SQL e testes; `.vercelignore` já os exclui em deploy CLI. Se utilizar Git integration, mantenha apenas os arquivos de site listados acima no repositório de deploy ou confirme que os demais não são servidos.
5. Abra `/admin/` no URL de preview e entre com a conta criada no Supabase. Altere um título, confira a prévia, salve e abra o site em uma janela anônima. Confira WhatsApp, upload de foto, serviço, histórico e login incorreto. Em seguida restaure o título inicial e só então publique em produção. Confirme também que o site abre sem login e que usuários não autorizados não conseguem salvar nem enviar mídia.

## O que o cliente pode fazer

- Editar 85 campos de textos, títulos, informações de contato e mídias (as partes amarela e branca do título principal têm campos separados).
- Alterar a logo do cabeçalho/rodapé e favicon; a imagem da seção Sobre pode ser alterada separadamente.
- Editar os 6 serviços originais, adicionar até 30, ocultar, excluir e reordenar.
- Alterar e ampliar a galeria inicial de 2 fotos, até 50 itens; descrever imagens para acessibilidade.
- Trocar o vídeo MP4 (até 40 MB) e imagens (até 8 MB na interface). Os arquivos novos são enviados diretamente ao Storage, sem servidor Vercel intermediário.
- Alterar WhatsApp/telefone centralizado, cidade e link do mapa. As mensagens predefinidas de WhatsApp permanecem como no original.
- Usar prévia antes de salvar, tutorial de primeiro acesso, ajuda por campo e histórico de publicações (últimas 30 versões exibidas; todas as versões armazenadas).
- Alterar senha dentro do painel. A recuperação de senha é feita pelo responsável técnico via Supabase Dashboard; não há fluxo público de recuperação nesta versão.

## Operação e limites

- O site público lê o conteúdo ao abrir/recarregar, ao retornar o foco e a cada 30 segundos enquanto visível. Não precisa redeploy para alterações de conteúdo. Se o banco estiver indisponível na primeira visita, o HTML original funciona como fallback.
- O painel guarda a sessão apenas em memória: recarregar o painel exige novo login. A opção de tutorial concluído é salva no navegador, não serve para autorização.
- Uploads são públicos por natureza: não envie arquivos privados, documentos pessoais ou material sem autorização. A exclusão de itens da galeria não apaga o arquivo físico, para preservar a restauração pelo histórico. Limpeza de mídia órfã deve ser feita manualmente no Storage após verificar referências e histórico; isso pode consumir espaço do plano.
- O layout público permanece fixo; não é um construtor de páginas. Os metadados SEO originais permanecem estáticos (não há edição de SEO dinâmica para crawlers neste pacote). Os números animados dos diferenciais permanecem fixos no HTML original. Textos das legendas podem ser editados.
- A função de publicação verifica autorização e versão concorrente, atualiza o conteúdo e registra o histórico na mesma transação. Em conflito, recarregue e aplique novamente as mudanças. Não há chave privada no código.
- Verifique limites de armazenamento/transferência do plano Supabase e os termos do plano Vercel para uso comercial. Não é possível garantir hospedagem gratuita indefinida.

## Validação

Scripts JavaScript verificados por `node --check`; conteúdo inicial, campos e mídias verificados estaticamente. O teste de navegador incluído (`tests/browser_test.py`) usa API simulada. Neste ambiente o Chromium bloqueou as navegações de teste com ERR_BLOCKED_BY_ADMINISTRATOR; não houve teste de ponta a ponta bem-sucedido. O SQL ainda não foi executado contra PostgreSQL/Supabase real. Faça a homologação do passo 5 antes de trocar a versão em produção.
