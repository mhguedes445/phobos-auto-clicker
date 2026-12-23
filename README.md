# Phobos Auto Clicker

Uma ferramenta simples para Windows, Linux e macOS. Configure o intervalo e alterne entre cliques no mouse e toques em uma tecla; inicie ou pare as ações pela interface ou por um atalho global.

## Recursos

- Intervalo configurável em minutos, segundos e milissegundos
- Ação selecionável entre mouse e teclado
- Repetição contínua ou limitada a uma quantidade de ações
- Parada automática opcional após um período configurado
- Atalho global configurável (F6 por padrão)

## Requisitos e instalação

É necessário ter Python 3.10 ou superior instalado. Na pasta do projeto, instale as dependências e execute:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Builds de release

O workflow `.github/workflows/release.yml` compila os pacotes em runners nativas de cada sistema — o PyInstaller não faz cross-compilação entre Windows, Linux e macOS. Para gerar e publicar os artefatos, crie e envie uma tag de versão:

```bash
git tag v1.0.0
git push origin v1.0.0
```

Quando o workflow terminar, a release no GitHub conterá:

- `PhobosAutoClicker-windows-x86_64.exe` — Windows 64-bit.
- `PhobosAutoClicker-linux-x86_64.AppImage` — Linux x86_64.
- `PhobosAutoClicker-macos-x86_64.dmg` e `.zip` — Macs Intel.
- `PhobosAutoClicker-macos-arm64.dmg` e `.zip` — Macs Apple Silicon (M1 ou posterior).

No Linux, depois de baixar o AppImage, torne-o executável (por exemplo, `chmod +x PhobosAutoClicker-linux-x86_64.AppImage`) e abra-o. O pacote é construído no Ubuntu 22.04 (glibc 2.35), então não roda em distribuições com glibc mais antiga; em sistemas sem FUSE, pode ser necessário extrair o AppImage com `--appimage-extract`.

Os pacotes para macOS são gerados sem assinatura e notarização. O macOS pode exibir um aviso ao abrir; para distribuição sem esse aviso, será necessário assinar com um certificado Apple Developer ID e notarizar a aplicação. Isso requer uma conta Apple Developer e credenciais configuradas como secrets no GitHub Actions.

O ponto de entrada é `main.py`, que conecta a janela às funções centrais do aplicativo. A estrutura principal é:

- `visual/interface.py`: componentes visuais e apresentação do estado.
- `core/controller.py`: coordenação entre interface, motor e atalhos.
- `core/clicker_engine.py`: execução de cliques e teclas.
- `core/hotkey_manager.py`: captura e alteração do atalho global.
- `core/settings.py`: leitura e validação das configurações.

Em alguns sistemas, o comando para Python 3 pode ser `python3`.

## Compatibilidade e permissões

O controle global de mouse e teclado depende dos recursos disponíveis no sistema:

- **Windows:** os atalhos globais podem ser afetados pelas permissões do usuário ou por políticas locais.
- **macOS:** conceda ao Python ou ao aplicativo acesso em **Privacidade e Segurança > Acessibilidade**. O macOS pode solicitar que o aplicativo seja reiniciado após a alteração.
- **Linux:** `pynput` requer uma sessão gráfica compatível com Xorg. Em Wayland, a captura global de teclado e o controle do mouse podem não estar disponíveis; isso depende do compositor e da configuração local.

Se o atalho global não puder ser iniciado, os botões da interface ainda podem funcionar quando o controle de mouse e teclado estiver disponível. A interface informa quando um recurso não está acessível.

## Uso

1. Defina um intervalo maior que zero em minutos, segundos e/ou milissegundos.
2. Escolha **Mouse** para selecionar botão e tipo de clique, ou **Teclado** para informar um caractere ou tecla especial (por exemplo `A`, `espaço`, `enter` ou `F1`).
3. Configure a repetição por quantidade ou, opcionalmente, ative o limite de tempo.
4. Clique em **Iniciar** ou use o atalho global; clique em **Parar** para interromper.

Na repetição limitada, a contagem representa ações; no modo mouse, cada ação pode conter um clique simples ou duplo. A duração e a quantidade são limites independentes: a execução termina quando o primeiro limite ativo for atingido.

Use o programa com responsabilidade e verifique as regras do aplicativo em que os cliques serão utilizados.

*Refeito para ser um programa de verdade ao invés de algo bobo.*
