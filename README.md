# Stremio Filters

Filtros de nome, resolução e idioma de áudio para a lista de fontes do Stremio Desktop 5 no Windows x64. Projeto independente, sem vínculo com o Stremio. O programa funciona como inicializador e não instala addons ou fornece conteúdo.

![Pesquisa e seletores com dados de exemplo](preview.png)

## Instalação

1. Instale o [Stremio Desktop 5](https://www.stremio.com/downloads) na pasta padrão do usuário. A interface foi testada na versão 5.0.31.
2. Baixe [StremioFilters-Setup.exe](https://github.com/JasonSX1/stremio-filters/releases/latest/download/StremioFilters-Setup.exe) e compare o SHA-256 com a [versão publicada](https://github.com/JasonSX1/stremio-filters/releases/latest). O executável não tem certificado Authenticode. O Windows pode mostrar um aviso de editor desconhecido.
3. Execute o instalador. Saia do Stremio pelo ícone ao lado do relógio e abra **Stremio Filters** pelo menu Iniciar ou pela área de trabalho. Pode ser necessário entrar novamente na sua conta.
4. Abra um filme ou episódio e combine os campos acima das fontes. Use **Limpar** para restaurar a lista.

O idioma é uma estimativa baseada nos nomes, descrições e bandeiras das fontes. O aplicativo não lê as faixas de áudio. Dados incompletos ou ambíguos podem gerar erros. Mudanças na interface do Stremio podem afetar a barra.

## Funcionamento e privacidade

O inicializador abre o Stremio com a opção --webui-url. Um servidor local em 127.0.0.1 na porta 51984 busca a interface em https://web.stremio.com e inclui filters.js. A conexão local usa HTTP. O processo precisa da porta livre e de internet. Ele encerra quando o Stremio sai da bandeja. Os arquivos originais do Stremio permanecem intactos.

A pesquisa é local. O código de filtros roda na mesma página da sessão do Stremio. Instale apenas versões de confiança. O Stremio e seus addons continuam fazendo suas próprias conexões. O WebView pode manter a sessão local mesmo após desinstalar. Saia da conta antes de remover o programa em computadores compartilhados.

## Atualizações e remoção

Ao abrir, o programa consulta o GitHub Releases se a última verificação bem-sucedida tem mais de 24 horas. Uma versão mais nova é baixada e verificada com Ed25519 antes da instalação automática ao sair do Stremio. Falhas de rede ou assinatura impedem a atualização. Para desativar, crie um arquivo vazio chamado disable-updates.txt em %LOCALAPPDATA%\Programs\StremioFilters.

Para remover, saia pelo ícone da bandeja e desinstale **Stremio Filters** em Configurações → Aplicativos → Aplicativos instalados. O atalho original do Stremio continua disponível.

## Desenvolvimento

Use Windows x64, Python 3.12 e Inno Setup 6. Execute na raiz pelo PowerShell.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.\build.ps1
.venv\Scripts\python -m pip install playwright
.venv\Scripts\python -m playwright install chromium
.venv\Scripts\python test_ui.py
```

O instalador é criado em dist. Para um fork, altere o endereço de atualização em updates.py, AppId e links em setup.iss e use uma chave própria. Remova a cópia de public.key do fork e execute sign.py init uma única vez. O script salva a chave privada protegida pelo DPAPI do usuário em %LOCALAPPDATA%\StremioFiltersSigning. Preserve um backup seguro. Nunca publique a chave privada.

Para lançar uma versão, altere VERSION, compile e execute sign.py release e verify.py com o Python do ambiente virtual. Publique o instalador e release.txt na mesma release. A assinatura cobre o número da versão e os bytes do instalador.

Licença MIT para o código deste projeto. Stremio e dependências mantêm suas respectivas licenças.
